(function () {
  "use strict";

  let DATA = null;
  let initialized = false;
  const STORAGE_KEY = "nplc_hkdse_geo_cp1_7_v1";

  const defaultMcProgress = { asked: 0, correct: 0, byTopic: {}, bySub: {}, wrongIds: [], seenIds: [] };

  const defaultProgress = {
    cards: {},       // uid -> "review" | "learning" | "mastered"
    compares: {},    // uid -> true (got it)
    drills: {},      // uid -> { text, done }
    traps: {},       // uid -> { text, done }
    upgrades: {},    // uid -> { text, done }
    workouts: {},    // uid -> { steps: [], checks: [] }
    notesRead: {},   // noteId -> true
    photoId: {},     // id -> true
    mc: structuredClone(defaultMcProgress),
    theme: "light",
  };

  function loadProgress() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return structuredClone(defaultProgress);
      const parsed = JSON.parse(raw);
      const merged = Object.assign(structuredClone(defaultProgress), parsed);
      merged.mc = Object.assign(structuredClone(defaultMcProgress), parsed.mc || {});
      return merged;
    } catch {
      return structuredClone(defaultProgress);
    }
  }

  let progress = loadProgress();
  function saveProgress() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(progress));
    } catch {}
    updateMasteryRing();
  }

  const state = {
    booklet: "all",     // "all" | "concepts" | "eval"
    mode: "flashcards", // flashcards | photoid | matrices | compare | drills | traps | upgrades | workouts | scanner | maps | notes | mc | dbq
    lastSkillMode: "matrices",
    cp: "ALL",          // ALL | CP1..CP7
    search: "",
    fcStatus: "all",    // all | unseen | review | learning | mastered
    fcIndex: 0,
    fcFlipped: false,
    fcOrder: null,      // array of uids when shuffled
    scanRegion: "all",  // all | hk_gov | global
    scanMinScore: 0,    // 0 | 4
    scanAiOnly: false,
    scanSubtopic: "all", // all | river | coast | iron_steel | it_industry
    activeMapId: "cp2-tai-chung-hau", // cp2-tai-chung-hau | sahel | southern-california | cp7-impacts | cp7-hong-kong
    activeNoteMod: "CP1",
    activeNoteId: null,
    photoIdMod: "ALL",  // ALL | CP1..CP7 | EP1 | EP2
    photoIdView: "grid", // grid | quiz
    photoIdStatus: "all", // all | unmastered | mastered
    photoIdRevealed: {}, // id -> true
    photoIdQuiz: null,  // { items, idx, selected, revealed, score, totalAnswered, choicesMap }
    mcTopic: "ALL",     // ALL | CP1..CP7 | EP1 | MAP
    mcSource: "all",    // all | official | practice
    mcCount: 10,        // 10 | 20 | 30
    mcView: "round",    // round | report
    mcLayout: "single", // single | list
    mcRound: null,      // { questions: [], answers: {}, idx: 0, title: "", emptyReason?: string }
    dbqView: "gallery", // gallery | stimuli | handling
    dbqMod: "ALL",      // ALL | CP1..CP7 | EP1 | EP2
    dbqYear: "ALL",     // ALL | 2012PP..2026
    dbqModality: "ALL", // ALL | time_series | scenario | table | map | photo | diagram
    dbqCategory: "ALL", // ALL | cat1..cat6
    dbqSort: "asc",     // asc | desc
    dbqShowNotes: false,
    dbqOpenNotes: {},   // paperId -> true
    dbqOpenTraps: {},   // `${paperId}::${part}` -> true
  };

  let scannerData = { updatedAt: "", aiEnabled: false, issues: [], loaded: false, error: false };
  let notesIndex = { totalNotes: 0, totalFigures: 0, modules: [], loaded: false, error: false };
  const notesModuleCache = {}; // modCode -> { notes: [...] }
  let photoIdBank = { loaded: false, error: false, items: [] };
  let mcBank = { loaded: false, loading: false, error: false, total: 1018, officialCount: 767, practiceCount: 251, questions: [] };
  let dbqLab = { loaded: false, error: false, data: null };

  const timers = {}; // workout uid -> { remaining, running, intervalId }

  const GIS_MAPS = [
    {
      id: "cp2-tai-chung-hau",
      cp: "CP2",
      title: "Tai Chung Hau River Fieldwork GIS Map (Sai Kung)",
      subtitle: "WGS84 Sites A–C plotted on Satellite/Topo basemaps, OpenStreetMap streams, AWS Terrarium 20 m DEM contours & confluence analysis",
      url: "maps/cp2-tai-chung-hau/",
      layers: ["Field Sites A–C (WGS84 GPS)", "OSM Western, Pak Kong & Main Stem Streams", "AWS Terrarium 20 m Contours & Relief", "Confluence, Weir & Site D Estuary", "OSM Roads & Sai Kung Hwy Viaduct", "Interactive Longitudinal River Profile"],
      examFocus: "DBQ a–b: Confluence discharge jump (0.080 → 0.659 m³/s), boulder roughness velocity paradox (0.134 vs 0.291 m/s); Fieldwork: bedload sampling bias & time-lag evaluation.",
      keywords: ["cp2", "tai chung hau", "pak kong", "sai kung", "river", "fieldwork", "field trip", "wgs84", "confluence", "discharge", "velocity", "bedload", "roundness", "dissolved oxygen", "water quality", "map", "gis"],
    },
    {
      id: "sahel",
      cp: "CP5",
      title: "Sahel Multi-Layer Agro-Ecological Map",
      subtitle: "Rainfall distribution, isohyets, major rivers, MODIS natural vegetation zones & cropland in one interactive map",
      url: "maps/sahel/",
      layers: ["WorldClim Annual Rainfall & Isohyets", "Major Exotic Rivers & Lakes", "MODIS Natural Vegetation Zones", "MODIS Cropland & Mosaic", "Nomadic Herder Transhumance Routes", "Countries & 8 Case Anchors"],
      examFocus: "DBQ a–b: P < Ep deficit, 100–600 mm unreliable rain, nomadic herding (<200 mm) vs sedentary rain-fed/irrigated farming; DBQ c: Zaï pits, contour stone bunds, FMNR.",
      keywords: ["sahel", "rainfall", "isohyet", "niger", "senegal", "nile", "gezira", "chad", "vegetation", "savanna", "steppe", "cropland", "nomadic", "herders", "transhumance", "pastoralism", "routes", "zai", "fmnr", "desertification", "cp5", "map", "gis"],
    },
    {
      id: "southern-california",
      cp: "CP5",
      title: "Southern California Farming Systems Map",
      subtitle: "How rainfall, mountain relief & human water-transfer canals shape commercial farming systems",
      url: "maps/southern-california/",
      layers: ["Terrarium DEM Shaded Relief (<0 m Imperial Trough)", "WorldClim Rainfall & Pacific Wind Arrows", "SWP, CVP, All-American, Coachella & LA Aqueducts", "USDA NASS Cropland 2025", "5 Farming Zones + W-E Cross-Section"],
      examFocus: "DBQ a–b: Mediterranean dry summer/wet winter, orographic uplift vs rain shadow; DBQ c: water transfer, concrete lining, drip/GIS vs salinisation, subsidence & Salton Sea.",
      keywords: ["southern california", "california", "imperial valley", "coachella", "san joaquin", "mojave", "sierra nevada", "peninsular", "relief", "rain shadow", "orographic", "aqueduct", "canal", "all-american", "salinisation", "subsidence", "salton sea", "cp5", "map", "gis"],
    },
    {
      id: "cp7-impacts",
      cp: "CP7",
      title: "CP7 Global Climate Change Impacts: 4 Spheres + Human",
      subtitle: "Atmospheric warming, sea/land ice retreat, permafrost thaw, coral bleaching, CO₂ emissions & 10 5-sphere regional cases",
      url: "maps/cp7-impacts/",
      layers: ["NASA GISTEMP Warming (°C)", "Arctic Sea Ice Retreat (1979→2025)", "Land Ice Sheets & Glaciers", "Northern Permafrost Zones", "Coral Reef Bleaching Zones", "CO₂ Emissions by Country (OWID)", "10 Regional 5-Sphere Cases + Student Discovery"],
      examFocus: "DBQ a–b: Arctic amplification (+2.75 °C vs +0.87 °C tropics), positive albedo feedback, permafrost thaw & coral bleaching; DBQ c: per-capita vs cumulative CO₂ equity, mitigation vs adaptation.",
      keywords: ["cp7", "climate change", "global warming", "atmospheric", "hydrological", "lithological", "biological", "human", "gistemp", "arctic amplification", "albedo", "sea ice", "nsidc", "glacier", "permafrost", "methane", "coral bleaching", "co2", "emissions", "discovery", "map", "gis"],
    },
    {
      id: "cp7-hong-kong",
      cp: "CP7",
      title: "CP7 Hong Kong Local 5-Sphere Climate Impacts",
      subtitle: "HKO urban vs rural warming, <5 m storm-surge lowlands, 267 DSD flood sites, steep-slope landslides, reefs/mangroves & 2050 Plan",
      url: "maps/cp7-hong-kong/",
      layers: ["HKO Urban vs Rural Stations", "Lowland < 5 m (LandsD DTM)", "267 DSD Flood Sites (Surge vs Flash)", "Landslide Susceptibility (200 m)", "Extreme-Rain Slope Cases", "Coral Reefs & Mangroves", "Adaptation & HK 2050 Mitigation + Student Discovery"],
      examFocus: "DBQ a–b: Urban heat island (+0.18 °C/decade TST vs +0.10 °C/decade Ta Kwu Ling), storm surge vs flash flood, extreme rainfall slope failures; DBQ c: sponge city, Climate Action Plan 2050, net-zero & coastal resilience.",
      keywords: ["cp7", "hong kong", "hko", "uhi", "urban heat island", "storm surge", "flash flood", "dsd", "landslide", "cedd", "mangrove", "coral", "2050", "mitigation", "adaptation", "tai o", "yuen long", "tai mo shan", "po shan", "ta kwu ling", "discovery", "map", "gis"],
    },
  ];

  // DOM helpers
  const $ = (sel) => document.querySelector(sel);
  const $$ = (sel) => Array.from(document.querySelectorAll(sel));

  function esc(str) {
    return String(str || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;");
  }

  function cpMeta(code) {
    return DATA.meta.cps.find((c) => c.code === code) || { code, name: code, short: code, color: "#1B365D" };
  }

  function isRailCode(code) {
    return (DATA?.meta?.cps || []).some((c) => c.code === code);
  }

  function matchesFilter(item, textFields) {
    if (state.booklet !== "all" && item.booklet && item.booklet !== state.booklet) return false;
    if (state.cp !== "ALL" && item.cp && item.cp !== state.cp && item.cp !== "ALL") return false;
    if (state.search.trim()) {
      const q = state.search.trim().toLowerCase();
      const hay = textFields.join(" ").toLowerCase();
      if (!hay.includes(q)) return false;
    }
    return true;
  }

  // ==================== FILTERED COLLECTIONS ====================
  function getFilteredFlashcards() {
    let list = DATA.flashcards.filter((c) =>
      matchesFilter(c, [c.cp, c.tag, c.frontTitle, c.frontQ, c.name, ...c.sections.map((s) => s.text)])
    );
    if (state.fcStatus !== "all") {
      list = list.filter((c) => {
        const st = progress.cards[c.uid] || "unseen";
        return st === state.fcStatus;
      });
    }
    if (state.fcOrder) {
      const rank = new Map(state.fcOrder.map((id, i) => [id, i]));
      list = [...list].sort((a, b) => (rank.get(a.uid) ?? 9999) - (rank.get(b.uid) ?? 9999));
    }
    return list;
  }

  function getFilteredMatrices() {
    let items = [];
    if (state.booklet === "all" || state.booklet === "concepts") {
      items.push(...DATA.matrices.concepts.map((m) => ({ ...m, booklet: "concepts", cp: m.code })));
    }
    if (state.booklet === "all" || state.booklet === "eval") {
      items.push(...DATA.matrices.eval.map((m) => ({ ...m, booklet: "eval", cp: m.code })));
    }
    return items.filter((m) =>
      matchesFilter(m, [m.code, m.title, m.subtitle, m.tipBody, ...m.rows.flat()])
    );
  }

  function getFilteredCompares() {
    return DATA.compares.filter((x) => matchesFilter(x, [x.cp, x.prompt, x.answer]));
  }
  function getFilteredDrills() {
    return DATA.drills.filter((x) => matchesFilter(x, [x.cp, x.clue, x.prompt, x.answer]));
  }
  function getFilteredTraps() {
    return DATA.traps.filter((x) => matchesFilter(x, [x.cp, x.tag, x.statement, x.fix]));
  }
  function getFilteredUpgrades() {
    return DATA.upgrades.filter((x) => matchesFilter(x, [x.cp, x.tag, x.weak, x.cue, x.model]));
  }
  function getFilteredWorkouts() {
    return DATA.workouts.filter((x) => matchesFilter(x, [x.cp, x.tag, x.question]));
  }
  function getFilteredIssues() {
    return (scannerData.issues || []).filter((it) => {
      if (state.cp !== "ALL" && it.cp !== state.cp && !(it.cps || []).includes(state.cp)) return false;
      if (state.scanRegion !== "all" && it.region !== state.scanRegion) return false;
      if (state.scanSubtopic !== "all" && it.subtopic !== state.scanSubtopic) return false;
      if (state.scanMinScore && (it.score || 0) < state.scanMinScore) return false;
      if (state.scanAiOnly && !it.aiEnriched) return false;
      if (state.search.trim()) {
        const q = state.search.trim().toLowerCase();
        const hay = [
          it.title, it.summary, it.source, it.cp, it.subtopic, it.subtopicLabel,
          it.examHook, ...(it.keywords || []), it.aiAngle?.dbq_q || "",
        ].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }
  function getFilteredMaps() {
    return GIS_MAPS.filter((m) => {
      if (state.cp !== "ALL" && m.cp !== state.cp) return false;
      if (state.search.trim()) {
        const q = state.search.trim().toLowerCase();
        const hay = [m.cp, m.title, m.subtitle, m.examFocus, ...m.layers, ...m.keywords].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }
  function getFilteredNoteItems(modCode) {
    const q = state.search.trim().toLowerCase();
    const mods = notesIndex.modules || [];
    const targetMods = modCode ? mods.filter((m) => m.code === modCode) : mods;
    const out = [];
    targetMods.forEach((m) => {
      (m.notes || []).forEach((n) => {
        if (state.cp !== "ALL" && !modCode && n.module !== state.cp) return;
        if (q && !(n.search || n.title.toLowerCase()).includes(q)) return;
        out.push(n);
      });
    });
    return out;
  }
  function getFilteredNoteCount() {
    return getFilteredNoteItems(null).length;
  }

  function getFilteredMcPool(topicOverride = null) {
    if (!mcBank.loaded || !Array.isArray(mcBank.questions)) return [];
    const activeTopic = topicOverride !== null ? topicOverride : state.mcTopic;
    const needle = (state.search || "").trim().toLowerCase();
    return mcBank.questions.filter((q) => {
      if (activeTopic && activeTopic !== "ALL") {
        if (!Array.isArray(q.topics) || !q.topics.includes(activeTopic)) return false;
      }
      if (state.mcSource === "official" && !q.official) return false;
      if (state.mcSource === "practice" && q.official) return false;
      if (needle) {
        const haystack = [
          q.id,
          q.year,
          q.source,
          q.subtopic,
          q.subtopic_title,
          q.stem,
          q.question,
          q.explanation,
          ...(Array.isArray(q.topics) ? q.topics : []),
          ...(Array.isArray(q.options) ? q.options : []),
        ]
          .filter((v) => v !== null && v !== undefined && v !== "")
          .join(" ")
          .toLowerCase();
        if (!haystack.includes(needle)) return false;
      }
      return true;
    });
  }

  async function loadPhotoIdBank() {
    try {
      const resp = await fetch("notes/photo-id.json", { cache: "no-store" });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const data = await resp.json();
      photoIdBank = {
        loaded: true,
        error: false,
        items: Array.isArray(data.cards) ? data.cards : [],
      };
    } catch {
      photoIdBank = { loaded: true, error: true, items: [] };
    }
    updateTabCounts();
    if (state.mode === "photoid") render();
  }

  function getFilteredPhotoIds(modOverride = null, ignoreStatus = false) {
    if (!photoIdBank.loaded || !photoIdBank.items.length) return [];
    const activeMod = modOverride !== null
      ? modOverride
      : (state.photoIdMod !== "ALL" ? state.photoIdMod : (state.cp !== "ALL" ? state.cp : "ALL"));
    const q = (state.search || "").trim().toLowerCase();
    return photoIdBank.items.filter((item) => {
      if (activeMod && activeMod !== "ALL" && item.module !== activeMod) return false;
      if (!ignoreStatus) {
        const done = Boolean(progress.photoId?.[item.id]);
        if (state.photoIdStatus === "mastered" && !done) return false;
        if (state.photoIdStatus === "unmastered" && done) return false;
      }
      if (q) {
        const hay = [
          item.module,
          item.paper,
          item.category,
          item.prompt,
          item.identify,
          ...(item.visualClues || []),
          item.processChain,
          item.examTrap,
          item.hkExample,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
  }

  const SKILLS_MODES = [
    { id: "photoid", label: "Photo Identification", countFn: () => (photoIdBank.loaded ? getFilteredPhotoIds().length : 68) },
    { id: "matrices", label: "Matrices", countFn: () => getFilteredMatrices().length },
    { id: "compare", label: "Compare Pairs", countFn: () => getFilteredCompares().length },
    { id: "drills", label: "Case Drills", countFn: () => getFilteredDrills().length },
    { id: "traps", label: "Spot-the-Trap", countFn: () => getFilteredTraps().length },
    { id: "upgrades", label: "Answer Upgrades", countFn: () => getFilteredUpgrades().length },
    { id: "workouts", label: "Timed Workouts", countFn: () => getFilteredWorkouts().length },
  ];

  function isSkillsMode(mode) {
    return SKILLS_MODES.some((s) => s.id === mode);
  }

  function syncActiveModeTab() {
    const activeTab = isSkillsMode(state.mode) ? "skills" : state.mode;
    $$(".mode-tab").forEach((b) => b.classList.toggle("active", b.dataset.mode === activeTab));
  }

  function updateTabCounts() {
    $("#cnt-flashcards").textContent = DATA.flashcards.filter((c) =>
      matchesFilter(c, [c.cp, c.tag, c.frontTitle, c.frontQ, c.name, ...c.sections.map((s) => s.text)])
    ).length;
    const skillsTotal = SKILLS_MODES.reduce((sum, s) => sum + s.countFn(), 0);
    const skEl = $("#cnt-skills");
    if (skEl) skEl.textContent = skillsTotal;
    const scEl = $("#cnt-scanner");
    if (scEl) scEl.textContent = getFilteredIssues().length;
    const mpEl = $("#cnt-maps");
    if (mpEl) mpEl.textContent = getFilteredMaps().length;
    const ntEl = $("#cnt-notes");
    if (ntEl) ntEl.textContent = getFilteredNoteCount();
    const mcEl = $("#cnt-mc");
    if (mcEl) {
      const mcFilterTopic = state.mode === "mc"
        ? state.mcTopic
        : (MC_TOPIC_DEFS.some((t) => t.code === state.cp) ? state.cp : "ALL");
      mcEl.textContent = mcBank.loaded
        ? getFilteredMcPool(mcFilterTopic).length
        : mcBank.total;
    }
    const dbqEl = $("#cnt-dbq");
    if (dbqEl) {
      dbqEl.textContent = dbqLab.loaded ? getFilteredDbqStimulusCount() : 25;
    }
  }

  function updateMasteryRing() {
    const total = DATA.flashcards.length;
    const mastered = DATA.flashcards.filter((c) => progress.cards[c.uid] === "mastered").length;
    const pct = total ? Math.round((mastered / total) * 100) : 0;
    $("#masteryPct").textContent = `${pct}%`;
    const circumference = 94.25;
    $("#masteryRing").style.strokeDashoffset = (circumference * (1 - pct / 100)).toFixed(2);
  }

  // ==================== BUILD CP RAIL ====================
  function renderCpRail() {
    const bar = $("#cpFilterBar");
    const chips = [
      `<button class="cp-chip ${state.cp === "ALL" ? "active" : ""}" data-cp="ALL">All Topics</button>`,
      ...DATA.meta.cps.map((c) => {
        const sep = c.code === "EP1" ? `<span class="cp-rail-sep" aria-hidden="true"></span>` : "";
        return `${sep}<button class="cp-chip ${state.cp === c.code ? "active" : ""}" data-cp="${c.code}">
            <span class="cp-dot" style="background:${c.color}"></span>${c.code} &middot; ${esc(c.short)}
          </button>`;
      }),
    ];
    bar.innerHTML = chips.join("");
    bar.querySelectorAll(".cp-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.cp = btn.dataset.cp;
        state.scanSubtopic = "all";
        state.fcIndex = 0;
        state.fcFlipped = false;
        if (state.mode === "notes" && state.cp !== "ALL") {
          state.activeNoteMod = state.cp;
          const modObj = (notesIndex.modules || []).find((m) => m.code === state.cp);
          if (modObj && modObj.notes.length) {
            state.activeNoteId = modObj.notes[0].id;
          }
        }
        if (state.mode === "photoid") {
          state.photoIdMod = state.cp;
          state.photoIdQuiz = null;
        }
        if (state.mode === "dbq") {
          state.dbqMod = state.cp;
        }
        if (state.mode === "mc") {
          state.mcTopic = MC_TOPIC_DEFS.some((t) => t.code === state.cp) ? state.cp : "ALL";
          state.mcView = "round";
          if (mcBank.loaded) startMcRound();
        }
        renderCpRail();
        render();
      });
    });
  }

  // ==================== VIEW: FLASHCARDS ====================
  function renderFlashcards(stage) {
    const cards = getFilteredFlashcards();
    const totalFiltered = cards.length;
    if (state.fcIndex >= totalFiltered) state.fcIndex = Math.max(0, totalFiltered - 1);

    const statusCounts = { review: 0, learning: 0, mastered: 0 };
    DATA.flashcards.forEach((c) => {
      const st = progress.cards[c.uid];
      if (st && statusCounts[st] !== undefined) statusCounts[st]++;
    });

    let html = `
      <div class="section-bar">
        <div>
          <h2>Active Recall Flashcards</h2>
          <p class="section-desc">Say the process, merits, limits, or exam trap aloud before flipping. Rate each card to track mastery.</p>
        </div>
        <div class="controls-inline">
          <select id="fcStatusSelect" class="select-pill" aria-label="Filter cards by mastery">
            <option value="all" ${state.fcStatus === "all" ? "selected" : ""}>All Status</option>
            <option value="unseen" ${state.fcStatus === "unseen" ? "selected" : ""}>Not Reviewed Yet</option>
            <option value="review" ${state.fcStatus === "review" ? "selected" : ""}>Needs Review (${statusCounts.review})</option>
            <option value="learning" ${state.fcStatus === "learning" ? "selected" : ""}>Getting There (${statusCounts.learning})</option>
            <option value="mastered" ${state.fcStatus === "mastered" ? "selected" : ""}>Mastered (${statusCounts.mastered})</option>
          </select>
          <button id="shuffleBtn" class="btn" type="button">${state.fcOrder ? "Reset Order" : "Shuffle Deck"}</button>
        </div>
      </div>
    `;

    if (!totalFiltered) {
      html += `<div class="empty-state"><h3>No flashcards match this filter</h3><p>Try switching Booklet, CP topic, status filter, or clearing your search.</p></div>`;
      stage.innerHTML = html;
      bindFlashcardControls();
      return;
    }

    const card = cards[state.fcIndex];
    const cp = cpMeta(card.cp);
    const curStatus = progress.cards[card.uid] || "";
    const pct = Math.round(((state.fcIndex + 1) / totalFiltered) * 100);
    const bookletLabel = card.booklet === "concepts" ? "Booklet 1 · Core Concepts" : "Booklet 2 · Evaluation";
    const bookletClass = card.booklet === "concepts" ? "badge-concepts" : "badge-eval";

    html += `
      <div class="fc-layout">
        <div class="fc-meta-row">
          <span>Card <strong>${state.fcIndex + 1}</strong> of <strong>${totalFiltered}</strong></span>
          <span>${curStatus ? `Status: <strong>${curStatus === "review" ? "Needs Review" : curStatus === "learning" ? "Getting There" : "Mastered"}</strong>` : "Not rated yet"}</span>
        </div>
        <div class="fc-progress-bar"><div class="fc-progress-fill" style="width:${pct}%"></div></div>

        <div class="fc-scene">
          <div id="activeFlashcard" class="fc-card ${state.fcFlipped ? "flipped" : ""}" tabindex="0" role="button" aria-label="Flip flashcard">
            <div class="fc-face fc-front">
              <div class="fc-front-top">
                <span class="badge" style="background:${cp.color}18;color:${cp.color}">${esc(card.tag)}</span>
                <span class="badge ${bookletClass}">${bookletLabel}</span>
              </div>
              <div class="fc-front-body">
                <h3 class="fc-front-title">${esc(card.frontTitle)}</h3>
                <p class="fc-front-q">${esc(card.frontQ)}</p>
              </div>
              <div class="fc-flip-hint">Tap card or press <kbd>Space</kbd> to flip &amp; check answer</div>
            </div>

            <div class="fc-face fc-back">
              <div class="fc-back-head">
                <h3>${esc(card.name)}</h3>
                <span class="badge" style="background:${cp.color}18;color:${cp.color}">${card.cp} · #${card.num}</span>
              </div>
              ${card.sections
                .map(
                  (s) => `
                  <div class="fc-block type-${s.type}">
                    <span class="fc-block-label">${esc(s.label)}</span>
                    ${esc(s.text)}
                  </div>`
                )
                .join("")}
            </div>
          </div>
        </div>

        <div class="fc-actions">
          <div class="controls-inline">
            <button id="prevCardBtn" class="btn" type="button" ${state.fcIndex === 0 ? "disabled" : ""}>&larr; Prev</button>
            <button id="flipCardBtn" class="btn btn-primary" type="button">Flip Card</button>
            <button id="nextCardBtn" class="btn" type="button" ${state.fcIndex >= totalFiltered - 1 ? "disabled" : ""}>Next &rarr;</button>
          </div>
          <div class="fc-rate-group" role="group" aria-label="Rate mastery">
            <button class="rate-btn ${curStatus === "review" ? "active-review" : ""}" data-rate="review" type="button">1 · Needs Review</button>
            <button class="rate-btn ${curStatus === "learning" ? "active-learning" : ""}" data-rate="learning" type="button">2 · Getting There</button>
            <button class="rate-btn ${curStatus === "mastered" ? "active-mastered" : ""}" data-rate="mastered" type="button">3 · Mastered ✓</button>
          </div>
        </div>
      </div>
    `;

    stage.innerHTML = html;
    bindFlashcardControls(card, totalFiltered);
  }

  function bindFlashcardControls(card, totalFiltered) {
    const sel = $("#fcStatusSelect");
    if (sel) {
      sel.addEventListener("change", () => {
        state.fcStatus = sel.value;
        state.fcIndex = 0;
        state.fcFlipped = false;
        render();
      });
    }
    const shuf = $("#shuffleBtn");
    if (shuf) {
      shuf.addEventListener("click", () => {
        if (state.fcOrder) {
          state.fcOrder = null;
        } else {
          const ids = DATA.flashcards.map((c) => c.uid);
          for (let i = ids.length - 1; i > 0; i--) {
            const j = Math.floor(Math.random() * (i + 1));
            [ids[i], ids[j]] = [ids[j], ids[i]];
          }
          state.fcOrder = ids;
        }
        state.fcIndex = 0;
        state.fcFlipped = false;
        render();
      });
    }
    if (!card) return;

    const flip = () => {
      state.fcFlipped = !state.fcFlipped;
      $("#activeFlashcard")?.classList.toggle("flipped", state.fcFlipped);
    };
    $("#activeFlashcard")?.addEventListener("click", flip);
    $("#flipCardBtn")?.addEventListener("click", flip);
    $("#prevCardBtn")?.addEventListener("click", () => {
      if (state.fcIndex > 0) {
        state.fcIndex--;
        state.fcFlipped = false;
        render();
      }
    });
    $("#nextCardBtn")?.addEventListener("click", () => {
      if (state.fcIndex < totalFiltered - 1) {
        state.fcIndex++;
        state.fcFlipped = false;
        render();
      }
    });
    $$(".rate-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        progress.cards[card.uid] = btn.dataset.rate;
        saveProgress();
        if (state.fcIndex < totalFiltered - 1 && state.fcStatus === "all") {
          state.fcIndex++;
          state.fcFlipped = false;
        }
        render();
      });
    });
  }

  // ==================== VIEW: MATRICES ====================
  function renderMatrices(stage) {
    const items = getFilteredMatrices();
    let html = `
      <div class="section-bar">
        <div>
          <h2>CP1–CP7 &amp; EP1–EP2 Master Reference Matrices</h2>
          <p class="section-desc">Complete one-page process chains, exam traps, merits, limitations &amp; case studies from Paper 1 &amp; Paper 2 (Booklets 1 &amp; 2 + Electives).</p>
        </div>
      </div>
    `;
    if (!items.length) {
      stage.innerHTML = html + `<div class="empty-state"><h3>No matching matrices</h3><p>Adjust your search or CP filter.</p></div>`;
      return;
    }

    html += items
      .map((m) => {
        const bLabel = m.booklet === "concepts" ? "Booklet 1 · Core Concepts & Processes" : "Booklet 2 · Evaluation of Measures";
        const bClass = m.booklet === "concepts" ? "badge-concepts" : "badge-eval";
        return `
          <article class="matrix-card">
            <div class="matrix-head">
              <div>
                <div style="display:flex;gap:8px;align-items:center;flex-wrap:wrap">
                  <span class="badge" style="background:${m.color}18;color:${m.color}">${esc(m.code)}</span>
                  <span class="badge ${bClass}">${bLabel}</span>
                </div>
                <h3>${esc(m.title)}</h3>
                <p>${esc(m.subtitle)}</p>
              </div>
            </div>
            <div class="matrix-table-wrap">
              <table class="matrix-table">
                <thead>
                  <tr>${m.headers.map((h) => `<th>${esc(h)}</th>`).join("")}</tr>
                </thead>
                <tbody>
                  ${m.rows
                    .map(
                      (row) =>
                        `<tr>${row
                          .map((cell, idx) => `<td data-label="${esc(m.headers[idx] || "")}">${esc(cell)}</td>`)
                          .join("")}</tr>`
                    )
                    .join("")}
                </tbody>
              </table>
            </div>
            <div class="matrix-tip"><strong>${esc(m.tipTitle)}</strong> ${esc(m.tipBody)}</div>
          </article>
        `;
      })
      .join("");
    stage.innerHTML = html;
  }

  // ==================== VIEW: COMPARE PAIRS ====================
  function renderCompare(stage) {
    const items = getFilteredCompares();
    const doneCount = items.filter((x) => progress.compares[x.uid]).length;
    let html = `
      <div class="section-bar">
        <div>
          <h2>Distinguish &amp; Compare Pairs (${doneCount}/${items.length} mastered)</h2>
          <p class="section-desc">Interactive version of the Fold-and-Test sheets: explain the exact difference aloud, then reveal.</p>
        </div>
        <div class="controls-inline">
          <button id="revealAllCompare" class="btn" type="button">Reveal All</button>
          <button id="hideAllCompare" class="btn" type="button">Hide All</button>
        </div>
      </div>
    `;
    if (!items.length) {
      stage.innerHTML = html + `<div class="empty-state"><h3>No matching pairs</h3></div>`;
      return;
    }

    html += `<div class="card-grid-2">` + items
      .map((item) => {
        const cp = cpMeta(item.cp);
        const done = !!progress.compares[item.uid];
        const bClass = item.booklet === "concepts" ? "badge-concepts" : "badge-eval";
        const bText = item.booklet === "concepts" ? "Core Concepts" : "Evaluation";
        return `
          <div class="compare-card" data-uid="${item.uid}">
            <div class="compare-top">
              <span class="badge" style="background:${cp.color}18;color:${cp.color}">${item.cp}</span>
              <span class="badge ${bClass}">${bText}</span>
            </div>
            <p class="compare-prompt">${esc(item.prompt)}</p>
            <div class="compare-answer hidden" id="ans-${item.uid}">${esc(item.answer)}</div>
            <div class="compare-footer">
              <button class="btn toggle-ans-btn" data-target="ans-${item.uid}" type="button">Reveal Answer</button>
              <button class="btn ${done ? "btn-emerald" : ""} mark-compare-btn" data-uid="${item.uid}" type="button">${done ? "Got It ✓" : "Mark Got It"}</button>
            </div>
          </div>
        `;
      })
      .join("") + `</div>`;

    stage.innerHTML = html;

    $$(".toggle-ans-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const box = document.getElementById(btn.dataset.target);
        const hidden = box.classList.toggle("hidden");
        btn.textContent = hidden ? "Reveal Answer" : "Hide Answer";
      });
    });
    $("#revealAllCompare")?.addEventListener("click", () => {
      $$(".compare-answer").forEach((b) => b.classList.remove("hidden"));
      $$(".toggle-ans-btn").forEach((b) => (b.textContent = "Hide Answer"));
    });
    $("#hideAllCompare")?.addEventListener("click", () => {
      $$(".compare-answer").forEach((b) => b.classList.add("hidden"));
      $$(".toggle-ans-btn").forEach((b) => (b.textContent = "Reveal Answer"));
    });
    $$(".mark-compare-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.uid;
        progress.compares[id] = !progress.compares[id];
        saveProgress();
        render();
      });
    });
  }

  // ==================== VIEW: CASE DRILLS ====================
  function renderDrills(stage) {
    const items = getFilteredDrills();
    const doneCount = items.filter((x) => progress.drills[x.uid]?.done).length;
    let html = `
      <div class="section-bar">
        <div>
          <h2>Data, Diagram &amp; Scenario Drills (${doneCount}/${items.length} completed)</h2>
          <p class="section-desc">Write your diagnosis or measure recommendation first, then check the exact HKDSE key.</p>
        </div>
      </div>
    `;
    if (!items.length) {
      stage.innerHTML = html + `<div class="empty-state"><h3>No matching drills</h3></div>`;
      return;
    }
    html += `<div class="stack-list">` + items
      .map((d) => {
        const cp = cpMeta(d.cp);
        const saved = progress.drills[d.uid] || { text: "", done: false };
        const bClass = d.booklet === "concepts" ? "badge-concepts" : "badge-eval";
        const bText = d.booklet === "concepts" ? "DBQ Parts a–b Diagnosis" : "DBQ Part c Evaluation";
        return `
          <div class="drill-card">
            <div class="drill-head">
              <div style="display:flex;gap:7px;flex-wrap:wrap">
                <span class="badge" style="background:${cp.color}18;color:${cp.color}">${d.cp}</span>
                <span class="badge ${bClass}">${bText}</span>
              </div>
              <button class="btn ${saved.done ? "btn-emerald" : ""} drill-done-btn" data-uid="${d.uid}" type="button">${saved.done ? "Completed ✓" : "Mark Complete"}</button>
            </div>
            <p class="drill-clue">${esc(d.clue)}</p>
            <p class="drill-prompt">${esc(d.prompt.replace(/_+/g, " ___ "))}</p>
            <textarea class="scratchpad drill-input" data-uid="${d.uid}" placeholder="Type your concise key terms / arrow chain here before checking...">${esc(saved.text)}</textarea>
            <button class="btn btn-primary reveal-model-btn" data-target="model-${d.uid}" type="button">Check Model Answer</button>
            <div class="model-box hidden" id="model-${d.uid}">
              <strong>Self-Check Model Answer</strong>
              ${esc(d.answer)}
            </div>
          </div>
        `;
      })
      .join("") + `</div>`;
    stage.innerHTML = html;

    $$(".drill-input").forEach((ta) => {
      ta.addEventListener("input", () => {
        const id = ta.dataset.uid;
        progress.drills[id] = { ...(progress.drills[id] || {}), text: ta.value };
        saveProgress();
      });
    });
    $$(".reveal-model-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const box = document.getElementById(btn.dataset.target);
        const h = box.classList.toggle("hidden");
        btn.textContent = h ? "Check Model Answer" : "Hide Model Answer";
      });
    });
    $$(".drill-done-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.uid;
        const prev = progress.drills[id] || { text: "", done: false };
        progress.drills[id] = { ...prev, done: !prev.done };
        saveProgress();
        render();
      });
    });
  }

  // ==================== VIEW: SPOT-THE-TRAP ====================
  function renderTraps(stage) {
    const items = getFilteredTraps();
    const doneCount = items.filter((x) => progress.traps[x.uid]?.done).length;
    let html = `
      <div class="section-bar">
        <div>
          <h2>Spot-the-Exam-Trap Surgery (${doneCount}/${items.length} fixed)</h2>
          <p class="section-desc">Every statement below contains a classic HKDSE misconception or over-generalisation. Write the exact correction.</p>
        </div>
      </div>
    `;
    if (!items.length) {
      stage.innerHTML = html + `<div class="empty-state"><h3>No matching traps</h3></div>`;
      return;
    }
    html += `<div class="stack-list">` + items
      .map((t) => {
        const cp = cpMeta(t.cp);
        const saved = progress.traps[t.uid] || { text: "", done: false };
        const bClass = t.booklet === "concepts" ? "badge-concepts" : "badge-eval";
        const bText = t.booklet === "concepts" ? "Concept Trap" : "Evaluation Trap";
        return `
          <div class="drill-card">
            <div class="drill-head">
              <div style="display:flex;gap:7px;flex-wrap:wrap">
                <span class="badge" style="background:${cp.color}18;color:${cp.color}">${esc(t.tag)}</span>
                <span class="badge ${bClass}">${bText}</span>
              </div>
              <button class="btn ${saved.done ? "btn-emerald" : ""} trap-done-btn" data-uid="${t.uid}" type="button">${saved.done ? "Trap Fixed ✓" : "Mark Fixed"}</button>
            </div>
            <p class="trap-quote">${esc(t.statement)}</p>
            <textarea class="scratchpad trap-input" data-uid="${t.uid}" placeholder="Spot the error and write your geographical fix...">${esc(saved.text)}</textarea>
            <button class="btn btn-primary reveal-model-btn" data-target="trap-${t.uid}" type="button">Reveal Exact Fix</button>
            <div class="model-box hidden" id="trap-${t.uid}">
              <strong>Geographical Correction</strong>
              ${esc(t.fix)}
            </div>
          </div>
        `;
      })
      .join("") + `</div>`;
    stage.innerHTML = html;

    $$(".trap-input").forEach((ta) => {
      ta.addEventListener("input", () => {
        const id = ta.dataset.uid;
        progress.traps[id] = { ...(progress.traps[id] || {}), text: ta.value };
        saveProgress();
      });
    });
    $$(".reveal-model-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const box = document.getElementById(btn.dataset.target);
        const h = box.classList.toggle("hidden");
        btn.textContent = h ? "Reveal Exact Fix" : "Hide Fix";
      });
    });
    $$(".trap-done-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.uid;
        const prev = progress.traps[id] || { text: "", done: false };
        progress.traps[id] = { ...prev, done: !prev.done };
        saveProgress();
        render();
      });
    });
  }

  // ==================== VIEW: UPGRADE LAB ====================
  function renderUpgrades(stage) {
    const items = getFilteredUpgrades();
    const doneCount = items.filter((x) => progress.upgrades[x.uid]?.done).length;
    let html = `
      <div class="section-bar">
        <div>
          <h2>Weak-to-Top-Band Answer Upgrade Lab (${doneCount}/${items.length} upgraded)</h2>
          <p class="section-desc">Rebuild 1-mark / Band-2 sentences into full causal chains and balanced conditional judgements.</p>
        </div>
      </div>
    `;
    if (!items.length) {
      stage.innerHTML = html + `<div class="empty-state"><h3>No matching upgrades</h3></div>`;
      return;
    }
    html += `<div class="stack-list">` + items
      .map((u) => {
        const cp = cpMeta(u.cp);
        const saved = progress.upgrades[u.uid] || { text: "", done: false };
        const bClass = u.booklet === "concepts" ? "badge-concepts" : "badge-eval";
        const bText = u.booklet === "concepts" ? "Causal-Chain Upgrade" : "Band-2 → Top-Band Evaluation";
        return `
          <div class="drill-card">
            <div class="drill-head">
              <div style="display:flex;gap:7px;flex-wrap:wrap">
                <span class="badge" style="background:${cp.color}18;color:${cp.color}">${esc(u.tag)}</span>
                <span class="badge ${bClass}">${bText}</span>
              </div>
              <button class="btn ${saved.done ? "btn-emerald" : ""} upg-done-btn" data-uid="${u.uid}" type="button">${saved.done ? "Upgraded ✓" : "Mark Upgraded"}</button>
            </div>
            <p class="weak-quote">${esc(u.weak)}</p>
            <p class="drill-prompt"><strong>${esc(u.cue)}</strong></p>
            <textarea class="scratchpad upg-input" data-uid="${u.uid}" style="min-height:84px" placeholder="Write your full-mark upgraded paragraph here...">${esc(saved.text)}</textarea>
            <button class="btn btn-primary reveal-model-btn" data-target="upg-${u.uid}" type="button">Compare With Model Top-Band Answer</button>
            <div class="model-box hidden" id="upg-${u.uid}">
              <strong>Model Top-Band Answer</strong>
              ${esc(u.model)}
            </div>
          </div>
        `;
      })
      .join("") + `</div>`;
    stage.innerHTML = html;

    $$(".upg-input").forEach((ta) => {
      ta.addEventListener("input", () => {
        const id = ta.dataset.uid;
        progress.upgrades[id] = { ...(progress.upgrades[id] || {}), text: ta.value };
        saveProgress();
      });
    });
    $$(".reveal-model-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const box = document.getElementById(btn.dataset.target);
        const h = box.classList.toggle("hidden");
        btn.textContent = h ? "Compare With Model Top-Band Answer" : "Hide Model Answer";
      });
    });
    $$(".upg-done-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.uid;
        const prev = progress.upgrades[id] || { text: "", done: false };
        progress.upgrades[id] = { ...prev, done: !prev.done };
        saveProgress();
        render();
      });
    });
  }

  // ==================== VIEW: TIMED WORKOUTS ====================
  function fmtTime(sec) {
    const m = Math.floor(sec / 60);
    const s = sec % 60;
    return `${String(m).padStart(2, "0")}:${String(s).padStart(2, "0")}`;
  }

  function renderWorkouts(stage) {
    const items = getFilteredWorkouts();
    let html = `
      <div class="section-bar">
        <div>
          <h2>Timed DBQ &amp; Essay Exam Workouts</h2>
          <p class="section-desc">Start the countdown timer, plan all 6 moves under exam pressure, then audit with the self-marking checklist.</p>
        </div>
      </div>
    `;
    if (!items.length) {
      stage.innerHTML = html + `<div class="empty-state"><h3>No matching workouts</h3></div>`;
      return;
    }

    html += items
      .map((w) => {
        const cp = cpMeta(w.cp);
        if (!timers[w.uid]) timers[w.uid] = { remaining: w.mins * 60, running: false, intervalId: null };
        const t = timers[w.uid];
        const saved = progress.workouts[w.uid] || { steps: [], checks: [] };
        const bClass = w.booklet === "concepts" ? "badge-concepts" : "badge-eval";
        const bText = w.booklet === "concepts" ? "Booklet 1 · DBQ Parts (a)–(b)" : "Booklet 2 · DBQ Part (c) / Essay";
        return `
          <section class="workout-card">
            <div class="workout-top">
              <div>
                <div style="display:flex;gap:7px;flex-wrap:wrap">
                  <span class="badge" style="background:${cp.color}18;color:${cp.color}">${esc(w.tag)}</span>
                  <span class="badge ${bClass}">${bText}</span>
                </div>
                <p class="workout-q">${esc(w.question)}</p>
              </div>
              <div class="timer-box">
                <span class="timer-display ${t.remaining <= 60 ? "urgent" : ""}" id="timer-${w.uid}">${fmtTime(t.remaining)}</span>
                <button class="btn btn-primary timer-toggle-btn" data-uid="${w.uid}" type="button">${t.running ? "Pause" : "Start"}</button>
                <button class="btn timer-reset-btn" data-uid="${w.uid}" data-mins="${w.mins}" type="button">Reset</button>
              </div>
            </div>

            <div class="steps-grid">
              ${w.steps
                .map(
                  (st, i) => `
                  <div class="step-box">
                    <label for="w-${w.uid}-${i}">${esc(st)}</label>
                    <textarea id="w-${w.uid}-${i}" class="scratchpad wk-step-input" data-uid="${w.uid}" data-idx="${i}" placeholder="Write bullet points / arrow chain...">${esc((saved.steps || [])[i] || "")}</textarea>
                  </div>`
                )
                .join("")}
            </div>

            <div class="checklist-box">
              <h4>Self-Marking Checklist</h4>
              ${w.checklist
                .map(
                  (c, i) => `
                  <label class="check-row">
                    <input type="checkbox" class="wk-check-input" data-uid="${w.uid}" data-idx="${i}" ${(saved.checks || [])[i] ? "checked" : ""} />
                    <span>${esc(c)}</span>
                  </label>`
                )
                .join("")}
            </div>
          </section>
        `;
      })
      .join("");

    stage.innerHTML = html;

    $$(".wk-step-input").forEach((ta) => {
      ta.addEventListener("input", () => {
        const id = ta.dataset.uid, idx = Number(ta.dataset.idx);
        const cur = progress.workouts[id] || { steps: [], checks: [] };
        cur.steps[idx] = ta.value;
        progress.workouts[id] = cur;
        saveProgress();
      });
    });

    $$(".wk-check-input").forEach((cb) => {
      cb.addEventListener("change", () => {
        const id = cb.dataset.uid, idx = Number(cb.dataset.idx);
        const cur = progress.workouts[id] || { steps: [], checks: [] };
        cur.checks[idx] = cb.checked;
        progress.workouts[id] = cur;
        saveProgress();
      });
    });

    $$(".timer-toggle-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.uid;
        const t = timers[id];
        if (t.running) {
          clearInterval(t.intervalId);
          t.running = false;
          btn.textContent = "Start";
        } else {
          t.running = true;
          btn.textContent = "Pause";
          t.intervalId = setInterval(() => {
            if (t.remaining > 0) {
              t.remaining--;
              const el = document.getElementById(`timer-${id}`);
              if (el) {
                el.textContent = fmtTime(t.remaining);
                el.classList.toggle("urgent", t.remaining <= 60);
              }
            } else {
              clearInterval(t.intervalId);
              t.running = false;
              btn.textContent = "Time Up";
            }
          }, 1000);
        }
      });
    });

    $$(".timer-reset-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.uid;
        const mins = Number(btn.dataset.mins);
        const t = timers[id];
        clearInterval(t.intervalId);
        t.running = false;
        t.remaining = mins * 60;
        render();
      });
    });
  }

  // ==================== PROGRESS MODAL ====================
  function openProgressModal() {
    const totalCards = DATA.flashcards.length;
    const mastered = DATA.flashcards.filter((c) => progress.cards[c.uid] === "mastered").length;
    const learning = DATA.flashcards.filter((c) => progress.cards[c.uid] === "learning").length;
    const review = DATA.flashcards.filter((c) => progress.cards[c.uid] === "review").length;
    const drillsDone =
      Object.values(progress.compares).filter(Boolean).length +
      Object.values(progress.drills).filter((x) => x.done).length +
      Object.values(progress.traps).filter((x) => x.done).length +
      Object.values(progress.upgrades).filter((x) => x.done).length;
    const drillsTotal = DATA.compares.length + DATA.drills.length + DATA.traps.length + DATA.upgrades.length;

    const cpBars = DATA.meta.cps
      .map((cp) => {
        const cpCards = DATA.flashcards.filter((c) => c.cp === cp.code);
        const cpMastered = cpCards.filter((c) => progress.cards[c.uid] === "mastered").length;
        const pct = cpCards.length ? Math.round((cpMastered / cpCards.length) * 100) : 0;
        return `
          <div class="cp-stat-item">
            <div class="cp-stat-head">
              <span>${cp.code} &middot; ${esc(cp.name)}</span>
              <span>${cpMastered} / ${cpCards.length} cards (${pct}%)</span>
            </div>
            <div class="cp-bar"><div class="cp-bar-fill" style="width:${pct}%;background:${cp.color}"></div></div>
          </div>
        `;
      })
      .join("");

    $("#progressModalBody").innerHTML = `
      <div class="stat-row">
        <div class="stat-tile"><strong style="color:var(--emerald)">${mastered}/${totalCards}</strong><span>Cards Mastered</span></div>
        <div class="stat-tile"><strong style="color:var(--crimson)">${review}</strong><span>Needs Review</span></div>
        <div class="stat-tile"><strong style="color:var(--accent)">${drillsDone}/${drillsTotal}</strong><span>Drills Completed</span></div>
      </div>
      <h3 style="margin:0 0 10px;font-size:14px;color:var(--ink-secondary)">Flashcard Mastery by Topic (CP1–CP7 + EP1–EP2)</h3>
      ${cpBars}
      <p style="margin:14px 0 0;font-size:12.5px;color:var(--ink-muted)">Getting There: ${learning} cards. Filter Flashcards by "Needs Review" before tests to focus on weak spots.</p>
    `;
    $("#progressModal").classList.remove("hidden");
  }

  // ==================== VIEW: ISSUE SCANNER ====================
  async function loadIssues() {
    try {
      const resp = await fetch("issues.json", { cache: "no-store" });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const data = await resp.json();
      scannerData = { ...data, loaded: true, error: false };
    } catch {
      scannerData = { updatedAt: "", aiEnabled: false, issues: [], loaded: true, error: true };
    }
    updateTabCounts();
    if (state.mode === "scanner") render();
  }

  function renderScanner(stage) {
    const items = getFilteredIssues();
    const aiCount = (scannerData.issues || []).filter((x) => x.aiEnriched).length;

    const q = state.search.trim().toLowerCase();
    const baseIssues = (scannerData.issues || []).filter((it) => {
      if (state.scanMinScore && (it.score || 0) < state.scanMinScore) return false;
      if (state.scanAiOnly && !it.aiEnriched) return false;
      if (q) {
        const hay = [
          it.title, it.summary, it.source, it.cp, it.subtopic, it.subtopicLabel,
          it.examHook, ...(it.keywords || []), it.aiAngle?.dbq_q || "",
        ].join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });

    const cp2River = baseIssues.filter((x) => x.cp === "CP2" && x.subtopic === "river").length;
    const cp2Coast = baseIssues.filter((x) => x.cp === "CP2" && x.subtopic === "coast").length;
    const cp3Steel = baseIssues.filter((x) => x.cp === "CP3" && x.subtopic === "iron_steel").length;
    const cp3It = baseIssues.filter((x) => x.cp === "CP3" && x.subtopic === "it_industry").length;

    let subRailHtml = "";
    if (state.cp === "CP2") {
      subRailHtml = `
        <div class="scanner-subrail" role="group" aria-label="CP2 Hong Kong local subtopics">
          <button class="sub-pill ${state.scanSubtopic === "all" ? "active" : ""}" data-subtopic="all" type="button">All CP2 &middot; HK Local (${cp2River + cp2Coast})</button>
          <button class="sub-pill ${state.scanSubtopic === "river" ? "active" : ""}" data-subtopic="river" type="button">River (${cp2River})</button>
          <button class="sub-pill ${state.scanSubtopic === "coast" ? "active" : ""}" data-subtopic="coast" type="button">Coast (${cp2Coast})</button>
          <span class="badge badge-hk">HK Local Cases Only</span>
        </div>`;
    } else if (state.cp === "CP3") {
      subRailHtml = `
        <div class="scanner-subrail" role="group" aria-label="CP3 industry subtopics">
          <button class="sub-pill ${state.scanSubtopic === "all" ? "active" : ""}" data-subtopic="all" type="button">All CP3 (${cp3Steel + cp3It})</button>
          <button class="sub-pill ${state.scanSubtopic === "iron_steel" ? "active" : ""}" data-subtopic="iron_steel" type="button">Iron &amp; Steel (${cp3Steel})</button>
          <button class="sub-pill ${state.scanSubtopic === "it_industry" ? "active" : ""}" data-subtopic="it_industry" type="button">IT Industry (${cp3It})</button>
        </div>`;
    } else if (state.cp === "ALL") {
      subRailHtml = `
        <div class="scanner-subrail" role="group" aria-label="Split topic shortcuts">
          <span class="subrail-label">Split Topics:</span>
          <button class="sub-pill" data-jump-cp="CP2" data-subtopic="river" type="button">CP2 &middot; River (HK) (${cp2River})</button>
          <button class="sub-pill" data-jump-cp="CP2" data-subtopic="coast" type="button">CP2 &middot; Coast (HK) (${cp2Coast})</button>
          <button class="sub-pill" data-jump-cp="CP3" data-subtopic="iron_steel" type="button">CP3 &middot; Iron &amp; Steel (${cp3Steel})</button>
          <button class="sub-pill" data-jump-cp="CP3" data-subtopic="it_industry" type="button">CP3 &middot; IT Industry (${cp3It})</button>
        </div>`;
    }

    let html = `
      <div class="section-bar">
        <div>
          <h2>HKDSE Geography Issue Scanner</h2>
          <p class="section-desc">Daily automated scout of HK local cases (CP2 River &amp; Coast, CP4, CP7) &amp; global industry/hazard solutions (CP3 Iron &amp; Steel / IT Industry, CP1, CP5, CP6, CP7).</p>
        </div>
        <div class="controls-inline">
          <select id="scanRegionSel" class="select-pill" aria-label="Filter source region">
            <option value="all" ${state.scanRegion === "all" ? "selected" : ""}>All Sources</option>
            <option value="hk_gov" ${state.scanRegion === "hk_gov" ? "selected" : ""}>HK Local &amp; Technical (CP2/4/7)</option>
            <option value="global" ${state.scanRegion === "global" ? "selected" : ""}>Global Issues &amp; Measures</option>
          </select>
          <select id="scanScoreSel" class="select-pill" aria-label="Filter DBQ potential">
            <option value="0" ${state.scanMinScore === 0 ? "selected" : ""}>All Exam Potential</option>
            <option value="4" ${state.scanMinScore === 4 ? "selected" : ""}>Top DBQ Picks (4–5★)</option>
          </select>
          ${aiCount > 0 ? `<button id="scanAiBtn" class="btn ${state.scanAiOnly ? "btn-primary" : ""}" type="button">AI Angles Only (${aiCount})</button>` : ""}
          <a class="btn" style="text-decoration:none" href="digests/LATEST_WEEKLY_DIGEST.md" target="_blank" rel="noopener">Weekly Digest (MD)</a>
        </div>
      </div>

      <div class="scanner-banner">
        <div class="scanner-meta">
          <span class="live-dot" aria-hidden="true"></span>
          <span><strong>Auto-Scout:</strong> Daily at 07:30 HKT via GitHub Actions</span>
          ${scannerData.updatedAt ? `<span>&middot; Last scanned: <strong>${esc(scannerData.updatedAt)}</strong></span>` : ""}
          ${scannerData.aiEnabled ? `<span class="badge badge-ai">Gemini AI DBQ Angles Active</span>` : `<span class="badge">Syllabus Rule Scorer Active</span>`}
        </div>
        <span style="font-size:12.5px;color:var(--ink-muted)">Showing <strong>${items.length}</strong> scouted cases</span>
      </div>
      ${subRailHtml}
    `;

    if (!scannerData.loaded) {
      stage.innerHTML = html + `<div class="empty-state"><h3>Loading latest scouted HKDSE issues...</h3></div>`;
      return;
    }

    if (!items.length) {
      const emptyMsg = state.cp === "CP2" && state.scanRegion === "global"
        ? "CP2 only tracks Hong Kong local river &amp; coastal cases. Switch the source filter to &ldquo;All Sources&rdquo; or &ldquo;HK Local &amp; Technical&rdquo;."
        : "Try switching to &ldquo;All Sources&rdquo;, &ldquo;All Topics&rdquo;, or lowering the star threshold.";
      stage.innerHTML = html + `<div class="empty-state"><h3>No scouted issues match this filter</h3><p>${emptyMsg}</p></div>`;
      bindScannerControls();
      return;
    }

    html += `<div class="stack-list">` + items
      .map((it) => {
        const stars = "★".repeat(it.score || 3) + "☆".repeat(5 - (it.score || 3));
        const regionBadge = it.region === "hk_gov"
          ? `<span class="badge badge-hk">HK Gov / Technical</span>`
          : `<span class="badge badge-global">Global Issue / Measure</span>`;

        const angleBlock = it.aiEnriched && it.aiAngle
          ? `
            <div class="issue-angle">
              <strong>AI-Generated HKDSE DBQ / Essay Angle</strong>
              ${esc(it.aiAngle.dbq_q)}
              <div class="ai-lens-grid">
                <div class="ai-lens-box"><span style="color:var(--emerald)">Merits</span>${esc(it.aiAngle.merits)}</div>
                <div class="ai-lens-box"><span style="color:var(--crimson)">Limitations</span>${esc(it.aiAngle.limits)}</div>
                <div class="ai-lens-box"><span style="color:var(--accent)">Condition</span>${esc(it.aiAngle.condition)}</div>
              </div>
            </div>`
          : `
            <div class="issue-angle">
              <strong>HKDSE DBQ &amp; Evaluation Angle (${esc(it.cp)}${it.subtopicLabel ? " &middot; " + esc(it.subtopicLabel) : ""})</strong>
              ${esc(it.examHook)}
            </div>`;

        return `
          <article class="issue-card">
            <div class="issue-top">
              <div class="issue-badges">
                ${(it.cps || [it.cp]).map((c) => {
                  const m = cpMeta(c);
                  return `<span class="badge" style="background:${m.color}18;color:${m.color}">${esc(c)}</span>`;
                }).join("")}
                ${it.subtopicLabel ? `<span class="badge badge-subtopic badge-sub-${esc(it.subtopic)}">${esc(it.subtopicLabel)}</span>` : ""}
                ${regionBadge}
                ${it.aiEnriched ? `<span class="badge badge-ai">AI Enriched</span>` : ""}
              </div>
              <span class="star-rating" title="DBQ / Essay Exam Potential: ${it.score}/5">${stars}</span>
            </div>

            <h3 class="issue-title"><a href="${esc(it.url)}" target="_blank" rel="noopener">${esc(it.title)} &nearr;</a></h3>
            ${(it.summary || "").replace(/\W+/g, "").toLowerCase().startsWith((it.title || "").replace(/\W+/g, "").toLowerCase().slice(0, 32))
              ? ""
              : `<p class="issue-summary">${esc(it.summary)}</p>`}

            ${angleBlock}

            <div class="issue-foot">
              <div class="signal-list">
                <span>${esc(it.source)} &middot; ${esc(it.published)}</span>
                ${(it.signals || []).map((s) => `<span class="signal-tag">${esc(s)}</span>`).join("")}
              </div>
              <button class="btn jump-cp-btn" data-cp="${esc(it.cp)}" type="button">Revise ${esc(it.cp)} Flashcards &rarr;</button>
            </div>
          </article>
        `;
      })
      .join("") + `</div>`;

    stage.innerHTML = html;
    bindScannerControls();
  }

  function bindScannerControls() {
    $("#scanRegionSel")?.addEventListener("change", (e) => {
      state.scanRegion = e.target.value;
      render();
    });
    $("#scanScoreSel")?.addEventListener("change", (e) => {
      state.scanMinScore = Number(e.target.value);
      render();
    });
    $("#scanAiBtn")?.addEventListener("click", () => {
      state.scanAiOnly = !state.scanAiOnly;
      render();
    });
    $$(".sub-pill[data-subtopic]").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (btn.dataset.jumpCp) {
          state.cp = btn.dataset.jumpCp;
        }
        if (state.cp === "CP2" && state.scanRegion === "global") {
          state.scanRegion = "all";
        }
        state.scanSubtopic = btn.dataset.subtopic;
        renderCpRail();
        render();
      });
    });
    $$(".jump-cp-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.cp = btn.dataset.cp;
        state.scanSubtopic = "all";
        state.mode = "flashcards";
        state.fcIndex = 0;
        state.fcFlipped = false;
        syncActiveModeTab();
        renderCpRail();
        render();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });
  }

  // ==================== VIEW: GIS MAPS ====================
  function renderMaps(stage) {
    const maps = getFilteredMaps();
    if (!maps.length) {
      stage.innerHTML = `
        <div class="section-bar">
          <div>
            <h2>CP2, CP5 &amp; CP7 Interactive GIS Maps</h2>
            <p class="section-desc">Layered interactive GIS maps for Tai Chung Hau river fieldwork, Sahel, Southern California, and climate change impacts.</p>
          </div>
        </div>
        <div class="empty-state">
          <h3>No GIS maps match the current CP filter or search</h3>
          <p>Switch the topic rail to <strong>All Topics</strong>, <strong>CP2 · Rivers &amp; Coasts</strong>, <strong>CP5 · Farming</strong>, or <strong>CP7 · Climate</strong>, or clear your search.</p>
        </div>
      `;
      return;
    }

    if (!maps.some((m) => m.id === state.activeMapId)) {
      state.activeMapId = maps[0].id;
    }
    const active = maps.find((m) => m.id === state.activeMapId) || maps[0];
    const theme = progress.theme || "light";
    const embedUrl = `${active.url}?embed=1&theme=${encodeURIComponent(theme)}`;

    const cardsHtml = maps.map((m) => {
      const cp = cpMeta(m.cp);
      const isAct = m.id === active.id;
      return `
        <article class="map-card ${isAct ? "active" : ""}" data-map-id="${m.id}" tabindex="0" role="button" aria-pressed="${isAct}">
          <div class="map-card-top">
            <span class="cp-badge" style="background:${cp.color}">${m.cp} &middot; ${esc(cp.short)}</span>
            <span class="tag">${m.layers.length} layers</span>
          </div>
          <h3>${esc(m.title)}</h3>
          <p>${esc(m.subtitle)}</p>
          <p style="font-size:12.2px;color:var(--ink-muted)">${esc(m.examFocus)}</p>
          <div class="map-card-actions">
            <span class="btn ${isAct ? "btn-primary" : ""}" style="pointer-events:none">${isAct ? "Viewing Below" : "Load Map"}</span>
            <a class="btn" href="${m.url}" target="_blank" rel="noopener" onclick="event.stopPropagation()">Open Full-Screen &nearr;</a>
          </div>
        </article>
      `;
    }).join("");

    stage.innerHTML = `
      <div class="section-bar">
        <div>
          <h2>CP2, CP5 &amp; CP7 Interactive GIS Maps</h2>
          <p class="section-desc">Toggle layers inside one unified map, read real coordinates &amp; elevation under your cursor, and trace spatial patterns.</p>
        </div>
      </div>

      <div class="maps-grid">${cardsHtml}</div>

      <div class="map-frame-shell">
        <div class="map-frame-bar">
          <strong>${esc(active.title)}</strong>
          <div class="controls-inline">
            <a class="btn btn-primary" href="${active.url}" target="_blank" rel="noopener">Open Full-Screen Map &nearr;</a>
          </div>
        </div>
        <iframe id="gisMapFrame" class="map-iframe" src="${embedUrl}" title="${esc(active.title)}" loading="lazy"></iframe>
      </div>

      ${active.cp === "CP2" ? `
      <div class="matrix-card">
        <div class="matrix-head">
          <div>
            <h3>CP2 Fieldwork Spatial Matrix &mdash; Tai Chung Hau, Sai Kung (12 Dec 2026)</h3>
            <p>Connecting GPS location, channel cross-section, hydraulic roughness, bedload &amp; water quality across Sites A&ndash;C</p>
          </div>
        </div>
        <div class="matrix-table-wrap">
          <table class="matrix-table">
            <thead>
              <tr>
                <th>Site &amp; WGS84 Coords</th>
                <th>Channel (W &times; d &rarr; Area)</th>
                <th>Velocity &amp; Discharge</th>
                <th>Bedload (Max/Min &amp; R)</th>
                <th>Water Quality &amp; Land Use</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td><strong>Site A</strong> (~25.1 m)<br/><code>22.37363, 114.25660</code></td>
                <td>4.67 m &times; 0.382 m &rarr; <strong>1.783 m&sup2;</strong></td>
                <td>0.134 m/s &middot; <strong>0.239 m&sup3;/s</strong></td>
                <td>4.73 / 2.43 cm &middot; R <strong>3.67</strong></td>
                <td>20.0 &deg;C &middot; <strong>159.7% DO</strong> &middot; pH 9.18 &middot; Shaded boulder pool</td>
              </tr>
              <tr>
                <td><strong>Site B</strong> (~6.4 m)<br/><code>22.37298, 114.25952</code></td>
                <td>2.60 m &times; 0.106 m &rarr; <strong>0.276 m&sup2;</strong></td>
                <td><strong>0.291 m/s</strong> &middot; 0.080 m&sup3;/s</td>
                <td>9.23 / 2.07 cm &middot; R <strong>4.17</strong></td>
                <td>20.6 &deg;C &middot; 94.1% DO &middot; pH 8.84 &middot; Pre-confluence shallow riffle</td>
              </tr>
              <tr>
                <td><strong>Site C</strong> (~5.0 m)<br/><code>22.37286, 114.25970</code></td>
                <td>4.90 m &times; 0.496 m &rarr; <strong>2.430 m&sup2;</strong></td>
                <td>0.271 m/s &middot; <strong>0.659 m&sup3;/s</strong></td>
                <td>7.73 / 4.87 cm &middot; R <strong>3.33</strong></td>
                <td>20.8 &deg;C &middot; 93.8% DO &middot; pH 8.60 &middot; Post-confluence highway viaduct</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="matrix-tip"><strong>Fieldwork Link:</strong> Click <em>Zoom Confluence (B &amp; C)</em> in the map above to inspect the 22.8 m gap separating pre-confluence Site B from post-confluence Site C.</div>
      </div>` : ""}

      ${active.cp === "CP7" ? `
      <div class="matrix-card">
        <div class="matrix-head">
          <div>
            <h3>CP7 5-Sphere Climate Change Impacts Matrix &mdash; Global vs. Hong Kong</h3>
            <p>Exam comparison of Atmospheric, Hydrological, Lithological, Biological &amp; Human cascades across global data and Hong Kong local evidence.</p>
          </div>
        </div>
        <div class="matrix-table-wrap">
          <table class="matrix-table">
            <thead>
              <tr>
                <th>Sphere / System</th>
                <th>Global Spatial Signal &amp; Processes</th>
                <th>Hong Kong Local Evidence &amp; Responses</th>
              </tr>
            </thead>
            <tbody>
              <tr>
                <td>1. Atmospheric</td>
                <td>NASA GISTEMP v4 warming; Arctic amplification (+2.75 &deg;C &ge;70&deg;N vs +0.87 &deg;C tropics, ~3.2&times;) driven by ice-albedo positive feedback.</td>
                <td>HKO urban vs rural divergence: urban Tsim Sha Tsui (+0.18 &deg;C/decade) warms faster than rural Ta Kwu Ling (+0.10 &deg;C/decade) due to Urban Heat Island (UHI).</td>
              </tr>
              <tr>
                <td>2. Hydrological</td>
                <td>NSIDC Sep Arctic sea-ice extent shrank 33.7% (6.94 &rarr; 4.61 M km&sup2;, 1979&ndash;2025); land ice &amp; glacier melt accelerates sea-level rise and GLOFs.</td>
                <td>&lt;5 m coastal lowlands (Yuen Long, Tai O, Tseung Kwan O) exposed to typhoon storm surges; 267 DSD flood sites (37 storm-surge vs 230 extreme-rain flash floods).</td>
              </tr>
              <tr>
                <td>3. Lithological</td>
                <td>Northern Hemisphere permafrost thaw weakens foundations and pipelines, triggers thermokarst slumping, and releases CH<sub>4</sub> &amp; CO<sub>2</sub> (positive feedback).</td>
                <td>Extreme monsoon/typhoon rainfall saturates steep colluvial &amp; weathered volcanic/granite slopes (Tai Mo Shan, Po Shan, 2023 Black Rainstorm) &rarr; CEDD/LPMitP stabilisation.</td>
              </tr>
              <tr>
                <td>4. Biological</td>
                <td>Tropical coral reef thermal bleaching (e.g. Great Barrier Reef), poleward/upslope biome shifts, and phenological mismatch across habitats.</td>
                <td>Hoi Ha Wan stony corals suffer summer bleaching spikes; Mai Po &amp; Inner Deep Bay intertidal mangroves face sea-level &ldquo;coastal squeeze&rdquo;.</td>
              </tr>
              <tr>
                <td>5. Human</td>
                <td>Spatial climate-justice mismatch (high per-capita/cumulative CO<sub>2</sub> emitters vs disproportionate coastal/dryland vulnerability); mitigation vs adaptation trade-offs.</td>
                <td>Storm-surge barriers &amp; pumps (Tai O, Happy Valley underground storage tank), Sponge City permeability, and HK Climate Action Plan 2050 net-zero measures.</td>
              </tr>
            </tbody>
          </table>
        </div>
        <div class="matrix-tip"><strong>DBQ Exam Link:</strong> Always chain <em>Atmospheric warming &rarr; Hydrological/Lithological/Biological impact &rarr; Human hazard or inequity</em>, then evaluate mitigation (CO<sub>2</sub> cuts) vs adaptation (sea walls, LPMitP, urban greening).</div>
      </div>` : ""}

      <div class="matrix-card"${active.cp !== "CP5" ? ' style="display:none"' : ""}>
        <div class="matrix-header">
          <div>
            <h3>CP5 GIS Comparison &mdash; Sahel vs. Southern California Farming Systems</h3>
            <div class="matrix-sub">How rainfall, relief, and human modification produce contrasting agricultural trajectories</div>
          </div>
        </div>
        <table class="matrix-table">
          <thead>
            <tr>
              <th>Factor</th>
              <th>Sahel (100&ndash;600 mm/yr)</th>
              <th>Southern California (Mediterranean &amp; Arid)</th>
            </tr>
          </thead>
          <tbody>
            <tr>
              <td data-label="Factor">Rainfall &amp; Water Balance</td>
              <td data-label="Sahel">Brief unreliable summer monsoon; year-round heat (no cold winter) drives high Ep and chronic P &lt; Ep soil moisture deficit.</td>
              <td data-label="Southern California">Winter cyclonic rain + dry sunny summers; western windward slopes wet (500&ndash;1,000+ mm), inland valleys &lt;100&ndash;250 mm rain shadow.</td>
            </tr>
            <tr>
              <td data-label="Factor">Relief &amp; Soils</td>
              <td data-label="Sahel">Gentle plains &amp; sandy/crusted soils; low relief allows rapid storm sheet wash unless trapped by zaï pits or stone bunds.</td>
              <td data-label="Southern California">High Coast, Transverse, Peninsular &amp; Sierra ranges force orographic rain; flat San Joaquin &amp; below-sea-level Imperial Valley (&minus;70 m) enable mechanisation.</td>
            </tr>
            <tr>
              <td data-label="Factor">Human Modification</td>
              <td data-label="Sahel">Mostly low-capital rain-fed millet/sorghum, nomadic herding (&lt;200 mm), and local exotic-river irrigation (Office du Niger, Gezira).</td>
              <td data-label="Southern California">Mega water transfers (SWP California Aqueduct 587 m lift, CVP Friant-Kern, All-American &amp; Coachella Canals) + GIS/GPS precision drip.</td>
            </tr>
            <tr>
              <td data-label="Factor">Key Negative Trade-offs</td>
              <td data-label="Sahel">Overgrazing, shortened fallows &amp; fuelwood clearing trigger desertification; Lake Chad recession intensifies conflict.</td>
              <td data-label="Southern California">Topsoil salinisation, &gt;8 m groundwater subsidence (Westside), Salton Sea toxic saline runoff &amp; Owens Dry Lake dust.</td>
            </tr>
          </tbody>
        </table>
      </div>
    `;

    $$(".map-card").forEach((card) => {
      const select = () => {
        state.activeMapId = card.dataset.mapId;
        renderMaps(stage);
      };
      card.addEventListener("click", select);
      card.addEventListener("keydown", (e) => {
        if (e.key === "Enter" || e.key === " ") {
          e.preventDefault();
          select();
        }
      });
    });
  }

  // ==================== VIEW: ILLUSTRATED STUDY NOTES ====================
  async function loadNotesIndex() {
    try {
      const resp = await fetch("notes/index.json", { cache: "no-store" });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const data = await resp.json();
      notesIndex = { ...data, loaded: true, error: false };
      if (!state.activeNoteId && notesIndex.modules?.length && notesIndex.modules[0].notes?.length) {
        state.activeNoteMod = notesIndex.modules[0].code;
        state.activeNoteId = notesIndex.modules[0].notes[0].id;
      }
      handleNotesHash();
    } catch {
      notesIndex = { totalNotes: 0, totalFigures: 0, modules: [], loaded: true, error: true };
    }
    updateTabCounts();
    if (state.mode === "notes") render();
  }

  async function loadNotesModule(modCode) {
    if (notesModuleCache[modCode]) return notesModuleCache[modCode];
    const resp = await fetch(`notes/modules/${modCode.toLowerCase()}.json`, { cache: "no-store" });
    if (!resp.ok) throw new Error("HTTP " + resp.status);
    const data = await resp.json();
    notesModuleCache[modCode] = data;
    return data;
  }

  function findNoteModuleById(noteId) {
    for (const m of notesIndex.modules || []) {
      if ((m.notes || []).some((n) => n.id === noteId)) return m.code;
    }
    return null;
  }

  function handleNotesHash() {
    const h = window.location.hash || "";
    if (!h.startsWith("#notes")) return;
    const targetId = h.slice("#notes/".length).trim();
    if (targetId) {
      const foundMod = findNoteModuleById(targetId);
      if (foundMod) {
        state.activeNoteMod = foundMod;
        state.activeNoteId = targetId;
        if (isRailCode(foundMod)) {
          state.cp = foundMod;
          renderCpRail();
        }
      }
    }
    state.mode = "notes";
    syncActiveModeTab();
  }

  function handleRouteHash() {
    const raw = (window.location.hash || "").replace(/^#/, "").trim();
    if (!raw) return;
    const parts = raw.split("/").filter(Boolean);
    const root = (parts[0] || "").toLowerCase();

    if (root === "notes") {
      handleNotesHash();
      return;
    }

    if (root === "mc") {
      state.mode = "mc";
      state.mcView = "round";
      const validTopics = MC_TOPIC_DEFS.map((t) => t.code);
      const reqTopic = parts[1] ? parts[1].toUpperCase() : null;
      if (reqTopic && validTopics.includes(reqTopic)) {
        state.mcTopic = reqTopic;
        state.cp = (reqTopic === "ALL" || isRailCode(reqTopic)) ? reqTopic : "ALL";
        renderCpRail();
      }
      syncActiveModeTab();
      if (mcBank.loaded) {
        startMcRound();
      } else if (!mcBank.loading) {
        loadMcBank();
      }
      return;
    }

    if (root === "dbq") {
      state.mode = "dbq";
      const sub = (parts[1] || "").toLowerCase();
      if (["gallery", "stimuli", "handling"].includes(sub)) {
        state.dbqView = sub;
      } else if (parts[1] && isRailCode(parts[1].toUpperCase())) {
        state.cp = parts[1].toUpperCase();
        state.dbqMod = state.cp;
        renderCpRail();
      }
      syncActiveModeTab();
      return;
    }

    if (root === "skills") {
      const sub = (parts[1] || "").toLowerCase();
      if (sub === "dbq") {
        state.mode = "dbq";
        syncActiveModeTab();
        return;
      }
      const target = isSkillsMode(sub) ? sub : (state.lastSkillMode || "matrices");
      state.mode = target;
      state.lastSkillMode = target;
      syncActiveModeTab();
      return;
    }

    if (["maps", "scanner", "flashcards"].includes(root)) {
      state.mode = root;
      syncActiveModeTab();
    }
  }

  function openLightbox(imgEl) {
    const modal = $("#lightboxModal");
    if (!modal || !imgEl) return;
    const kind = (imgEl.dataset.kind || "Figure").toLowerCase();
    const badge = $("#lightboxBadge");
    if (badge) {
      badge.textContent = imgEl.dataset.kind || "Figure";
      badge.className = `fig-badge fig-badge-${kind === "map" || kind === "photo" ? kind : "diagram"}`;
    }
    $("#lightboxTitle").textContent = imgEl.dataset.caption || imgEl.alt || "Figure";
    const lbImg = $("#lightboxImg");
    lbImg.src = imgEl.getAttribute("src");
    lbImg.alt = imgEl.alt || "";
    $("#lightboxCaption").textContent = imgEl.dataset.caption || "";
    $("#lightboxCredit").textContent = imgEl.dataset.credit ? `Source: ${imgEl.dataset.credit}` : "";
    modal.classList.remove("hidden");
  }

  function closeLightbox() {
    $("#lightboxModal")?.classList.add("hidden");
  }

  function renderNotes(stage) {
    if (!notesIndex.loaded) {
      stage.innerHTML = `<div class="empty-state"><h3>Loading illustrated HKDSE Geography study notes...</h3></div>`;
      return;
    }
    if (notesIndex.error || !(notesIndex.modules || []).length) {
      stage.innerHTML = `<div class="empty-state"><h3>Could not load Study Notes</h3><p>Check that <code>notes/index.json</code> is present.</p></div>`;
      return;
    }

    const q = state.search.trim().toLowerCase();
    const mods = notesIndex.modules;

    if (q) {
      const modWithHits = mods.find((m) => getFilteredNoteItems(m.code).length > 0);
      if (modWithHits && getFilteredNoteItems(state.activeNoteMod).length === 0) {
        state.activeNoteMod = modWithHits.code;
      }
    }

    const activeMod = mods.find((m) => m.code === state.activeNoteMod) || mods[0];
    state.activeNoteMod = activeMod.code;

    const visibleNotes = getFilteredNoteItems(activeMod.code);
    if (visibleNotes.length && !visibleNotes.some((n) => n.id === state.activeNoteId)) {
      state.activeNoteId = visibleNotes[0].id;
    }

    const readCountTotal = mods.reduce((acc, m) => acc + m.notes.filter((n) => progress.notesRead?.[n.id]).length, 0);

    const modBarHtml = mods.map((m) => {
      const cnt = q ? getFilteredNoteItems(m.code).length : m.noteCount;
      const isAct = m.code === activeMod.code;
      return `
        <button class="notes-mod-pill ${isAct ? "active" : ""}" data-note-mod="${esc(m.code)}" type="button">
          <span class="notes-mod-dot" style="background:${esc(m.color)}"></span>
          <span>${esc(m.code === "MAPS_GIS" ? "Map & GIS" : m.code === "FIELDWORK" ? "Fieldwork" : m.code)} &middot; ${esc(m.short)} (${cnt})</span>
        </button>
      `;
    }).join("");

    const tocHtml = visibleNotes.length
      ? visibleNotes.map((n) => {
          const isAct = n.id === state.activeNoteId;
          const isRead = Boolean(progress.notesRead?.[n.id]);
          const pills = [];
          if (n.counts?.diagram) pills.push(`${n.counts.diagram} diag`);
          if (n.counts?.map) pills.push(`${n.counts.map} map`);
          if (n.counts?.photo) pills.push(`${n.counts.photo} photo`);
          return `
            <button class="notes-toc-item ${isAct ? "active" : ""}" data-note-id="${esc(n.id)}" type="button">
              <div class="notes-toc-title">
                <span>${esc(n.title)}</span>
                ${isRead ? `<span class="notes-toc-read" title="Marked as read">&#10003;</span>` : ""}
              </div>
              ${pills.length ? `<div class="notes-toc-meta">${pills.map((p) => `<span class="notes-mini-pill">${esc(p)}</span>`).join("")}</div>` : ""}
            </button>
          `;
        }).join("")
      : `<div style="padding:14px;font-size:13px;color:var(--ink-muted)">No notes in ${esc(activeMod.code)} match &ldquo;${esc(state.search)}&rdquo;.</div>`;

    const cp7DbqCallout = activeMod.code === "CP7"
      ? `
        <div class="notes-dbq-callout">
          <div class="notes-dbq-callout-title">CP7 DBQ Data Lab (2012PP&ndash;2026)</div>
          <p class="notes-dbq-callout-sub">9 official DBQs &middot; 25 cropped figures &middot; 44 sub-parts (162m)</p>
          <div class="notes-dbq-callout-actions">
            <a class="btn btn-sm btn-primary" style="text-decoration:none" href="dbq/CP7_DBQ_Data_Lab_Guide.pdf" download="F6-Geography-CP7-DBQ-Data-Lab-Guide-2012PP-2026.pdf" target="_blank" rel="noopener">PDF Guide</a>
            <button id="notesJumpDbqBtn" class="btn btn-sm" type="button">Open Lab &rarr;</button>
          </div>
        </div>
      `
      : "";

    stage.innerHTML = `
      <div class="section-bar">
        <div>
          <h2>Illustrated HKDSE Study Notes (${readCountTotal}/${notesIndex.totalNotes} read)</h2>
          <p class="section-desc">${esc(activeMod.desc)} Click any diagram, map, or photograph to zoom in.</p>
        </div>
      </div>
      <div class="notes-mod-bar" role="tablist" aria-label="Study note modules">${modBarHtml}</div>
      <div class="notes-shell">
        <aside class="notes-sidebar" aria-label="Module table of contents">
          <div class="notes-sidebar-head">
            <h3>${esc(activeMod.code)} &mdash; ${esc(activeMod.name)}</h3>
            <p>${visibleNotes.length} note${visibleNotes.length === 1 ? "" : "s"} &middot; ${activeMod.figureCount} visuals</p>
          </div>
          ${cp7DbqCallout}
          <div class="notes-toc-list">${tocHtml}</div>
        </aside>
        <article class="notes-reader" id="notesReaderPane">
          <div class="empty-state"><h3>Loading note content...</h3></div>
        </article>
      </div>
    `;

    $$(".notes-mod-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextMod = btn.dataset.noteMod;
        state.activeNoteMod = nextMod;
        if (isRailCode(nextMod)) {
          state.cp = nextMod;
          renderCpRail();
        }
        const modObj = mods.find((m) => m.code === nextMod);
        const list = getFilteredNoteItems(nextMod);
        state.activeNoteId = (list[0] || modObj?.notes?.[0])?.id || null;
        renderNotes(stage);
      });
    });

    $$(".notes-toc-item").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.activeNoteId = btn.dataset.noteId;
        window.history.replaceState(null, "", `#notes/${state.activeNoteId}`);
        renderNotes(stage);
        $("#notesReaderPane")?.scrollIntoView({ behavior: "smooth", block: "start" });
      });
    });

    $("#notesJumpDbqBtn")?.addEventListener("click", () => {
      state.mode = "dbq";
      state.cp = "CP7";
      state.dbqMod = "CP7";
      syncActiveModeTab();
      renderCpRail();
      render();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });

    const reader = $("#notesReaderPane");
    if (!visibleNotes.length || !state.activeNoteId) {
      reader.innerHTML = `<div class="empty-state"><h3>Select a module or clear your search</h3><p>Try picking another module pill above or clearing the search bar.</p></div>`;
      return;
    }

    const reqId = state.activeNoteId;
    const reqMod = activeMod.code;
    loadNotesModule(reqMod)
      .then((modData) => {
        if (state.mode !== "notes" || state.activeNoteId !== reqId) return;
        const note = (modData.notes || []).find((n) => n.id === reqId);
        if (!note) {
          reader.innerHTML = `<div class="empty-state"><h3>Note not found</h3></div>`;
          return;
        }
        const isRead = Boolean(progress.notesRead?.[note.id]);
        const idx = visibleNotes.findIndex((x) => x.id === note.id);
        const prevNote = idx > 0 ? visibleNotes[idx - 1] : null;
        const nextNote = idx >= 0 && idx < visibleNotes.length - 1 ? visibleNotes[idx + 1] : null;

        const gisHtml = note.gisMap
          ? `
            <div class="notes-gis-banner">
              <div>
                <strong>Interactive GIS Map Available</strong>
                <p>${esc(note.gisMap.desc)}</p>
              </div>
              <button class="btn btn-primary" data-open-map="${esc(note.gisMap.id)}" type="button">${esc(note.gisMap.label)} &rarr;</button>
            </div>
          `
          : "";

        const galleryHtml = (note.gallery || []).length
          ? `
            <section class="notes-gallery-section">
              <h3>Diagrams, Maps &amp; Field Photographs</h3>
              <div class="notes-gallery-grid">
                ${note.gallery.map((g) => {
                  const kLabel = g.kind === "map" ? "Map" : g.kind === "photo" ? "Photo" : "Diagram";
                  const creditHtml = g.sourceUrl
                    ? `<a href="${esc(g.sourceUrl)}" target="_blank" rel="noopener">${esc(g.credit)}</a>`
                    : esc(g.credit || "");
                  return `
                    <figure class="note-figure" data-fig-kind="${esc(g.kind)}">
                      <img src="${esc(g.src)}" alt="${esc(g.caption)}" loading="lazy" class="note-zoom-img" data-caption="${esc(g.caption)}" data-credit="${esc(g.credit || "")}" data-kind="${esc(kLabel)}" />
                      <figcaption>
                        <span class="fig-badge fig-badge-${esc(g.kind)}">${esc(kLabel)}</span>
                        ${esc(g.caption)}
                        ${creditHtml ? `<span class="fig-credit">(${creditHtml})</span>` : ""}
                      </figcaption>
                    </figure>
                  `;
                }).join("")}
              </div>
            </section>
          `
          : "";

        reader.innerHTML = `
          <div class="notes-article-head">
            <div>
              <span class="badge" style="background:${esc(activeMod.color)}18;color:${esc(activeMod.color)}">${esc(activeMod.code)} &middot; ${esc(activeMod.name)}</span>
              <h2>${esc(note.title)}</h2>
            </div>
            <div class="notes-article-actions">
              <button id="toggleNoteReadBtn" class="btn ${isRead ? "btn-emerald" : ""}" type="button">${isRead ? "Read ✓" : "Mark as Read"}</button>
              <button id="printNoteBtn" class="btn" type="button">Print</button>
            </div>
          </div>
          ${gisHtml}
          <div class="notes-body">${note.html}</div>
          ${galleryHtml}
          <div class="notes-footer-nav">
            <div>${prevNote ? `<button class="btn note-jump-btn" data-jump-id="${esc(prevNote.id)}" type="button">&larr; ${esc(prevNote.title)}</button>` : ""}</div>
            <div>${nextNote ? `<button class="btn btn-primary note-jump-btn" data-jump-id="${esc(nextNote.id)}" type="button">${esc(nextNote.title)} &rarr;</button>` : ""}</div>
          </div>
        `;

        $("#toggleNoteReadBtn")?.addEventListener("click", () => {
          progress.notesRead = progress.notesRead || {};
          progress.notesRead[note.id] = !progress.notesRead[note.id];
          saveProgress();
          renderNotes(stage);
        });
        $("#printNoteBtn")?.addEventListener("click", () => window.print());

        reader.querySelectorAll(".note-zoom-img").forEach((img) => {
          img.addEventListener("click", () => openLightbox(img));
        });

        reader.querySelectorAll(".note-xref, .note-jump-btn").forEach((el) => {
          el.addEventListener("click", (e) => {
            e.preventDefault();
            const tid = el.dataset.noteId || el.dataset.jumpId;
            if (!tid) return;
            const targetMod = findNoteModuleById(tid);
            if (targetMod) state.activeNoteMod = targetMod;
            state.activeNoteId = tid;
            window.history.replaceState(null, "", `#notes/${tid}`);
            renderNotes(stage);
            window.scrollTo({ top: 0, behavior: "smooth" });
          });
        });

        reader.querySelectorAll("[data-open-map]").forEach((btn) => {
          btn.addEventListener("click", () => {
            const targetMap = GIS_MAPS.find((m) => m.id === btn.dataset.openMap);
            state.activeMapId = btn.dataset.openMap;
            state.cp = targetMap ? targetMap.cp : "ALL";
            state.mode = "maps";
            syncActiveModeTab();
            renderCpRail();
            render();
            window.scrollTo({ top: 0, behavior: "smooth" });
          });
        });
      })
      .catch(() => {
        if (state.mode === "notes" && state.activeNoteId === reqId) {
          reader.innerHTML = `<div class="empty-state"><h3>Failed to load note module</h3><p>Please refresh and try again.</p></div>`;
        }
      });
  }

  // ==================== VIEW: MC DRILLING QUESTION BANK ====================
  const MC_TOPIC_DEFS = [
    { code: "ALL", label: "All Topics", color: "#0369a1" },
    { code: "CP1", label: "CP1 · Opportunities & Risks", color: "#0B5394" },
    { code: "CP2", label: "CP2 · River & Coast", color: "#0284C7" },
    { code: "CP3", label: "CP3 · Industry", color: "#7C3AED" },
    { code: "CP4", label: "CP4 · Urban", color: "#D97706" },
    { code: "CP5", label: "CP5 · Famine", color: "#15803D" },
    { code: "CP6", label: "CP6 · Tropical Rainforest", color: "#0F766E" },
    { code: "CP7", label: "CP7 · Climate Change", color: "#DC2626" },
    { code: "EP1", label: "EP1 · Dynamic Earth", color: "#6D28D9" },
    { code: "MAP", label: "MAP · Map Reading", color: "#059669" },
  ];

  function mcTopicMeta(code) {
    return MC_TOPIC_DEFS.find((t) => t.code === code) || { code, label: code, color: "#1B365D" };
  }

  function mcMediaSrc(rel) {
    if (!rel) return "";
    if (rel.startsWith("mc/")) return rel;
    if (rel.startsWith("question_images/")) return `mc/${rel}`;
    return `mc/oqb-media/${rel}`;
  }

  function shuffleArr(arr) {
    const out = arr.slice();
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  }

  async function loadMcBank() {
    if (mcBank.loaded || mcBank.loading) return;
    if (typeof window.decryptGeoAsset !== "function") {
      mcBank.error = true;
      if (state.mode === "mc") render();
      return;
    }
    mcBank.loading = true;
    mcBank.error = false;
    if (state.mode === "mc") render();
    try {
      const payload = await window.decryptGeoAsset("mc/mc.enc.json");
      const qs = Array.isArray(payload.questions) ? payload.questions : [];
      mcBank = {
        loaded: true,
        loading: false,
        error: false,
        total: payload.total || qs.length,
        officialCount: payload.officialCount || qs.filter((q) => q.official).length,
        practiceCount: payload.practiceCount || qs.filter((q) => !q.official).length,
        questions: qs,
      };
      if (state.mode === "mc" && !state.mcRound) {
        startMcRound();
      }
    } catch {
      mcBank.loading = false;
      mcBank.error = true;
    }
    updateTabCounts();
    if (state.mode === "mc") render();
  }

  function startMcRound(topicOverride = null, subtopicFilter = null) {
    if (topicOverride !== null) state.mcTopic = topicOverride;
    state.mcView = "round";
    if (!mcBank.loaded) return;

    let pool = getFilteredMcPool(state.mcTopic);
    if (subtopicFilter) {
      pool = pool.filter((q) => q.subtopic === subtopicFilter);
    }

    if (!pool.length) {
      state.mcRound = {
        questions: [],
        answers: {},
        idx: 0,
        title: subtopicFilter
          ? `${state.mcTopic} · ${subtopicFilter}`
          : mcTopicMeta(state.mcTopic).label,
        poolSize: 0,
        emptyReason: subtopicFilter
          ? `No MC questions match sub-topic "${subtopicFilter}" with your current source/search filters.`
          : "No MC questions match this topic, source filter, and search query.",
      };
      return;
    }

    const seenSet = new Set(progress.mc?.seenIds || []);
    const unseen = shuffleArr(pool.filter((q) => !seenSet.has(q.id)));
    const seen = shuffleArr(pool.filter((q) => seenSet.has(q.id)));
    const picked = [...unseen, ...seen].slice(0, state.mcCount || 10);

    state.mcRound = {
      questions: picked,
      answers: {},
      idx: 0,
      title: subtopicFilter
        ? `${state.mcTopic === "ALL" ? "All Topics" : state.mcTopic} · ${subtopicFilter}`
        : mcTopicMeta(state.mcTopic).label,
      poolSize: pool.length,
      emptyReason: "",
    };
  }

  function startMcWeakRound() {
    state.mcView = "round";
    if (!mcBank.loaded) return;

    const mcProg = progress.mc || {};
    const wrongSet = new Set(mcProg.wrongIds || []);
    const weakTopics = Object.entries(mcProg.byTopic || {})
      .filter(([, st]) => (st.attempted || 0) > 0 && (st.correct || 0) < st.attempted)
      .sort((a, b) => (a[1].correct / a[1].attempted) - (b[1].correct / b[1].attempted))
      .slice(0, 3)
      .map(([code]) => code);

    const pool = getFilteredMcPool("ALL");
    const wrongQs = shuffleArr(pool.filter((q) => wrongSet.has(q.id)));
    const weakTopicQs = shuffleArr(
      pool.filter((q) => !wrongSet.has(q.id) && Array.isArray(q.topics) && q.topics.some((t) => weakTopics.includes(t)))
    );
    const picked = [...wrongQs, ...weakTopicQs].slice(0, state.mcCount || 10);

    if (!picked.length) {
      state.mcRound = {
        questions: [],
        answers: {},
        idx: 0,
        title: "Weak Topics Drill",
        poolSize: 0,
        emptyReason: "No mistakes or weak topics recorded yet. Answer a round first to unlock targeted weak-topic drilling.",
      };
      return;
    }

    state.mcRound = {
      questions: picked,
      answers: {},
      idx: 0,
      title: "Weak Topics & Past Mistakes Drill",
      poolSize: wrongQs.length + weakTopicQs.length,
      emptyReason: "",
    };
  }

  function answerMcQuestion(qIdx, pickedKey) {
    const round = state.mcRound;
    if (!round || !round.questions[qIdx] || round.answers[qIdx]) return;
    const q = round.questions[qIdx];
    const correct = pickedKey === q.answer;
    round.answers[qIdx] = { picked: pickedKey, correct };

    progress.mc = Object.assign(structuredClone(defaultMcProgress), progress.mc || {});
    progress.mc.byTopic = progress.mc.byTopic || {};
    progress.mc.bySub = progress.mc.bySub || {};
    progress.mc.wrongIds = Array.isArray(progress.mc.wrongIds) ? progress.mc.wrongIds.slice() : [];
    progress.mc.seenIds = Array.isArray(progress.mc.seenIds) ? progress.mc.seenIds.slice() : [];

    progress.mc.asked = (progress.mc.asked || 0) + 1;
    if (correct) progress.mc.correct = (progress.mc.correct || 0) + 1;
    if (!progress.mc.seenIds.includes(q.id)) progress.mc.seenIds.push(q.id);

    if (correct) {
      progress.mc.wrongIds = progress.mc.wrongIds.filter((id) => id !== q.id);
    } else if (!progress.mc.wrongIds.includes(q.id)) {
      progress.mc.wrongIds.push(q.id);
    }

    const qTopics = Array.isArray(q.topics) && q.topics.length ? q.topics : ["ALL"];
    qTopics.forEach((t) => {
      const cur = progress.mc.byTopic[t] || { attempted: 0, correct: 0 };
      cur.attempted += 1;
      if (correct) cur.correct += 1;
      progress.mc.byTopic[t] = cur;
    });

    if (q.subtopic) {
      const curSub = progress.mc.bySub[q.subtopic] || { attempted: 0, correct: 0, topic: qTopics[0] };
      curSub.attempted += 1;
      if (correct) curSub.correct += 1;
      curSub.topic = curSub.topic || qTopics[0];
      progress.mc.bySub[q.subtopic] = curSub;
    }

    saveProgress();
  }

  function renderMcQuestionCard(q, qIdx, totalInRound) {
    const round = state.mcRound;
    const ans = round.answers[qIdx];
    const answered = Boolean(ans);
    const letters = ["A", "B", "C", "D"];
    const topicBadges = (q.topics || [])
      .map((t) => {
        const tm = mcTopicMeta(t);
        return `<span class="badge" style="background:${tm.color}18;color:${tm.color}">${esc(t)}</span>`;
      })
      .join("");
    const sourceBadge = q.official
      ? `<span class="badge mc-badge-official">HKEAA ${esc(q.year || "")}</span>`
      : `<span class="badge mc-badge-practice">Practice MC</span>`;

    const subParts = [q.subtopic];
    if (!q.official && q.subtopic_title && q.subtopic_title !== q.subtopic) {
      subParts.push(q.subtopic_title);
    }
    subParts.push(q.source);
    const subLine = subParts.filter(Boolean).map(esc).join(" &middot; ");
    const mapLinkHtml = q.map_extract
      ? `<a class="btn mc-map-link" href="${esc(mcMediaSrc(q.map_extract))}" target="_blank" rel="noopener">Open Map Extract PDF &nearr;</a>`
      : "";

    const visualRel = q.stem_image || q.question_image;
    const stemText = (q.stem || q.question || "").trim();
    const stemHtml = stemText
      ? visualRel
        ? `<div class="mc-stem-text mc-stem-fallback hidden">${esc(stemText)}</div>`
        : `<div class="mc-stem-text">${esc(stemText)}</div>`
      : "";

    const visualKind = Array.isArray(q.topics) && q.topics.includes("MAP") ? "Map" : "Diagram";
    const visualHtml = visualRel
      ? `
        <figure class="mc-figure">
          <img
            src="${esc(mcMediaSrc(visualRel))}"
            alt="Question ${esc(q.id)} visual stimulus"
            loading="lazy"
            class="mc-zoomable"
            data-kind="${visualKind}"
            data-caption="${esc(q.source || q.subtopic || q.id)}"
            data-credit="${q.official ? "HKEAA Examination Archive" : "Practice Question Bank"}"
          />
          <figcaption>Click figure to zoom &middot; ${esc(q.source || q.id)}</figcaption>
        </figure>
      `
      : "";

    const optsHtml = letters
      .map((key, i) => {
        const optText = (Array.isArray(q.options) && q.options[i]) || key;
        const optImgRel = Array.isArray(q.option_images) ? q.option_images[i] : null;
        let stateClass = "";
        if (answered) {
          if (key === q.answer) stateClass = "correct";
          else if (ans.picked === key) stateClass = "wrong";
        }
        const bodyHtml = optImgRel
          ? `<span class="mc-opt-img-wrap">
               <img class="mc-opt-img" src="${esc(mcMediaSrc(optImgRel))}" alt="Option ${key}" loading="lazy" />
               <span class="mc-opt-fallback hidden">${esc(optText)}</span>
             </span>`
          : `<span class="mc-opt-text">${esc(optText)}</span>`;

        return `
          <button
            class="mc-opt-btn ${stateClass}"
            data-mc-qidx="${qIdx}"
            data-mc-opt="${key}"
            type="button"
            ${answered ? "disabled" : ""}
          >
            <span class="mc-opt-key">${key}</span>
            ${bodyHtml}
          </button>
        `;
      })
      .join("");

    let feedbackHtml = "";
    if (answered) {
      let distHtml = "";
      if (Array.isArray(q.option_percent) && q.option_percent.length === 4) {
        distHtml = `
          <div class="mc-dist-box">
            <div class="mc-dist-title">HKEAA Candidate Option Distribution</div>
            <div class="mc-dist-grid">
              ${letters
                .map((k, idx) => {
                  const pctLabel = String(q.option_percent[idx] || "0%");
                  const pctNum = Math.max(0, Math.min(100, parseFloat(pctLabel) || 0));
                  const isAns = k === q.answer;
                  return `
                    <div class="mc-dist-item">
                      <div><strong>${k}</strong>${isAns ? " ✓" : ""}: ${esc(pctLabel)}</div>
                      <div class="mc-dist-bar"><div class="mc-dist-fill ${isAns ? "is-ans" : ""}" style="width:${pctNum}%"></div></div>
                    </div>
                  `;
                })
                .join("")}
            </div>
          </div>
        `;
      }
      feedbackHtml = `
        <div class="mc-feedback ${ans.correct ? "is-correct" : "is-wrong"}">
          <div class="mc-feedback-head">
            ${ans.correct ? `✓ Correct! Answer is ${esc(q.answer)}` : `✕ Incorrect — You picked ${esc(ans.picked)}; correct answer is ${esc(q.answer)}`}
          </div>
          ${q.caveat ? `<div class="mc-caveat">${esc(q.caveat)}</div>` : ""}
          ${q.explanation ? `<div class="mc-explanation"><strong>Explanation:</strong> ${esc(q.explanation)}</div>` : ""}
          ${distHtml}
        </div>
      `;
    }

    return `
      <article class="mc-q-card">
        <div class="mc-q-head">
          <div class="mc-q-badges">${topicBadges}${sourceBadge}</div>
          <span class="mc-q-num">Q${qIdx + 1} / ${totalInRound} &middot; ${esc(q.id)}</span>
        </div>
        ${subLine ? `<div class="mc-subtopic-tag">${subLine}</div>` : ""}
        ${mapLinkHtml}
        ${stemHtml}
        ${visualHtml}
        <div class="mc-opts">${optsHtml}</div>
        ${feedbackHtml}
      </article>
    `;
  }

  function renderMcReportBody() {
    const mcProg = progress.mc || {};
    const byTopic = mcProg.byTopic || {};
    const bySub = mcProg.bySub || {};

    const topicRows = MC_TOPIC_DEFS.filter((t) => t.code !== "ALL")
      .map((t) => {
        const st = byTopic[t.code] || { attempted: 0, correct: 0 };
        const att = st.attempted || 0;
        const cor = st.correct || 0;
        const acc = att ? Math.round((cor / att) * 100) : null;
        const barCls = acc === null ? "bar-low" : acc < 60 ? "bar-high" : acc < 80 ? "bar-mid" : "bar-low";
        const widthPct = acc === null ? 0 : acc;
        return `
          <div class="mc-report-row">
            <div class="mc-report-head">
              <div><strong>${esc(t.label)}</strong> &middot; ${att ? `${cor}/${att} correct (${acc}%)` : "Not attempted yet"}</div>
              <button class="btn mc-drill-topic-btn" data-drill-topic="${esc(t.code)}" type="button">Drill ${esc(t.code)}</button>
            </div>
            <div class="mc-report-bar"><div class="mc-report-fill ${barCls}" style="width:${widthPct}%"></div></div>
          </div>
        `;
      })
      .join("");

    const subEntries = Object.entries(bySub)
      .filter(([, st]) => (st.attempted || 0) > 0)
      .map(([sub, st]) => ({
        sub,
        topic: st.topic || "ALL",
        attempted: st.attempted || 0,
        correct: st.correct || 0,
        acc: Math.round(((st.correct || 0) / st.attempted) * 100),
      }))
      .sort((a, b) => a.acc - b.acc || (b.attempted - b.correct) - (a.attempted - a.correct))
      .slice(0, 15);

    const subHtml = subEntries.length
      ? subEntries
          .map((s) => {
            const barCls = s.acc < 60 ? "bar-high" : s.acc < 80 ? "bar-mid" : "bar-low";
            return `
              <div class="mc-report-row">
                <div class="mc-report-head">
                  <div><strong>${esc(s.sub)}</strong> <span class="badge">${esc(s.topic)}</span> &middot; ${s.correct}/${s.attempted} (${s.acc}%)</div>
                  <button class="btn mc-drill-sub-btn" data-drill-topic="${esc(s.topic)}" data-drill-sub="${esc(s.sub)}" type="button">Drill</button>
                </div>
                <div class="mc-report-bar"><div class="mc-report-fill ${barCls}" style="width:${s.acc}%"></div></div>
              </div>
            `;
          })
          .join("")
      : `<p style="color:var(--ink-muted);margin:0">Answer questions in MC rounds to see sub-topic strengths and weak spots here.</p>`;

    return `
      <div class="mc-report-card">
        <h3>Topic Mastery Breakdown</h3>
        ${topicRows}
      </div>
      <div class="mc-report-card">
        <h3>Sub-Topic Diagnostic (Weakest First)</h3>
        ${subHtml}
      </div>
      <div class="controls-inline" style="justify-content:space-between">
        <button id="mcResetStatsBtn" class="btn" type="button">Reset MC Stats</button>
        <button id="mcBackFromReportBtn" class="btn btn-primary" type="button">Back to Round</button>
      </div>
    `;
  }

  function renderMc(stage) {
    if (!mcBank.loaded) {
      if (mcBank.error) {
        stage.innerHTML = `
          <div class="empty-state">
            <h3>Could not decrypt MC Question Bank</h3>
            <p>Check your connection and that <code>mc/mc.enc.json</code> is present, then retry.</p>
            <button id="mcRetryLoadBtn" class="btn btn-primary" type="button" style="margin-top:10px">Retry Decrypt</button>
          </div>
        `;
        $("#mcRetryLoadBtn")?.addEventListener("click", () => {
          mcBank.error = false;
          loadMcBank();
        });
        return;
      }
      stage.innerHTML = `<div class="empty-state"><h3>Decrypting 1,018-question MC Bank...</h3><p>Loading official HKEAA exam figures and topical practice questions.</p></div>`;
      if (!mcBank.loading) loadMcBank();
      return;
    }

    if (!state.mcRound) startMcRound();

    const mcProg = progress.mc || {};
    const asked = mcProg.asked || 0;
    const correct = mcProg.correct || 0;
    const accText = asked ? `${Math.round((correct / asked) * 100)}%` : "—";
    const seenCount = (mcProg.seenIds || []).length;
    const wrongCount = (mcProg.wrongIds || []).length;

    const topicPillsHtml = MC_TOPIC_DEFS.map((t) => {
      const cnt = getFilteredMcPool(t.code).length;
      const isAct = state.mcView === "round" && state.mcTopic === t.code;
      return `
        <button class="mc-topic-pill ${isAct ? "active" : ""}" data-mc-topic="${esc(t.code)}" type="button">
          <span>${esc(t.code === "ALL" ? "All Topics" : t.label)}</span>
          <span class="mc-pill-count">${cnt}</span>
        </button>
      `;
    }).join("");

    let bodyHtml = "";
    if (state.mcView === "report") {
      bodyHtml = renderMcReportBody();
    } else {
      const round = state.mcRound;
      if (!round || !round.questions.length) {
        bodyHtml = `
          <div class="empty-state">
            <h3>No MC questions in this round</h3>
            <p>${esc((round && round.emptyReason) || "Try another topic, source filter, or clear your search.")}</p>
            <button id="mcClearFilterBtn" class="btn btn-primary" type="button" style="margin-top:10px">Show All Topics</button>
          </div>
        `;
      } else {
        const qs = round.questions;
        const answeredCount = Object.keys(round.answers).length;
        const roundCorrect = Object.values(round.answers).filter((a) => a.correct).length;
        if (round.idx >= qs.length) round.idx = qs.length - 1;
        if (round.idx < 0) round.idx = 0;

        const bannerHtml = `
          <div class="mc-round-banner">
            <div><strong>${esc(round.title)}</strong> &middot; ${round.poolSize} matching in bank</div>
            <div>Answered <strong>${answeredCount}/${qs.length}</strong> &middot; Round Score <strong>${roundCorrect}/${answeredCount || 0}</strong></div>
          </div>
        `;

        let questionsHtml = "";
        if (state.mcLayout === "single") {
          const dotsHtml = qs
            .map((_, i) => {
              const a = round.answers[i];
              const cls = [
                "mc-q-dot",
                i === round.idx ? "current" : "",
                a ? (a.correct ? "dot-correct" : "dot-wrong") : "",
              ]
                .filter(Boolean)
                .join(" ");
              return `<button class="${cls}" data-mc-jump="${i}" type="button" aria-label="Question ${i + 1}">${i + 1}</button>`;
            })
            .join("");
          questionsHtml = `
            <div class="mc-pager">
              <button id="mcPrevBtn" class="btn" type="button" ${round.idx === 0 ? "disabled" : ""}>&larr; Prev</button>
              <div class="mc-q-dots">${dotsHtml}</div>
              <button id="mcNextBtn" class="btn btn-primary" type="button" ${round.idx >= qs.length - 1 ? "disabled" : ""}>Next &rarr;</button>
            </div>
            ${renderMcQuestionCard(qs[round.idx], round.idx, qs.length)}
          `;
        } else {
          questionsHtml = qs.map((q, i) => renderMcQuestionCard(q, i, qs.length)).join("");
        }

        const summaryHtml =
          answeredCount === qs.length
            ? `
              <div class="mc-round-summary">
                <div>
                  <strong>Round Complete!</strong> You scored <strong>${roundCorrect} / ${qs.length}</strong> (${Math.round((roundCorrect / qs.length) * 100)}%).
                </div>
                <div class="controls-inline">
                  <button id="mcSummaryNextBtn" class="btn btn-primary" type="button">Start Next Round</button>
                  <button id="mcSummaryReportBtn" class="btn" type="button">View Mistake Report</button>
                </div>
              </div>
            `
            : "";

        bodyHtml = bannerHtml + questionsHtml + summaryHtml;
      }
    }

    stage.innerHTML = `
      <div class="section-bar">
        <div>
          <h2>HKDSE MC Drilling Question Bank (${mcBank.total} Questions)</h2>
          <p class="section-desc">${mcBank.officialCount} official HKEAA past-paper items (2005–2026) + ${mcBank.practiceCount} topical practice questions with zoomable figures &amp; map extract PDFs.</p>
        </div>
        <div class="controls-inline">
          <select id="mcSourceSelect" class="select-pill" aria-label="Filter MC question source">
            <option value="all" ${state.mcSource === "all" ? "selected" : ""}>All Sources (${mcBank.total})</option>
            <option value="official" ${state.mcSource === "official" ? "selected" : ""}>HKEAA Official (${mcBank.officialCount})</option>
            <option value="practice" ${state.mcSource === "practice" ? "selected" : ""}>Practice Bank (${mcBank.practiceCount})</option>
          </select>
          <select id="mcCountSelect" class="select-pill" aria-label="Questions per MC round">
            <option value="10" ${Number(state.mcCount) === 10 ? "selected" : ""}>10 Qs / Round</option>
            <option value="20" ${Number(state.mcCount) === 20 ? "selected" : ""}>20 Qs / Round</option>
            <option value="30" ${Number(state.mcCount) === 30 ? "selected" : ""}>30 Qs / Round</option>
          </select>
          <button id="mcLayoutToggleBtn" class="btn" type="button">${state.mcLayout === "single" ? "Show All" : "1-by-1 Focus"}</button>
          <button id="mcNewRoundBtn" class="btn btn-primary" type="button">New Round</button>
          <button id="mcWeakDrillBtn" class="btn" type="button">Drill Weak Topics</button>
          <button id="mcReportToggleBtn" class="btn ${state.mcView === "report" ? "btn-emerald" : ""}" type="button">${state.mcView === "report" ? "Back to Round" : "Mistake Report"}</button>
        </div>
      </div>
      <div class="mc-topic-rail" role="tablist" aria-label="MC topics">${topicPillsHtml}</div>
      <div class="mc-stats-row">
        <div class="mc-stat-tile"><strong>${asked}</strong><span>Total Attempted</span></div>
        <div class="mc-stat-tile"><strong>${accText}</strong><span>Overall Accuracy</span></div>
        <div class="mc-stat-tile"><strong>${seenCount} / ${mcBank.total}</strong><span>Bank Coverage</span></div>
        <div class="mc-stat-tile"><strong>${wrongCount}</strong><span>Active Mistakes</span></div>
      </div>
      ${bodyHtml}
    `;

    bindMcEvents(stage);
  }

  function bindMcEvents(stage) {
    $("#mcSourceSelect")?.addEventListener("change", (e) => {
      state.mcSource = e.target.value;
      startMcRound();
      updateTabCounts();
      renderMc(stage);
    });
    $("#mcCountSelect")?.addEventListener("change", (e) => {
      state.mcCount = parseInt(e.target.value, 10) || 10;
      startMcRound();
      renderMc(stage);
    });
    $("#mcLayoutToggleBtn")?.addEventListener("click", () => {
      state.mcLayout = state.mcLayout === "single" ? "list" : "single";
      renderMc(stage);
    });
    $("#mcNewRoundBtn")?.addEventListener("click", () => {
      startMcRound();
      renderMc(stage);
    });
    $("#mcWeakDrillBtn")?.addEventListener("click", () => {
      startMcWeakRound();
      renderMc(stage);
    });
    $("#mcReportToggleBtn")?.addEventListener("click", () => {
      state.mcView = state.mcView === "report" ? "round" : "report";
      if (state.mcView === "round" && !state.mcRound) startMcRound();
      renderMc(stage);
    });
    $("#mcBackFromReportBtn")?.addEventListener("click", () => {
      state.mcView = "round";
      if (!state.mcRound) startMcRound();
      renderMc(stage);
    });
    $("#mcSummaryNextBtn")?.addEventListener("click", () => {
      startMcRound();
      renderMc(stage);
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
    $("#mcSummaryReportBtn")?.addEventListener("click", () => {
      state.mcView = "report";
      renderMc(stage);
      window.scrollTo({ top: 0, behavior: "smooth" });
    });
    $("#mcClearFilterBtn")?.addEventListener("click", () => {
      state.mcTopic = "ALL";
      state.mcSource = "all";
      state.cp = "ALL";
      renderCpRail();
      startMcRound("ALL");
      updateTabCounts();
      renderMc(stage);
    });
    $("#mcResetStatsBtn")?.addEventListener("click", () => {
      progress.mc = structuredClone(defaultMcProgress);
      saveProgress();
      renderMc(stage);
    });

    stage.querySelectorAll(".mc-topic-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextTopic = btn.dataset.mcTopic || "ALL";
        state.mcTopic = nextTopic;
        state.cp = (nextTopic === "ALL" || isRailCode(nextTopic)) ? nextTopic : "ALL";
        renderCpRail();
        startMcRound(nextTopic);
        updateTabCounts();
        renderMc(stage);
      });
    });

    stage.querySelectorAll(".mc-q-dot").forEach((btn) => {
      btn.addEventListener("click", () => {
        if (!state.mcRound) return;
        state.mcRound.idx = parseInt(btn.dataset.mcJump, 10) || 0;
        renderMc(stage);
      });
    });
    $("#mcPrevBtn")?.addEventListener("click", () => {
      if (!state.mcRound || state.mcRound.idx <= 0) return;
      state.mcRound.idx -= 1;
      renderMc(stage);
    });
    $("#mcNextBtn")?.addEventListener("click", () => {
      if (!state.mcRound || state.mcRound.idx >= state.mcRound.questions.length - 1) return;
      state.mcRound.idx += 1;
      renderMc(stage);
    });

    stage.querySelectorAll(".mc-opt-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const qIdx = parseInt(btn.dataset.mcQidx, 10);
        const pickedKey = btn.dataset.mcOpt;
        const prevY = window.scrollY;
        answerMcQuestion(qIdx, pickedKey);
        renderMc(stage);
        if (state.mcLayout === "list") window.scrollTo(0, prevY);
      });
    });

    stage.querySelectorAll(".mc-zoomable").forEach((img) => {
      img.addEventListener("click", () => openLightbox(img));
      img.addEventListener("error", () => {
        img.closest(".mc-figure")?.classList.add("hidden");
        const fb = img.closest(".mc-q-card")?.querySelector(".mc-stem-fallback");
        if (fb) fb.classList.remove("hidden");
      });
    });
    stage.querySelectorAll(".mc-opt-img").forEach((img) => {
      img.addEventListener("error", () => {
        img.style.display = "none";
        const fb = img.parentElement?.querySelector(".mc-opt-fallback");
        if (fb) fb.classList.remove("hidden");
      });
    });

    stage.querySelectorAll(".mc-drill-topic-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const t = btn.dataset.drillTopic || "ALL";
        state.mcTopic = t;
        state.cp = (t === "ALL" || isRailCode(t)) ? t : "ALL";
        renderCpRail();
        startMcRound(t);
        updateTabCounts();
        renderMc(stage);
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });
    stage.querySelectorAll(".mc-drill-sub-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const t = btn.dataset.drillTopic || "ALL";
        const sub = btn.dataset.drillSub || null;
        state.mcTopic = t;
        state.cp = (t === "ALL" || isRailCode(t)) ? t : "ALL";
        renderCpRail();
        startMcRound(t, sub);
        updateTabCounts();
        renderMc(stage);
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });
  }

  // ==================== VIEW: PHOTO IDENTIFICATION ====================
  function photoModColor(mod) {
    if (mod === "EP1") return "#9A3412";
    if (mod === "EP2") return "#0284C7";
    return cpMeta(mod).color;
  }

  function shuffleCopy(arr) {
    const out = [...arr];
    for (let i = out.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      [out[i], out[j]] = [out[j], out[i]];
    }
    return out;
  }

  function buildPhotoQuizSession(items) {
    const shuffled = shuffleCopy(items);
    const choicesMap = {};
    for (const c of shuffled) {
      const seenOpts = new Set([c.identify]);
      const distractors = [];
      const addFromPool = (pool) => {
        for (const cand of shuffleCopy(pool)) {
          if (distractors.length >= 3) break;
          if (!cand || !cand.identify || seenOpts.has(cand.identify)) continue;
          seenOpts.add(cand.identify);
          distractors.push(cand.identify);
        }
      };
      addFromPool(photoIdBank.items.filter((x) => x.module === c.module && x.id !== c.id));
      addFromPool(photoIdBank.items.filter((x) => x.paper === c.paper && x.module !== c.module));
      addFromPool(photoIdBank.items);
      choicesMap[c.id] = shuffleCopy([c.identify, ...distractors]);
    }
    return {
      items: shuffled,
      idx: 0,
      selected: null,
      revealed: false,
      score: 0,
      totalAnswered: 0,
      choicesMap,
      filterKey: `${state.photoIdMod}|${state.cp}|${state.photoIdStatus}|${state.search}|${items.length}`,
    };
  }

  function openNoteFromPhotoId(noteId, fallbackMod) {
    if (!noteId) return;
    const targetMod = findNoteModuleById(noteId) || fallbackMod;
    if (targetMod) state.activeNoteMod = targetMod;
    state.activeNoteId = noteId;
    state.mode = "notes";
    state.cp = isRailCode(targetMod) ? targetMod : "ALL";
    window.history.replaceState(null, "", `#notes/${noteId}`);
    renderCpRail();
    render();
    window.scrollTo({ top: 0, behavior: "smooth" });
  }

  function renderPhotoAnswerPanel(item) {
    const cluesHtml = (item.visualClues || []).map((cl) => `<li>${esc(cl)}</li>`).join("");
    return `
      <div class="pid-answer-box">
        <div class="pid-identify">Identify: ${esc(item.identify)}</div>
        ${cluesHtml ? `<div><strong>What to Spot (Visual Clues):</strong><ul class="pid-clues">${cluesHtml}</ul></div>` : ""}
        <div><strong>Mechanism / Process Chain:</strong> ${esc(item.processChain)}</div>
        <div class="pid-trap"><strong>Exam Trap:</strong> ${esc(item.examTrap)}</div>
        <div class="pid-anchor"><strong>HK / Syllabus Anchor:</strong> ${esc(item.hkExample)}</div>
        <div class="fig-credit">Source: ${esc(item.credit || "Teaching Photo")}</div>
      </div>
    `;
  }

  function renderPhotoId(stage) {
    if (!photoIdBank.loaded) {
      stage.innerHTML = `<div class="empty-state"><h3>Loading Photo Identification question bank...</h3></div>`;
      return;
    }
    if (photoIdBank.error || !photoIdBank.items.length) {
      stage.innerHTML = `<div class="empty-state"><h3>Could not load Photo Identification bank</h3><p>Check that <code>notes/photo-id.json</code> is present.</p></div>`;
      return;
    }

    const activeMod = state.photoIdMod !== "ALL" ? state.photoIdMod : (state.cp !== "ALL" ? state.cp : "ALL");
    const itemsInMod = getFilteredPhotoIds(activeMod, true);
    const masteredInMod = itemsInMod.filter((x) => Boolean(progress.photoId?.[x.id])).length;
    const items = getFilteredPhotoIds(activeMod, false);

    const modList = ["ALL", "CP1", "CP2", "CP3", "CP4", "CP5", "CP6", "CP7", "EP1", "EP2"];
    const modPillsHtml = modList
      .map((m) => {
        const cnt = getFilteredPhotoIds(m, true).length;
        const label = m === "ALL" ? "All Topics" : m === "EP1" ? "EP1 Dynamic Earth" : m === "EP2" ? "EP2 Weather" : m;
        const isAct = activeMod === m;
        return `
          <button class="pid-mod-pill ${isAct ? "active" : ""}" data-pid-mod="${esc(m)}" type="button">
            <span>${esc(label)}</span>
            <span class="pid-mod-cnt">${cnt}</span>
          </button>
        `;
      })
      .join("");

    let bodyHtml = "";
    if (!items.length) {
      bodyHtml = `<div class="empty-state"><h3>No matching photo identification cards</h3><p>Adjust your module filter, mastery status filter, or search keywords.</p></div>`;
    } else if (state.photoIdView === "quiz") {
      const fKey = `${state.photoIdMod}|${state.cp}|${state.photoIdStatus}|${state.search}|${items.length}`;
      if (!state.photoIdQuiz || state.photoIdQuiz.filterKey !== fKey) {
        state.photoIdQuiz = buildPhotoQuizSession(items);
      }
      const qz = state.photoIdQuiz;
      const item = qz.items[qz.idx] || qz.items[0];
      const mColor = photoModColor(item.module);
      const isRevealed = Boolean(qz.revealed);
      const isMast = Boolean(progress.photoId?.[item.id]);
      const opts = qz.choicesMap[item.id] || [item.identify];
      const safeAlt = isRevealed ? item.identify : "HKDSE Geography Photo Identification";
      const safeCap = isRevealed ? item.identify : "Photo Identification — Inspect closely before revealing the mark scheme";
      const safeCred = isRevealed ? (item.credit || "") : "";

      const choicesHtml = opts
        .map((opt) => {
          let cls = "pid-choice-btn";
          if (isRevealed) {
            if (opt === item.identify) cls += " correct";
            else if (opt === qz.selected) cls += " wrong";
          }
          return `<button class="${cls}" data-pid-opt="${esc(opt)}" type="button" ${isRevealed ? "disabled" : ""}>${esc(opt)}</button>`;
        })
        .join("");

      bodyHtml = `
        <div class="pid-quiz-card">
          <div class="pid-quiz-top">
            <div class="pid-meta">
              <span class="badge" style="background:${mColor}18;color:${mColor}">${esc(item.module)}</span>
              <span class="badge badge-concepts">${esc(item.paper)}</span>
              <span class="pid-cat">${esc(item.category)}</span>
            </div>
            <span class="pid-cat">Photo ${qz.idx + 1} / ${qz.items.length} &middot; Score ${qz.score} / ${qz.totalAnswered}</span>
          </div>
          <div class="pid-img-wrap pid-quiz-img-wrap">
            <img src="${esc(item.src)}" alt="${esc(safeAlt)}" class="note-zoom-img" data-caption="${esc(safeCap)}" data-credit="${esc(safeCred)}" data-kind="Photo" />
            <span class="pid-zoom-chip">Click to zoom</span>
          </div>
          <p class="pid-prompt">${esc(item.prompt)}</p>
          <div class="pid-choices">${choicesHtml}</div>
          ${isRevealed ? renderPhotoAnswerPanel(item) : ""}
          <div class="pid-actions">
            ${!isRevealed ? `<button id="pidQuizSelfCheckBtn" class="btn" type="button">Skip MC &amp; Self-Check</button>` : ""}
            <button class="btn ${isMast ? "btn-emerald" : ""} pid-master-btn" data-pid-id="${esc(item.id)}" type="button">${isMast ? "Mastered ✓" : "Mark Mastered"}</button>
            <button class="btn pid-open-note-btn" data-pid-note="${esc(item.noteId)}" data-pid-mod="${esc(item.module)}" type="button">Open Study Note &rarr;</button>
            <div style="margin-left:auto;display:flex;gap:8px">
              <button id="pidQuizRestartBtn" class="btn" type="button">Restart Shuffle</button>
              <button id="pidQuizNextBtn" class="btn btn-primary" type="button">Next Photo &rarr;</button>
            </div>
          </div>
        </div>
      `;
    } else {
      const cardsHtml = items
        .map((item) => {
          const mColor = photoModColor(item.module);
          const isRevealed = Boolean(state.photoIdRevealed[item.id]);
          const isMast = Boolean(progress.photoId?.[item.id]);
          const safeAlt = isRevealed ? item.identify : "HKDSE Geography Photo Identification";
          const safeCap = isRevealed ? item.identify : "Photo Identification — Inspect closely before revealing the mark scheme";
          const safeCred = isRevealed ? (item.credit || "") : "";
          return `
            <article class="pid-card ${isMast ? "is-mastered" : ""}">
              <div class="pid-img-wrap">
                <img src="${esc(item.src)}" alt="${esc(safeAlt)}" loading="lazy" class="note-zoom-img" data-caption="${esc(safeCap)}" data-credit="${esc(safeCred)}" data-kind="Photo" />
                <span class="pid-zoom-chip">Click to zoom</span>
              </div>
              <div class="pid-meta">
                <span class="badge" style="background:${mColor}18;color:${mColor}">${esc(item.module)}</span>
                <span class="badge badge-concepts">${esc(item.paper)}</span>
                <span class="pid-cat">${esc(item.category)}</span>
              </div>
              <p class="pid-prompt">${esc(item.prompt)}</p>
              ${isRevealed ? renderPhotoAnswerPanel(item) : ""}
              <div class="pid-actions">
                <button class="btn btn-primary pid-reveal-btn" data-pid-rev="${esc(item.id)}" type="button">${isRevealed ? "Hide Mark Scheme" : "Reveal Mark Scheme"}</button>
                <button class="btn ${isMast ? "btn-emerald" : ""} pid-master-btn" data-pid-id="${esc(item.id)}" type="button">${isMast ? "Mastered ✓" : "Mark Mastered"}</button>
                <button class="btn pid-open-note-btn" data-pid-note="${esc(item.noteId)}" data-pid-mod="${esc(item.module)}" type="button">Open Study Note &rarr;</button>
              </div>
            </article>
          `;
        })
        .join("");
      bodyHtml = `<div class="pid-grid">${cardsHtml}</div>`;
    }

    stage.innerHTML = `
      <div class="section-bar">
        <div>
          <h2>HKDSE Photo Identification (${masteredInMod}/${itemsInMod.length} mastered)</h2>
          <p class="section-desc">Practise Paper 1 (CP1–CP7) &amp; Paper 2 (EP1–EP2) &ldquo;identify from photograph&rdquo; questions with visual clues, mechanism chains, and exam traps.</p>
        </div>
        <div class="controls-inline">
          <button id="pidViewGridBtn" class="btn ${state.photoIdView === "grid" ? "btn-primary" : ""}" type="button">Study Grid</button>
          <button id="pidViewQuizBtn" class="btn ${state.photoIdView === "quiz" ? "btn-primary" : ""}" type="button">Blind Quiz Drill</button>
          <select id="pidStatusSel" class="select-ctrl" aria-label="Filter by mastery status">
            <option value="all" ${state.photoIdStatus === "all" ? "selected" : ""}>All Status</option>
            <option value="unmastered" ${state.photoIdStatus === "unmastered" ? "selected" : ""}>Unmastered</option>
            <option value="mastered" ${state.photoIdStatus === "mastered" ? "selected" : ""}>Mastered</option>
          </select>
          ${state.photoIdView === "grid" ? `<button id="pidRevealAllBtn" class="btn" type="button">Reveal All</button><button id="pidHideAllBtn" class="btn" type="button">Hide All</button>` : ""}
        </div>
      </div>
      <div class="pid-mod-pills" role="group" aria-label="Filter Photo Identification by module">${modPillsHtml}</div>
      ${bodyHtml}
    `;

    stage.querySelectorAll(".pid-mod-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        const mod = btn.dataset.pidMod;
        state.photoIdMod = mod;
        state.cp = isRailCode(mod) ? mod : "ALL";
        state.photoIdQuiz = null;
        renderCpRail();
        render();
      });
    });

    $("#pidViewGridBtn")?.addEventListener("click", () => {
      state.photoIdView = "grid";
      render();
    });
    $("#pidViewQuizBtn")?.addEventListener("click", () => {
      state.photoIdView = "quiz";
      state.photoIdQuiz = null;
      render();
    });
    $("#pidStatusSel")?.addEventListener("change", (e) => {
      state.photoIdStatus = e.target.value;
      state.photoIdQuiz = null;
      render();
    });
    $("#pidRevealAllBtn")?.addEventListener("click", () => {
      items.forEach((it) => { state.photoIdRevealed[it.id] = true; });
      render();
    });
    $("#pidHideAllBtn")?.addEventListener("click", () => {
      items.forEach((it) => { delete state.photoIdRevealed[it.id]; });
      render();
    });

    stage.querySelectorAll(".pid-reveal-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.pidRev;
        if (state.photoIdRevealed[id]) delete state.photoIdRevealed[id];
        else state.photoIdRevealed[id] = true;
        render();
      });
    });

    stage.querySelectorAll(".pid-master-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const id = btn.dataset.pidId;
        progress.photoId = progress.photoId || {};
        if (progress.photoId[id]) delete progress.photoId[id];
        else progress.photoId[id] = true;
        saveProgress();
        render();
      });
    });

    stage.querySelectorAll(".pid-open-note-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        openNoteFromPhotoId(btn.dataset.pidNote, btn.dataset.pidMod);
      });
    });

    stage.querySelectorAll(".note-zoom-img").forEach((img) => {
      img.addEventListener("click", () => openLightbox(img));
    });

    stage.querySelectorAll(".pid-choice-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        const qz = state.photoIdQuiz;
        if (!qz || qz.revealed) return;
        const item = qz.items[qz.idx];
        const chosen = btn.dataset.pidOpt;
        qz.selected = chosen;
        qz.revealed = true;
        qz.totalAnswered += 1;
        if (chosen === item.identify) qz.score += 1;
        render();
      });
    });

    $("#pidQuizSelfCheckBtn")?.addEventListener("click", () => {
      if (!state.photoIdQuiz) return;
      state.photoIdQuiz.revealed = true;
      render();
    });

    $("#pidQuizNextBtn")?.addEventListener("click", () => {
      const qz = state.photoIdQuiz;
      if (!qz) return;
      qz.idx = (qz.idx + 1) % qz.items.length;
      qz.selected = null;
      qz.revealed = false;
      render();
      window.scrollTo({ top: 0, behavior: "smooth" });
    });

    $("#pidQuizRestartBtn")?.addEventListener("click", () => {
      state.photoIdQuiz = buildPhotoQuizSession(items);
      render();
    });
  }

  // ==================== VIEW: EXAM SKILLS (GROUPED) ====================
  function renderSkillsView(stage) {
    const subId = isSkillsMode(state.mode) ? state.mode : (state.lastSkillMode || "matrices");
    state.mode = subId;
    state.lastSkillMode = subId;

    const pillsHtml = SKILLS_MODES.map((s) => {
      const isAct = s.id === subId;
      const cnt = s.countFn();
      return `
        <button class="skills-subtab ${isAct ? "active" : ""}" data-skill-mode="${esc(s.id)}" type="button">
          <span>${esc(s.label)}</span>
          <span class="skills-subcount">${cnt}</span>
        </button>
      `;
    }).join("");

    stage.innerHTML = `
      <div class="skills-subnav" role="tablist" aria-label="Exam Skills modes">${pillsHtml}</div>
      <div id="skillsStageBody"></div>
    `;

    stage.querySelectorAll(".skills-subtab").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextId = btn.dataset.skillMode;
        if (!isSkillsMode(nextId)) return;
        state.mode = nextId;
        state.lastSkillMode = nextId;
        window.history.replaceState(null, "", `#skills/${nextId}`);
        render();
      });
    });

    const body = $("#skillsStageBody");
    if (subId === "photoid") renderPhotoId(body);
    else if (subId === "matrices") renderMatrices(body);
    else if (subId === "compare") renderCompare(body);
    else if (subId === "drills") renderDrills(body);
    else if (subId === "traps") renderTraps(body);
    else if (subId === "upgrades") renderUpgrades(body);
    else if (subId === "workouts") renderWorkouts(body);
  }

  // ==================== VIEW: DBQ DATA LAB ====================
  async function loadDbqLab() {
    try {
      const resp = await fetch("dbq/dbq-lab.json", { cache: "no-store" });
      if (!resp.ok) throw new Error("HTTP " + resp.status);
      const data = await resp.json();
      dbqLab = { loaded: true, error: false, data };
    } catch {
      dbqLab = { loaded: true, error: true, data: null };
    }
    updateTabCounts();
    if (state.mode === "dbq") render();
  }

  function getDbqActiveModule() {
    return state.cp !== "ALL" ? state.cp : (state.dbqMod || "ALL");
  }

  function getFilteredDbqPapers() {
    if (!dbqLab.loaded || !dbqLab.data || !Array.isArray(dbqLab.data.papers)) return [];
    const mod = getDbqActiveModule();
    const q = (state.search || "").trim().toLowerCase();
    let list = dbqLab.data.papers.filter((p) => {
      if (mod !== "ALL" && p.module !== mod) return false;
      if (state.dbqYear !== "ALL" && p.year !== state.dbqYear) return false;
      if (state.dbqModality !== "ALL" && !(p.stimuli || []).some((s) => (s.modalities || []).includes(state.dbqModality))) {
        return false;
      }
      if (state.dbqCategory !== "ALL" && !(p.subparts || []).some((sp) => sp.category === state.dbqCategory)) {
        return false;
      }
      if (q) {
        const hay = [
          p.module, p.year, p.qNum, p.caseAnchor, p.introFrame, p.narrativeArc, p.designNotes,
          ...(p.stimuli || []).flatMap((s) => [s.label, s.caption, s.kind]),
          ...(p.subparts || []).flatMap((sp) => [sp.part, sp.command, sp.stem, sp.demand, sp.trapNote, ...(sp.anchors || [])]),
        ].filter(Boolean).join(" ").toLowerCase();
        if (!hay.includes(q)) return false;
      }
      return true;
    });
    list = [...list].sort((a, b) =>
      state.dbqSort === "desc" ? (b.yearSort - a.yearSort) : (a.yearSort - b.yearSort)
    );
    return list;
  }

  function getFilteredDbqStimulusCount() {
    const papers = getFilteredDbqPapers();
    return papers.reduce((sum, p) => {
      const stims = state.dbqModality === "ALL"
        ? (p.stimuli || [])
        : (p.stimuli || []).filter((s) => (s.modalities || []).includes(state.dbqModality));
      return sum + stims.length;
    }, 0);
  }

  function renderDbqLab(stage) {
    if (!dbqLab.loaded) {
      stage.innerHTML = `<div class="empty-state"><h3>Loading CP7 DBQ Data Lab...</h3></div>`;
      return;
    }
    if (dbqLab.error || !dbqLab.data) {
      stage.innerHTML = `<div class="empty-state"><h3>Could not load DBQ Data Lab</h3><p>Check that <code>dbq/dbq-lab.json</code> is present.</p></div>`;
      return;
    }

    const d = dbqLab.data;
    const modLabelMap = Object.fromEntries((d.modalities || []).map((m) => [m.id, m.label]));
    const catMap = Object.fromEntries((d.categories || []).map((c) => [c.id, c]));
    const activeMod = getDbqActiveModule();
    const papers = getFilteredDbqPapers();
    const stimCount = getFilteredDbqStimulusCount();
    const q = (state.search || "").trim().toLowerCase();

    const viewPills = [
      { id: "gallery", label: `Cropped Data Gallery (${d.summary.totalStimuli})` },
      { id: "stimuli", label: "How HKEAA Brings Data" },
      { id: "handling", label: "How HKEAA Tests Handling" },
    ];

    let html = `
      <div class="section-bar">
        <div>
          <h2>HKDSE DBQ Data Lab &mdash; CP7 Stimulus &amp; Cognitive Audit</h2>
          <p class="section-desc">Explore every cropped HKEAA figure &amp; table (2012PP&ndash;2026), how data stimuli are designed, and how all 44 sub-parts (162 marks) test data handling.</p>
        </div>
        <div class="controls-inline">
          <a class="btn btn-primary" style="text-decoration:none" href="dbq/CP7_DBQ_Data_Lab_Guide.pdf" download="F6-Geography-CP7-DBQ-Data-Lab-Guide-2012PP-2026.pdf" target="_blank" rel="noopener">Download PDF</a>
          ${state.dbqView === "gallery" ? `
            <button id="dbqNotesToggleBtn" class="btn ${state.dbqShowNotes ? "btn-primary" : ""}" type="button">${state.dbqShowNotes ? "Hide Examiner Notes" : "Show All Examiner Notes"}</button>
            <button id="dbqSortBtn" class="btn" type="button">${state.dbqSort === "asc" ? "Order: 2012PP &rarr; 2026" : "Order: 2026 &rarr; 2012PP"}</button>
          ` : ""}
        </div>
      </div>

      <div class="dbq-subnav">
        <div class="dbq-view-pills" role="tablist" aria-label="DBQ Data Lab views">
          ${viewPills.map((v) => `
            <button class="dbq-view-pill ${state.dbqView === v.id ? "active" : ""}" data-dbq-view="${v.id}" type="button" role="tab" aria-selected="${state.dbqView === v.id}">${esc(v.label)}</button>
          `).join("")}
        </div>
      </div>

      <div class="dbq-summary-strip">
        <span><strong>Scope:</strong> ${esc((d.modulesCovered || ["CP7"]).join(", "))} Global Warming (2012PP&ndash;2026)</span>
        <span>&middot;</span>
        <span><strong>${d.summary.totalPapers}</strong> DBQs</span>
        <span>&middot;</span>
        <span><strong>${d.summary.totalStimuli}</strong> Cropped Figures/Tables</span>
        <span>&middot;</span>
        <span><strong>${d.summary.totalSubparts}</strong> Sub-parts (<strong>${d.summary.totalMarks}</strong> marks)</span>
        <span>&middot;</span>
        <span><strong>${d.summary.higherOrderPct}%</strong> Higher-Order vs <strong>${d.summary.literalPct}%</strong> Literal Read-off</span>
      </div>
    `;

    if (activeMod !== "ALL" && !(d.modulesCovered || []).includes(activeMod)) {
      html += `
        <div class="empty-state">
          <h3>DBQ Data Lab currently covers CP7 (Global Warming)</h3>
          <p>All 9 official CP7 Paper 1 DBQs (2012PP&ndash;2026, 25 cropped figures &amp; tables) are ready below. Other modules (CP1&ndash;CP6, EP1&ndash;EP2) can be added next.</p>
          <div style="margin-top:12px">
            <button id="dbqSwitchCp7Btn" class="btn btn-primary" type="button">Switch to CP7 DBQ Data Lab</button>
          </div>
        </div>
      `;
      stage.innerHTML = html;
      bindDbqControls(stage);
      return;
    }

    if (state.dbqView === "gallery") {
      const years = ["ALL", ...(d.papers || []).map((p) => p.year)];
      const hasFilters = state.dbqYear !== "ALL" || state.dbqModality !== "ALL" || state.dbqCategory !== "ALL";

      html += `
        <div class="dbq-filter-bar">
          <div class="dbq-year-rail" role="group" aria-label="Filter by exam sitting">
            <span class="subrail-label">Sitting:</span>
            ${years.map((yr) => `
              <button class="dbq-year-chip ${state.dbqYear === yr ? "active" : ""}" data-dbq-year="${esc(yr)}" type="button">${yr === "ALL" ? "All (9)" : esc(yr)}</button>
            `).join("")}
          </div>
          <div class="dbq-filter-controls">
            <select id="dbqModalitySel" class="select-pill" aria-label="Filter by stimulus format">
              <option value="ALL" ${state.dbqModality === "ALL" ? "selected" : ""}>All Stimulus Formats (25)</option>
              ${(d.modalities || []).map((m) => `
                <option value="${esc(m.id)}" ${state.dbqModality === m.id ? "selected" : ""}>${esc(m.label)}</option>
              `).join("")}
            </select>
            <select id="dbqCatSel" class="select-pill" aria-label="Filter by data-handling category">
              <option value="ALL" ${state.dbqCategory === "ALL" ? "selected" : ""}>All Cognitive Categories (44 parts)</option>
              ${(d.categories || []).map((c) => `
                <option value="${esc(c.id)}" ${state.dbqCategory === c.id ? "selected" : ""}>${esc(c.code)}: ${esc(c.shortLabel)} (${c.marks}m)</option>
              `).join("")}
            </select>
            ${hasFilters ? `<button id="dbqClearBtn" class="btn" type="button">Reset Filters</button>` : ""}
            <span style="margin-left:auto;font-size:12.5px;color:var(--ink-muted)">Showing <strong>${papers.length}</strong> papers &middot; <strong>${stimCount}</strong> crops</span>
          </div>
        </div>
      `;

      if (!papers.length) {
        html += `<div class="empty-state"><h3>No CP7 DBQ papers match these filters</h3><p>Try resetting the year, stimulus format, cognitive category, or clearing search.</p></div>`;
        stage.innerHTML = html;
        bindDbqControls(stage);
        return;
      }

      html += `<div class="dbq-paper-stack">` + papers.map((p) => {
        const meta = cpMeta(p.module);
        const notesOpen = state.dbqShowNotes || Boolean(state.dbqOpenNotes[p.id]);
        const stimList = p.stimuli || [];
        const subList = p.subparts || [];

        const stimHtml = stimList.map((s) => {
          const isMatch = state.dbqModality !== "ALL" && (s.modalities || []).includes(state.dbqModality);
          const modTags = (s.modalities || []).map((mid) => `<span class="dbq-mod-tag">${esc(modLabelMap[mid] || mid)}</span>`).join("");
          return `
            <figure class="dbq-fig-card ${isMatch ? "is-match" : ""}">
              <div class="dbq-fig-frame">
                <img
                  src="${esc(s.img)}"
                  alt="${esc(p.year)} ${esc(s.label)}: ${esc(s.caption)}"
                  loading="lazy"
                  data-kind="${esc(s.kind || "Figure")}"
                  data-caption="${esc(p.year + " " + p.qNum + " " + s.label + " — " + s.caption)}"
                  data-credit="${esc(s.credit || "HKEAA HKDSE Geography Paper 1")}"
                />
              </div>
              <figcaption class="dbq-fig-meta">
                <div class="dbq-fig-top">
                  <span class="dbq-fig-label">${esc(s.label)}</span>
                  <div class="dbq-mod-tags">${modTags}</div>
                </div>
                <p class="dbq-fig-cap">${esc(s.caption)}</p>
              </figcaption>
            </figure>
          `;
        }).join("");

        const subHtml = subList.map((sp) => {
          const cat = catMap[sp.category] || { code: sp.category, shortLabel: sp.category, color: "#475569" };
          const trapKey = `${p.id}::${sp.part}`;
          const trapOpen = state.dbqShowNotes || Boolean(state.dbqOpenTraps[trapKey]);
          const isMatch = (state.dbqCategory !== "ALL" && sp.category === state.dbqCategory)
            || (q && [sp.part, sp.command, sp.stem, sp.demand, sp.trapNote].join(" ").toLowerCase().includes(q));
          const anchorsHtml = (sp.anchors || []).map((a) => `<span class="dbq-anchor-chip">${esc(a)}</span>`).join("");
          return `
            <div class="dbq-subpart-row ${isMatch ? "is-match" : ""}">
              <div class="dbq-subpart-top">
                <div class="dbq-subpart-left">
                  <span class="dbq-part-code">${esc(sp.part)}</span>
                  <span class="dbq-marks-pill">${sp.marks} ${sp.marks === 1 ? "mark" : "marks"}</span>
                  <span class="dbq-cat-pill" style="background:${esc(cat.color)}" title="${esc(cat.label)}">${esc(cat.code)} &middot; ${esc(cat.shortLabel)}</span>
                  ${anchorsHtml}
                </div>
                <button class="btn dbq-trap-toggle" data-trap-key="${esc(trapKey)}" type="button" style="padding:3px 9px;font-size:11.5px">${trapOpen ? "Hide Demand" : "Demand &amp; Trap"}</button>
              </div>
              <p class="dbq-subpart-stem"><strong>[${esc(sp.command)}]</strong> ${esc(sp.stem)}</p>
              ${trapOpen ? `
                <div class="dbq-trap-box">
                  <div><strong>Cognitive Demand:</strong> ${esc(sp.demand)}</div>
                  ${sp.trapNote ? `<div class="dbq-trap-warn"><strong>Examiner Trap / MS Note:</strong> ${esc(sp.trapNote)}</div>` : ""}
                </div>
              ` : ""}
            </div>
          `;
        }).join("");

        return `
          <article class="dbq-paper-card" id="dbq-paper-${esc(p.id)}">
            <div class="dbq-paper-head">
              <div class="dbq-paper-title-wrap">
                <div class="dbq-paper-badges">
                  <span class="badge" style="background:${meta.color}18;color:${meta.color}">${esc(p.module)}</span>
                  <span class="badge">${esc(p.year)} &middot; ${esc(p.qNum)}</span>
                  <span class="badge">${p.totalMarks} marks</span>
                  ${p.popularity ? `<span class="badge badge-hk">Candidate Popularity: ${esc(p.popularity)}</span>` : ""}
                </div>
                <h3 class="dbq-paper-title">${esc(p.year)} ${esc(p.qNum)} &mdash; ${esc(p.caseAnchor)}</h3>
              </div>
              <button class="btn dbq-note-toggle ${notesOpen ? "btn-primary" : ""}" data-note-paper="${esc(p.id)}" type="button">
                ${notesOpen ? "Hide Design Notes" : "Design &amp; Examiner Notes"}
              </button>
            </div>

            <blockquote class="dbq-intro-frame">${esc(p.introFrame)}</blockquote>
            <div class="dbq-arc-ribbon">
              <span class="dbq-arc-label">Narrative Ladder:</span>
              <span>${esc(p.narrativeArc)}</span>
            </div>

            <div class="dbq-stimuli-grid">${stimHtml}</div>
            <div class="dbq-subparts-wrap">${subHtml}</div>

            ${notesOpen ? `
              <div class="dbq-design-notes">
                <strong>HKEAA Design &amp; Discussion Notes:</strong> ${esc(p.designNotes)}
              </div>
            ` : ""}
          </article>
        `;
      }).join("") + `</div>`;
    } else if (state.dbqView === "stimuli") {
      html += `
        <div class="section-bar" style="margin-bottom:10px">
          <div>
            <h3>1. Six Stimulus Formats in HKEAA CP7 DBQs</h3>
            <p class="section-desc">25 numbered Figures &amp; Tables across 9 papers (plus embedded sub-panels inside composite figures = 30 total visual artefacts).</p>
          </div>
        </div>
        <div class="dbq-tax-grid">
          ${(d.modalities || []).map((m) => `
            <div class="dbq-tax-card">
              <div class="dbq-tax-head">
                <h3>${esc(m.label)}</h3>
                <span class="badge">${m.numberedCount} numbered${m.embeddedCount ? ` + ${m.embeddedCount} embedded` : ""}</span>
              </div>
              <p>${esc(m.designFeatures)}</p>
              <div class="dbq-occ-list">
                ${(m.occurrences || []).map((oc) => `<span class="dbq-occ-chip">${esc(oc)}</span>`).join("")}
              </div>
              <div style="margin-top:auto;padding-top:4px">
                <button class="btn btn-primary dbq-jump-mod" data-jump-modality="${esc(m.id)}" type="button">View matching crops &rarr;</button>
              </div>
            </div>
          `).join("")}
        </div>

        <div class="section-bar" style="margin-bottom:10px">
          <div>
            <h3>2. HKEAA&rsquo;s 4-Rung &ldquo;Narrative Ladder&rdquo; Architecture</h3>
            <p class="section-desc">Every 18-mark CP7 DBQ bundles 2&ndash;4 complementary stimuli that move students sequentially from global driver to local evaluation.</p>
          </div>
        </div>
        <div class="dbq-ladder">
          ${(d.narrativeLadder || []).map((r) => `
            <div class="dbq-rung">
              <span class="dbq-rung-num">Rung ${r.rung}</span>
              <h4>${esc(r.title)}</h4>
              <p>${esc(r.description)}</p>
              <p style="font-size:11.5px;color:var(--ink-muted);margin-top:auto">${esc(r.examples)}</p>
            </div>
          `).join("")}
        </div>

        <div class="section-bar" style="margin-bottom:10px">
          <div>
            <h3>3. Four Signature HKEAA Data-Design Moves &amp; Hidden Traps</h3>
            <p class="section-desc">Recurring exam-setting patterns verified across 2012PP&ndash;2026 papers and official examiner reports.</p>
          </div>
        </div>
        <div class="dbq-tax-grid">
          ${(d.designMoves || []).map((mv) => `
            <div class="dbq-tax-card">
              <h3>${esc(mv.title)}</h3>
              <p>${esc(mv.summary)}</p>
              <div class="dbq-trap-warn" style="font-size:12.5px"><strong>Key Evidence:</strong> ${esc(mv.examples)}</div>
            </div>
          `).join("")}
        </div>
      `;
    } else if (state.dbqView === "handling") {
      const cats = d.categories || [];
      const totalMarks = d.summary.totalMarks || 162;

      html += `
        <div class="dbq-kpi-row">
          <div class="dbq-kpi-box"><strong>${d.summary.higherOrderPct}%</strong><span>Higher-Order Marks (Cats 3&ndash;6: 144/162)</span></div>
          <div class="dbq-kpi-box"><strong>${d.summary.literalPct}%</strong><span>Literal Extraction &amp; Trends (Cats 1&ndash;2: 18/162)</span></div>
          <div class="dbq-kpi-box"><strong>45.1%</strong><span>Mechanism &amp; Causal Synthesis Alone (Cat 3: 73m)</span></div>
          <div class="dbq-kpi-box"><strong>19.8%</strong><span>Fixed 4-Mark Closing Evaluation (Cat 6: 32m)</span></div>
        </div>

        <div class="dbq-weight-bar-wrap">
          <div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px">
            <strong style="font-size:14px">Mark-Weight Distribution Across All 162 CP7 DBQ Marks (Click any segment to view crops)</strong>
            <span style="font-size:12px;color:var(--ink-muted)">44 verbatim sub-parts &middot; 9 papers</span>
          </div>
          <div class="dbq-weight-bar" role="group" aria-label="Mark weight bar by cognitive category">
            ${cats.map((c) => {
              const pct = ((c.marks / totalMarks) * 100).toFixed(1);
              return `<button class="dbq-weight-seg" data-jump-cat="${esc(c.id)}" type="button" style="width:${pct}%;background:${esc(c.color)}" title="${esc(c.code + ': ' + c.label + ' — ' + c.marks + ' marks (' + pct + '%)')}">${c.pctMarks >= 6 ? `${esc(c.code)} (${c.pctMarks}%)` : ""}</button>`;
            }).join("")}
          </div>
          <div class="dbq-weight-legend">
            ${cats.map((c) => `
              <span class="dbq-legend-item">
                <span class="dbq-legend-dot" style="background:${esc(c.color)}"></span>
                <span><strong>${esc(c.code)}:</strong> ${esc(c.shortLabel)} (${c.marks}m &middot; ${c.pctMarks}%)</span>
              </span>
            `).join("")}
          </div>
        </div>

        <div class="dbq-tax-grid">
          ${cats.map((c) => `
            <div class="dbq-tax-card" style="border-top:4px solid ${esc(c.color)}">
              <div class="dbq-tax-head">
                <h3>${esc(c.code)} &mdash; ${esc(c.label)}</h3>
                <span class="dbq-cat-pill" style="background:${esc(c.color)}">${c.subparts} parts &middot; ${c.marks}m (${c.pctMarks}%)</span>
              </div>
              <p><strong>What HKEAA asks (${esc(c.typicalMarks)}):</strong> ${esc(c.whatHkeaaAsks)}</p>
              <div class="dbq-trap-warn" style="font-size:12.5px"><strong>Examiner Pitfalls:</strong> ${esc(c.examinerPitfalls)}</div>
              <div style="margin-top:auto;padding-top:4px">
                <button class="btn btn-primary dbq-jump-cat" data-jump-cat="${esc(c.id)}" type="button">Filter ${c.subparts} sub-parts in Gallery &rarr;</button>
              </div>
            </div>
          `).join("")}
        </div>

        <div class="section-bar" style="margin-bottom:10px">
          <div>
            <h3>Complete 44-Sub-Part Master Matrix (2012PP&ndash;2026)</h3>
            <p class="section-desc">Click any sitting year to inspect the cropped figures and full question context.</p>
          </div>
        </div>
        <div class="dbq-matrix-wrap">
          <table class="matrix-table">
            <thead>
              <tr>
                <th>Sitting</th>
                <th>Part</th>
                <th>Marks</th>
                <th>Category</th>
                <th>Data Anchor(s)</th>
                <th>Verbatim Stem &amp; Cognitive Demand</th>
              </tr>
            </thead>
            <tbody>
              ${papers.flatMap((p) => (p.subparts || []).map((sp) => {
                const cat = catMap[sp.category] || { code: sp.category, shortLabel: sp.category, color: "#475569" };
                return `
                  <tr>
                    <td data-label="Sitting"><button class="dbq-year-jump" data-jump-year="${esc(p.year)}" type="button">${esc(p.year)} ${esc(p.qNum)}</button></td>
                    <td data-label="Part"><strong>${esc(sp.part)}</strong></td>
                    <td data-label="Marks">${sp.marks}</td>
                    <td data-label="Category"><span class="dbq-cat-pill" style="background:${esc(cat.color)}">${esc(cat.code)} &middot; ${esc(cat.shortLabel)}</span></td>
                    <td data-label="Data Anchor">${esc((sp.anchors || []).join(", ") || "Diagram")}</td>
                    <td data-label="Stem &amp; Demand">
                      <div><strong>[${esc(sp.command)}]</strong> ${esc(sp.stem)}</div>
                      <div style="font-size:12px;color:var(--ink-secondary);margin-top:3px">${esc(sp.demand)}</div>
                    </td>
                  </tr>
                `;
              })).join("")}
            </tbody>
          </table>
        </div>
      `;
    }

    if (d.boundaryNote) {
      html += `<p style="margin-top:16px;font-size:12px;color:var(--ink-muted)">${esc(d.boundaryNote)}</p>`;
    }

    stage.innerHTML = html;
    bindDbqControls(stage);
  }

  function bindDbqControls(stage) {
    stage.querySelectorAll(".dbq-view-pill").forEach((btn) => {
      btn.addEventListener("click", () => {
        const nextView = btn.dataset.dbqView;
        if (!["gallery", "stimuli", "handling"].includes(nextView)) return;
        state.dbqView = nextView;
        window.history.replaceState(null, "", nextView === "gallery" ? "#dbq" : `#dbq/${nextView}`);
        render();
      });
    });

    $("#dbqSwitchCp7Btn")?.addEventListener("click", () => {
      state.cp = "CP7";
      state.dbqMod = "CP7";
      renderCpRail();
      render();
    });

    $("#dbqNotesToggleBtn")?.addEventListener("click", () => {
      state.dbqShowNotes = !state.dbqShowNotes;
      render();
    });

    $("#dbqSortBtn")?.addEventListener("click", () => {
      state.dbqSort = state.dbqSort === "asc" ? "desc" : "asc";
      render();
    });

    stage.querySelectorAll(".dbq-year-chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.dbqYear = btn.dataset.dbqYear;
        render();
      });
    });

    $("#dbqModalitySel")?.addEventListener("change", (e) => {
      state.dbqModality = e.target.value;
      render();
    });

    $("#dbqCatSel")?.addEventListener("change", (e) => {
      state.dbqCategory = e.target.value;
      render();
    });

    $("#dbqClearBtn")?.addEventListener("click", () => {
      state.dbqYear = "ALL";
      state.dbqModality = "ALL";
      state.dbqCategory = "ALL";
      render();
    });

    stage.querySelectorAll(".dbq-note-toggle").forEach((btn) => {
      btn.addEventListener("click", () => {
        const pid = btn.dataset.notePaper;
        state.dbqOpenNotes[pid] = !state.dbqOpenNotes[pid];
        render();
      });
    });

    stage.querySelectorAll(".dbq-trap-toggle").forEach((btn) => {
      btn.addEventListener("click", () => {
        const key = btn.dataset.trapKey;
        state.dbqOpenTraps[key] = !state.dbqOpenTraps[key];
        render();
      });
    });

    stage.querySelectorAll(".dbq-fig-frame img").forEach((img) => {
      img.addEventListener("click", () => openLightbox(img));
    });

    stage.querySelectorAll("[data-jump-modality]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.dbqModality = btn.dataset.jumpModality;
        state.dbqYear = "ALL";
        state.dbqCategory = "ALL";
        state.dbqView = "gallery";
        window.history.replaceState(null, "", "#dbq");
        render();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });

    stage.querySelectorAll("[data-jump-cat]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.dbqCategory = btn.dataset.jumpCat;
        state.dbqYear = "ALL";
        state.dbqModality = "ALL";
        state.dbqView = "gallery";
        window.history.replaceState(null, "", "#dbq");
        render();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });

    stage.querySelectorAll("[data-jump-year]").forEach((btn) => {
      btn.addEventListener("click", () => {
        state.dbqYear = btn.dataset.jumpYear;
        state.dbqModality = "ALL";
        state.dbqCategory = "ALL";
        state.dbqView = "gallery";
        window.history.replaceState(null, "", "#dbq");
        render();
        window.scrollTo({ top: 0, behavior: "smooth" });
      });
    });
  }

  // ==================== MAIN RENDER ====================
  function render() {
    syncActiveModeTab();
    updateTabCounts();
    updateMasteryRing();
    const stage = $("#mainStage");
    if (state.mode === "flashcards") renderFlashcards(stage);
    else if (isSkillsMode(state.mode)) renderSkillsView(stage);
    else if (state.mode === "scanner") renderScanner(stage);
    else if (state.mode === "maps") renderMaps(stage);
    else if (state.mode === "notes") renderNotes(stage);
    else if (state.mode === "mc") renderMc(stage);
    else if (state.mode === "dbq") renderDbqLab(stage);
  }

  // ==================== INIT EVENTS ====================
  function applyTheme(theme) {
    document.documentElement.setAttribute("data-theme", theme);
    $("#themeIcon").innerHTML = theme === "dark" ? "&#9728;" : "&#9790;";
    const frame = $("#gisMapFrame");
    if (frame && frame.contentWindow) {
      frame.contentWindow.postMessage({ type: "setTheme", theme }, "*");
    }
  }

  function init() {
    if (initialized) return;
    DATA = window.GEO_DATA;
    if (!DATA) return;
    initialized = true;

    applyTheme(progress.theme || "light");
    renderCpRail();
    loadIssues();
    loadNotesIndex();
    loadPhotoIdBank();
    loadMcBank();
    loadDbqLab();

    $("#closeLightboxModal")?.addEventListener("click", closeLightbox);
    $("#lightboxModal")?.addEventListener("click", (e) => {
      if (e.target === $("#lightboxModal")) closeLightbox();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeLightbox();
    });
    window.addEventListener("hashchange", () => {
      handleRouteHash();
      render();
    });

    $$(".booklet-btn").forEach((btn) => {
      btn.addEventListener("click", () => {
        $$(".booklet-btn").forEach((b) => {
          b.classList.remove("active");
          b.setAttribute("aria-selected", "false");
        });
        btn.classList.add("active");
        btn.setAttribute("aria-selected", "true");
        state.booklet = btn.dataset.booklet;
        state.fcIndex = 0;
        state.fcFlipped = false;
        render();
      });
    });

    $$(".mode-tab").forEach((btn) => {
      btn.addEventListener("click", () => {
        const picked = btn.dataset.mode;
        if (picked === "skills") {
          state.mode = state.lastSkillMode || "matrices";
        } else {
          state.mode = picked;
        }
        syncActiveModeTab();
        if (state.mode === "notes" && state.cp !== "ALL") {
          const modObj = (notesIndex.modules || []).find((m) => m.code === state.cp);
          if (modObj && state.activeNoteMod !== state.cp) {
            state.activeNoteMod = state.cp;
            if (modObj.notes && modObj.notes.length) {
              state.activeNoteId = modObj.notes[0].id;
            }
          }
        }
        if (state.mode === "photoid") {
          state.photoIdMod = state.cp;
          state.photoIdQuiz = null;
        }
        if (state.mode === "dbq") {
          state.dbqMod = state.cp;
        }
        if (state.mode === "mc") {
          const prevTopic = state.mcTopic;
          if (!["EP1", "MAP"].includes(state.mcTopic) || state.cp !== "ALL") {
            state.mcTopic = MC_TOPIC_DEFS.some((t) => t.code === state.cp) ? state.cp : "ALL";
          }
          if (!mcBank.loaded && !mcBank.loading) {
            loadMcBank();
          } else if (mcBank.loaded && (!state.mcRound || state.mcTopic !== prevTopic)) {
            startMcRound();
          }
        }
        const nextHash =
          state.mode === "mc"
            ? (state.mcTopic && state.mcTopic !== "ALL" ? `#mc/${state.mcTopic}` : "#mc")
            : state.mode === "notes"
              ? (state.activeNoteId ? `#notes/${state.activeNoteId}` : "#notes")
              : state.mode === "dbq"
                ? (state.dbqView && state.dbqView !== "gallery" ? `#dbq/${state.dbqView}` : "#dbq")
                : isSkillsMode(state.mode)
                  ? `#skills/${state.mode}`
                  : `#${state.mode}`;
        window.history.replaceState(null, "", nextHash);
        render();
      });
    });

    const searchInput = $("#globalSearch");
    const clearBtn = $("#clearSearch");
    searchInput.addEventListener("input", () => {
      state.search = searchInput.value;
      clearBtn.classList.toggle("hidden", !state.search);
      state.fcIndex = 0;
      state.fcFlipped = false;
      state.photoIdQuiz = null;
      if (state.mode === "mc" && state.mcView === "round" && mcBank.loaded) startMcRound();
      render();
    });
    clearBtn.addEventListener("click", () => {
      searchInput.value = "";
      state.search = "";
      clearBtn.classList.add("hidden");
      state.fcIndex = 0;
      state.photoIdQuiz = null;
      if (state.mode === "mc" && state.mcView === "round" && mcBank.loaded) startMcRound();
      render();
    });

    $("#themeToggle").addEventListener("click", () => {
      progress.theme = progress.theme === "dark" ? "light" : "dark";
      applyTheme(progress.theme);
      saveProgress();
    });

    $("#signOutBtn")?.addEventListener("click", () => {
      window.signOutGeoApp?.();
    });

    const closeGuide = () => {
      const m = $("#guideModal");
      const v = $("#guideVideo");
      if (v) v.pause();
      if (m) m.classList.add("hidden");
    };
    $("#guideBtn")?.addEventListener("click", () => {
      $("#guideModal")?.classList.remove("hidden");
    });
    $("#closeGuideModal")?.addEventListener("click", closeGuide);
    $("#doneGuideBtn")?.addEventListener("click", closeGuide);
    $("#guideModal")?.addEventListener("click", (e) => {
      if (e.target === $("#guideModal")) closeGuide();
    });

    $("#progressBtn").addEventListener("click", openProgressModal);
    $("#closeProgressModal").addEventListener("click", () => $("#progressModal").classList.add("hidden"));
    $("#doneProgressBtn").addEventListener("click", () => $("#progressModal").classList.add("hidden"));
    $("#progressModal").addEventListener("click", (e) => {
      if (e.target === $("#progressModal")) $("#progressModal").classList.add("hidden");
    });
    $("#resetProgressBtn").addEventListener("click", () => {
      if (confirm("Reset all saved flashcard ratings, drill notes, and checklists?")) {
        const curTheme = progress.theme;
        progress = structuredClone(defaultProgress);
        progress.theme = curTheme;
        saveProgress();
        openProgressModal();
        render();
      }
    });

    // Keyboard shortcuts for Flashcards & MC Drilling
    document.addEventListener("keydown", (e) => {
      if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
      if (e.ctrlKey || e.metaKey || e.altKey) return;
      const lb = $("#lightboxModal");
      if (lb && !lb.classList.contains("hidden")) return;

      if (state.mode === "flashcards") {
        if (e.code === "Space") {
          e.preventDefault();
          state.fcFlipped = !state.fcFlipped;
          $("#activeFlashcard")?.classList.toggle("flipped", state.fcFlipped);
        } else if (e.code === "ArrowRight") {
          $("#nextCardBtn")?.click();
        } else if (e.code === "ArrowLeft") {
          $("#prevCardBtn")?.click();
        } else if (e.key === "1") {
          document.querySelector('[data-rate="review"]')?.click();
        } else if (e.key === "2") {
          document.querySelector('[data-rate="learning"]')?.click();
        } else if (e.key === "3") {
          document.querySelector('[data-rate="mastered"]')?.click();
        }
      } else if (state.mode === "mc" && state.mcView === "round" && state.mcLayout === "single") {
        if (e.code === "ArrowRight") {
          $("#mcNextBtn")?.click();
        } else if (e.code === "ArrowLeft") {
          $("#mcPrevBtn")?.click();
        } else if (["1", "2", "3", "4", "a", "b", "c", "d", "A", "B", "C", "D"].includes(e.key)) {
          const mapKey = { "1": "A", "2": "B", "3": "C", "4": "D" }[e.key] || e.key.toUpperCase();
          const btn = document.querySelector(`.mc-opt-btn[data-mc-opt="${mapKey}"]`);
          if (btn && !btn.disabled) btn.click();
        }
      }
    });

    $$(".booklet-switch, .mode-nav, .cp-rail-inner").forEach((el) => {
      el.addEventListener(
        "wheel",
        (e) => {
          if (el.scrollWidth <= el.clientWidth) return;
          if (Math.abs(e.deltaY) > Math.abs(e.deltaX)) {
            el.scrollLeft += e.deltaY;
            e.preventDefault();
          }
        },
        { passive: false }
      );
    });

    handleRouteHash();
    render();
  }

  window.initGeoApp = init;
})();
