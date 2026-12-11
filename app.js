(function () {
  "use strict";

  let DATA = null;
  let initialized = false;
  const STORAGE_KEY = "nplc_hkdse_geo_cp1_7_v1";

  const defaultProgress = {
    cards: {},       // uid -> "review" | "learning" | "mastered"
    compares: {},    // uid -> true (got it)
    drills: {},      // uid -> { text, done }
    traps: {},       // uid -> { text, done }
    upgrades: {},    // uid -> { text, done }
    workouts: {},    // uid -> { steps: [], checks: [] }
    notesRead: {},   // noteId -> true
    theme: "light",
  };

  function loadProgress() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return structuredClone(defaultProgress);
      return Object.assign(structuredClone(defaultProgress), JSON.parse(raw));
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
    mode: "flashcards", // flashcards | matrices | compare | drills | traps | upgrades | workouts | scanner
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
    activeMapId: "sahel", // sahel | southern-california
    activeNoteMod: "CP1",
    activeNoteId: null,
  };

  let scannerData = { updatedAt: "", aiEnabled: false, issues: [], loaded: false, error: false };
  let notesIndex = { totalNotes: 0, totalFigures: 0, modules: [], loaded: false, error: false };
  const notesModuleCache = {}; // modCode -> { notes: [...] }

  const timers = {}; // workout uid -> { remaining, running, intervalId }

  const GIS_MAPS = [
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

  function updateTabCounts() {
    $("#cnt-flashcards").textContent = DATA.flashcards.filter((c) =>
      matchesFilter(c, [c.cp, c.tag, c.frontTitle, c.frontQ, c.name, ...c.sections.map((s) => s.text)])
    ).length;
    $("#cnt-matrices").textContent = getFilteredMatrices().length;
    $("#cnt-compare").textContent = getFilteredCompares().length;
    $("#cnt-drills").textContent = getFilteredDrills().length;
    $("#cnt-traps").textContent = getFilteredTraps().length;
    $("#cnt-upgrades").textContent = getFilteredUpgrades().length;
    $("#cnt-workouts").textContent = getFilteredWorkouts().length;
    const scEl = $("#cnt-scanner");
    if (scEl) scEl.textContent = getFilteredIssues().length;
    const mpEl = $("#cnt-maps");
    if (mpEl) mpEl.textContent = getFilteredMaps().length;
    const ntEl = $("#cnt-notes");
    if (ntEl) ntEl.textContent = getFilteredNoteCount();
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
      `<button class="cp-chip ${state.cp === "ALL" ? "active" : ""}" data-cp="ALL">All CP1–CP7</button>`,
      ...DATA.meta.cps.map(
        (c) =>
          `<button class="cp-chip ${state.cp === c.code ? "active" : ""}" data-cp="${c.code}">
            <span class="cp-dot" style="background:${c.color}"></span>${c.code} &middot; ${esc(c.short)}
          </button>`
      ),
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
          <h2>CP1–CP7 Master Reference Matrices</h2>
          <p class="section-desc">Complete one-page process chains, exam traps, merits, limitations &amp; case studies from Booklets 1 &amp; 2.</p>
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
        const pct = Math.round((cpMastered / cpCards.length) * 100);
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
      <h3 style="margin:0 0 10px;font-size:14px;color:var(--ink-secondary)">Flashcard Mastery by Topic (Booklet 1 + Booklet 2)</h3>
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
        : "Try switching to &ldquo;All Sources&rdquo;, &ldquo;All CP1–CP7&rdquo;, or lowering the star threshold.";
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
        $$(".mode-tab").forEach((b) => b.classList.toggle("active", b.dataset.mode === "flashcards"));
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
            <h2>CP5 Interactive GIS Maps</h2>
            <p class="section-desc">Layered interactive maps for Sahel and Southern California farming systems.</p>
          </div>
        </div>
        <div class="empty-state">
          <h3>No GIS maps match the current CP filter or search</h3>
          <p>Switch the topic rail to <strong>All CP1–CP7</strong> or <strong>CP5 · Farming</strong>, or clear your search.</p>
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
          <h2>CP5 &amp; CP7 Interactive GIS Maps</h2>
          <p class="section-desc">Toggle layers inside one unified map, read real coordinates under your cursor, trace 5-sphere cascades, and toggle Student Discovery Mode.</p>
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

      <div class="matrix-card"${active.cp === "CP7" ? ' style="display:none"' : ""}>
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
        if (["CP1", "CP2", "CP3", "CP4", "CP5", "CP6", "CP7"].includes(foundMod)) {
          state.cp = foundMod;
          renderCpRail();
        }
      }
    }
    state.mode = "notes";
    $$(".mode-tab").forEach((b) => b.classList.toggle("active", b.dataset.mode === "notes"));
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
        if (["CP1", "CP2", "CP3", "CP4", "CP5", "CP6", "CP7"].includes(nextMod)) {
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
            state.activeMapId = btn.dataset.openMap;
            state.cp = "CP5";
            state.mode = "maps";
            $$(".mode-tab").forEach((b) => b.classList.toggle("active", b.dataset.mode === "maps"));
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

  // ==================== MAIN RENDER ====================
  function render() {
    updateTabCounts();
    updateMasteryRing();
    const stage = $("#mainStage");
    if (state.mode === "flashcards") renderFlashcards(stage);
    else if (state.mode === "matrices") renderMatrices(stage);
    else if (state.mode === "compare") renderCompare(stage);
    else if (state.mode === "drills") renderDrills(stage);
    else if (state.mode === "traps") renderTraps(stage);
    else if (state.mode === "upgrades") renderUpgrades(stage);
    else if (state.mode === "workouts") renderWorkouts(stage);
    else if (state.mode === "scanner") renderScanner(stage);
    else if (state.mode === "maps") renderMaps(stage);
    else if (state.mode === "notes") renderNotes(stage);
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

    $("#closeLightboxModal")?.addEventListener("click", closeLightbox);
    $("#lightboxModal")?.addEventListener("click", (e) => {
      if (e.target === $("#lightboxModal")) closeLightbox();
    });
    document.addEventListener("keydown", (e) => {
      if (e.key === "Escape") closeLightbox();
    });
    window.addEventListener("hashchange", () => {
      handleNotesHash();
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
        $$(".mode-tab").forEach((b) => b.classList.remove("active"));
        btn.classList.add("active");
        state.mode = btn.dataset.mode;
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
      render();
    });
    clearBtn.addEventListener("click", () => {
      searchInput.value = "";
      state.search = "";
      clearBtn.classList.add("hidden");
      state.fcIndex = 0;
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

    // Keyboard shortcuts for Flashcards
    document.addEventListener("keydown", (e) => {
      if (state.mode !== "flashcards") return;
      if (["INPUT", "TEXTAREA", "SELECT"].includes(document.activeElement.tagName)) return;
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
    });

    render();
  }

  window.initGeoApp = init;
})();
