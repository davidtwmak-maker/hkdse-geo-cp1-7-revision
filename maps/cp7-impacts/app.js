/* CP7 Global 5-Sphere Climate Change Impacts Map
   Layers: Atmospheric (NASA GISTEMP), Hydrological (NSIDC Arctic Sea Ice + Land Ice),
   Lithological (Northern Permafrost), Biological (Coral Reefs), Human (OWID CO2 + 10 Cases),
   plus toggleable Student Discovery Mode and Latitude vs Warming Profile. */

(function () {
  "use strict";

  const STORAGE_KEY = "nplc_hkdse_geo_cp1_7_v1";
  const BOUNDS = [[-62.0, -180.0], [81.0, 180.0]];

  const params = new URLSearchParams(window.location.search);
  if (params.get("embed") === "1") {
    document.body.classList.add("embed");
  }

  function readSavedTheme() {
    if (params.get("theme") === "dark" || params.get("theme") === "light") {
      return params.get("theme");
    }
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (raw) return JSON.parse(raw).theme || "light";
    } catch {}
    return "light";
  }

  let currentTheme = readSavedTheme();
  let basemapTile = null;
  let refTile = null;
  let probeData = null;
  let activeChart = "lat";
  let co2LayerRef = null;
  let hotspotsData = null;

  function applyTheme(theme) {
    currentTheme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", currentTheme);
    const icon = document.getElementById("themeIcon");
    if (icon) icon.innerHTML = currentTheme === "dark" ? "&#9728;" : "&#9790;";
    swapBasemap();
    if (probeData) renderGlobalChart(activeChart);
  }

  document.getElementById("themeToggle")?.addEventListener("click", () => {
    const next = currentTheme === "dark" ? "light" : "dark";
    applyTheme(next);
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      const obj = raw ? JSON.parse(raw) : {};
      obj.theme = next;
      localStorage.setItem(STORAGE_KEY, JSON.stringify(obj));
    } catch {}
  });

  window.addEventListener("storage", (e) => {
    if (e.key === STORAGE_KEY) applyTheme(readSavedTheme());
  });

  window.addEventListener("message", (e) => {
    if (e.data && e.data.type === "setTheme") {
      applyTheme(e.data.theme);
    }
  });

  // ----------------------------------------------------------------- Map Init
  const map = L.map("map", {
    center: [22.0, 10.0],
    zoom: 2,
    zoomSnap: 0.25,
    zoomDelta: 0.5,
    minZoom: 1.5,
    maxZoom: 7,
    worldCopyJump: false,
  });
  const isWide = window.innerWidth > 900;
  map.fitBounds([[-54, -172], [79, 178]], isWide ? { paddingTopLeft: [10, 10], paddingBottomRight: [275, 10] } : { padding: [8, 8] });

  map.createPane("co2Pane").style.zIndex = 225;
  map.createPane("atmPane").style.zIndex = 240;
  map.createPane("iceSeaPane").style.zIndex = 255;
  map.createPane("lithPane").style.zIndex = 310;
  map.createPane("iceLandPane").style.zIndex = 340;
  map.createPane("bioPane").style.zIndex = 380;
  map.createPane("guidePane").style.zIndex = 440;
  const refPane = map.createPane("refPane");
  refPane.style.zIndex = 485;
  refPane.style.pointerEvents = "none";

  const osmFallback = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    noWrap: true,
    maxZoom: 18,
  });

  function swapBasemap() {
    if (!map) return;
    if (basemapTile && map.hasLayer(basemapTile)) map.removeLayer(basemapTile);
    if (refTile && map.hasLayer(refTile)) map.removeLayer(refTile);
    const service = currentTheme === "dark" ? "World_Dark_Gray" : "World_Light_Gray";
    const baseUrl = `https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/${service}_Base/MapServer/tile/{z}/{y}/{x}`;
    const refUrl = `https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/${service}_Reference/MapServer/tile/{z}/{y}/{x}`;
    let fails = 0;
    basemapTile = L.tileLayer(baseUrl, {
      attribution: "Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ",
      noWrap: true,
      bounds: [[-85.0511, -180], [85.0511, 180]],
      maxZoom: 16,
    });
    refTile = L.tileLayer(refUrl, {
      pane: "refPane",
      noWrap: true,
      bounds: [[-85.0511, -180], [85.0511, 180]],
      maxZoom: 16,
      opacity: 0.72,
    });
    basemapTile.on("tileerror", () => {
      if (++fails >= 4 && map.hasLayer(basemapTile)) {
        map.removeLayer(basemapTile);
        if (map.hasLayer(refTile)) map.removeLayer(refTile);
        osmFallback.addTo(map);
      }
    });
    basemapTile.addTo(map);
    refTile.addTo(map);
  }

  applyTheme(currentTheme);

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, (c) => (
      { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]
    ));
  }

  // ----------------------------------------------------------- Raster Overlays
  const initOp = 0.72;
  const atmOverlay = L.imageOverlay("data/gistemp_warming.png", BOUNDS, {
    opacity: initOp,
    pane: "atmPane",
    interactive: false,
  }).addTo(map);

  const seaIceOverlay = L.imageOverlay("data/arctic_sea_ice.png", BOUNDS, {
    opacity: Math.min(1, initOp + 0.16),
    pane: "iceSeaPane",
    interactive: false,
  }).addTo(map);

  // Vector Layer Groups
  const gLandIce = L.layerGroup().addTo(map);
  const gPermafrost = L.layerGroup().addTo(map);
  const gCoral = L.layerGroup().addTo(map);
  const gCo2 = L.layerGroup(); // toggled on via Human lens or checkbox
  const gHotspots = L.layerGroup().addTo(map);
  const gLatGuide = L.layerGroup().addTo(map);

  // --------------------------------------------------- Student Discovery State
  let discoveryMode = false;
  let missionIdx = 0;
  const discoveredIds = new Set();
  const MISSIONS = [
    { id: "siberia", spheres: "Atmospheric + Lithological", text: "Find the Eurasian Arctic region where >+3 °C warming thaws continuous permafrost, releasing CH₄ and buckling roads & pipelines." },
    { id: "greenland", spheres: "Atmospheric + Hydrological", text: "Find the massive Northern Hemisphere LAND-based ice sheet whose meltwater directly raises global sea level (unlike floating sea ice)." },
    { id: "gbr", spheres: "Atmospheric + Biological", text: "Find the world's largest coral reef system where marine heatwaves drive mass coral bleaching and acidification slows reef growth." },
    { id: "himalayas_ganges", spheres: "Hydrological + Lithological + Human", text: "Find the Asian mountain-to-delta system linking glacier melt, monsoonal flooding, soil salinisation & <1 t/capita CO₂ vulnerability." },
    { id: "tuvalu", spheres: "Hydrological + Biological + Human", text: "Find the low-lying Pacific coral atoll nation (<4 m) facing saltwater-lens contamination & possible relocation despite tiny emissions." },
    { id: "canada_prairies", spheres: "Atmospheric + Biological + Human", text: "Find the high-latitude farming belt often called a short-term 'climate winner' — yet still limited by thin boreal soils & heat extremes." },
  ];

  function buildHotspotPopup(p) {
    const badges = (p.spheres || []).map((s) => {
      const cls = {
        Atmospheric: "atm", Hydrological: "hyd", Lithological: "lit", Biological: "bio", Human: "hum",
      }[s] || "hum";
      return `<span class="sph-pill ${cls}">${esc(s)}</span>`;
    }).join("");
    return `
      <div class="sphere-badges">${badges}</div>
      <h3 class="pop-title">${esc(p.name)}</h3>
      <div class="pop-spheres">
        <div class="pop-sphere-row sph-atm"><b>Atmospheric</b>${esc(p.atmosphere)}</div>
        <div class="pop-sphere-row sph-hyd"><b>Hydrological</b>${esc(p.hydrology)}</div>
        <div class="pop-sphere-row sph-lit"><b>Lithological</b>${esc(p.lithology)}</div>
        <div class="pop-sphere-row sph-bio"><b>Biological</b>${esc(p.biology)}</div>
        <div class="pop-sphere-row sph-hum"><b>Human</b>${esc(p.human)}</div>
        <div class="pop-sphere-row"><b>HKDSE Watch-out</b>${esc(p.trap)}</div>
      </div>
    `;
  }

  function renderHotspots() {
    if (!hotspotsData) return;
    gHotspots.clearLayers();
    L.geoJSON(hotspotsData, {
      pointToLayer: (ft, latlng) => {
        const id = ft.properties.id;
        const found = discoveredIds.has(id);
        if (discoveryMode && !found) {
          return L.marker(latlng, {
            icon: L.divIcon({
              className: "discovery-pin-icon",
              html: `<div style="width:24px;height:24px;border-radius:50%;background:#b45309;color:#fff;border:2px solid #fff;font-size:12px;font-weight:900;display:flex;align-items:center;justify-content:center;box-shadow:0 2px 6px rgba(0,0,0,.45)">?</div>`,
              iconSize: [24, 24],
              iconAnchor: [12, 12],
            }),
          });
        }
        return L.circleMarker(latlng, {
          radius: 7.5,
          color: "#ffffff",
          weight: 2,
          fillColor: found ? "#15803d" : "#7c3aed",
          fillOpacity: 0.96,
        });
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        const popupHtml = buildHotspotPopup(p);
        if (discoveryMode && !discoveredIds.has(p.id)) {
          layer.bindTooltip("Mystery hotspot — click to test Mission match", { direction: "top", offset: [0, -8] });
          layer.on("click", () => handleDiscoveryClick(p, layer, popupHtml));
        } else {
          layer.bindTooltip(`${esc(p.name)} (${(p.spheres || []).join(" · ")})`, { direction: "top", offset: [0, -6] });
          layer.bindPopup(popupHtml, {
            maxWidth: 350,
            maxHeight: 330,
            autoPan: true,
            autoPanPaddingTopLeft: L.point(20, 24),
            autoPanPaddingBottomRight: L.point(292, 24),
          });
        }
      },
    }).addTo(gHotspots);
  }

  function updateDiscoveryUI(feedbackHtml = "", feedbackType = "") {
    const card = document.getElementById("discoveryCard");
    const btn = document.getElementById("discoveryBtn");
    btn.classList.toggle("active", discoveryMode);
    btn.setAttribute("aria-pressed", String(discoveryMode));
    btn.innerHTML = discoveryMode ? "&#128269; Student Discovery Mode: ON" : "&#128269; Student Discovery Mode: OFF";
    card.hidden = !discoveryMode;
    if (!discoveryMode) return;

    const m = MISSIONS[missionIdx % MISSIONS.length];
    document.getElementById("discoveryPrompt").innerHTML =
      `<strong>Mission ${missionIdx + 1} of ${MISSIONS.length} [${esc(m.spheres)}]:</strong> ${esc(m.text)}`;
    document.getElementById("discoveryScore").textContent = `${discoveredIds.size} / ${MISSIONS.length} Discovered`;
    const fb = document.getElementById("discoveryFeedback");
    fb.className = "discovery-feedback" + (feedbackType ? ` ${feedbackType}` : "");
    fb.innerHTML = feedbackHtml;
  }

  function handleDiscoveryClick(p, layer, popupHtml) {
    const m = MISSIONS[missionIdx % MISSIONS.length];
    if (p.id === m.id) {
      discoveredIds.add(p.id);
      renderHotspots();
      updateDiscoveryUI(`Correct! Unlocked <strong>${esc(p.name)}</strong> — explore its 5-sphere cascade in the popup.`, "ok");
      L.popup({
        maxWidth: 350,
        maxHeight: 330,
        autoPan: true,
        autoPanPaddingTopLeft: L.point(20, 24),
        autoPanPaddingBottomRight: L.point(292, 24),
      }).setLatLng([layer.getLatLng().lat, layer.getLatLng().lng]).setContent(popupHtml).openOn(map);
    } else {
      updateDiscoveryUI(`That's <strong>${esc(p.name)}</strong> — check the spheres and try another mystery pin for Mission ${missionIdx + 1}.`, "warn");
    }
  }

  document.getElementById("discoveryBtn").addEventListener("click", () => {
    discoveryMode = !discoveryMode;
    if (discoveryMode) {
      document.getElementById("ly-hotspots").checked = true;
      syncLayersFromCheckboxes();
    }
    updateDiscoveryUI();
    renderHotspots();
  });

  document.getElementById("discoveryNext").addEventListener("click", () => {
    missionIdx = (missionIdx + 1) % MISSIONS.length;
    updateDiscoveryUI();
  });

  // ------------------------------------------------------------- CO2 Coloring
  function co2Color(val, metric) {
    if (val == null) return "#94a3b8";
    if (metric === "cum_gt") {
      if (val > 100) return "#4c1d95";
      if (val > 25) return "#7c3aed";
      if (val > 5) return "#a855f7";
      if (val > 1) return "#d8b4fe";
      return "#f3e8ff";
    }
    // Per capita (t/person)
    if (val >= 14) return "#4c1d95";
    if (val >= 8) return "#7c3aed";
    if (val >= 4) return "#a855f7";
    if (val >= 1.5) return "#d8b4fe";
    return "#f3e8ff";
  }

  function styleCo2Layer() {
    if (!co2LayerRef) return;
    const metric = document.getElementById("co2Metric").value;
    co2LayerRef.eachLayer((layer) => {
      const p = layer.feature.properties;
      const val = p[metric];
      layer.setStyle({
        color: "#64748b",
        weight: 0.7,
        fillColor: co2Color(val, metric),
        fillOpacity: val == null ? 0.15 : 0.68,
      });
    });
  }

  // -------------------------------------------------------- Load Vector Layers
  async function loadAllLayers() {
    const [landIce, permafrost, coral, co2, hotspots, probe] = await Promise.all([
      fetch("data/land_ice.geojson").then((r) => r.json()),
      fetch("data/permafrost_nh.geojson").then((r) => r.json()),
      fetch("data/coral_reefs.geojson").then((r) => r.json()),
      fetch("data/countries_co2.geojson").then((r) => r.json()),
      fetch("data/cp7_hotspots.geojson").then((r) => r.json()),
      fetch("data/cp7_global_probe.json").then((r) => r.json()),
    ]);

    // 1. Land Ice
    L.geoJSON(landIce, {
      pane: "iceLandPane",
      style: {
        color: "#0369a1",
        weight: 1.0,
        fillColor: "#bae6fd",
        fillOpacity: 0.78,
      },
      onEachFeature: (ft, layer) => {
        layer.bindTooltip(`${esc(ft.properties.region)} (Land Ice — raises sea level when melting)`, { sticky: true });
      },
    }).addTo(gLandIce);

    // 2. Permafrost
    L.geoJSON(permafrost, {
      pane: "lithPane",
      style: (ft) => ({
        color: ft.properties.level === 1 ? "#92400e" : "#d97706",
        weight: 0.9,
        fillColor: ft.properties.level === 1 ? "#b45309" : "#f59e0b",
        fillOpacity: ft.properties.level === 1 ? 0.50 : 0.34,
      }),
      onEachFeature: (ft, layer) => {
        layer.bindTooltip(`${esc(ft.properties.zone)} — Lithological thaw causes ground subsidence & CH₄ release`, { sticky: true });
      },
    }).addTo(gPermafrost);

    // 3. Coral Reefs
    L.geoJSON(coral, {
      pane: "bioPane",
      pointToLayer: (ft, latlng) => {
        const sites = ft.properties.sites || 1;
        return L.circleMarker(latlng, {
          radius: Math.min(6.2, 2.8 + Math.log10(sites + 1) * 1.1),
          color: "#ffffff",
          weight: 1.2,
          fillColor: "#15803d",
          fillOpacity: 0.88,
        });
      },
      style: {
        color: "#15803d",
        weight: 1.2,
        fillColor: "#22c55e",
        fillOpacity: 0.7,
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        layer.bindTooltip(`${esc(p.basin)} — Coral bleaching & ocean acidification hotspot`, { sticky: true });
      },
    }).addTo(gCoral);

    // 4. Country CO2 Choropleth
    co2LayerRef = L.geoJSON(co2, {
      pane: "co2Pane",
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        const pc = p.co2_pc != null ? `${p.co2_pc} t/person` : "No data";
        const cum = p.cum_gt != null ? `${p.cum_gt} Gt` : "No data";
        const tot = p.co2_mt != null ? `${p.co2_mt} Mt/yr` : "No data";
        layer.bindPopup(
          `<span class="pop-tag">OWID CO₂ Emissions (${p.year || "Latest"})</span>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <div class="pop-kv">
             <div><b>Per Capita CO₂:</b> ${pc}</div>
             <div><b>Annual Total CO₂:</b> ${tot}</div>
             <div><b>Cumulative Historical CO₂:</b> ${cum}</div>
           </div>`
        );
      },
    }).addTo(gCo2);
    styleCo2Layer();

    // 5. Hotspots & Probe
    hotspotsData = hotspots;
    renderHotspots();
    probeData = probe;
    renderGlobalChart(activeChart);
  }

  // ------------------------------------------------------------- Layer Toggles
  function syncLayersFromCheckboxes() {
    const toggle = (id, layer) => {
      const checked = document.getElementById(id).checked;
      if (checked && !map.hasLayer(layer)) map.addLayer(layer);
      if (!checked && map.hasLayer(layer)) map.removeLayer(layer);
    };
    toggle("ly-atm", atmOverlay);
    toggle("ly-ice-sea", seaIceOverlay);
    toggle("ly-ice-land", gLandIce);
    toggle("ly-permafrost", gPermafrost);
    toggle("ly-coral", gCoral);
    toggle("ly-co2", gCo2);
    toggle("ly-hotspots", gHotspots);
  }

  ["ly-atm", "ly-ice-sea", "ly-ice-land", "ly-permafrost", "ly-coral", "ly-co2", "ly-hotspots"].forEach((id) => {
    document.getElementById(id).addEventListener("change", () => {
      syncLayersFromCheckboxes();
      document.querySelectorAll(".lens-bar [data-lens]").forEach((b) => b.classList.remove("active"));
    });
  });

  document.getElementById("co2Metric").addEventListener("change", () => {
    styleCo2Layer();
    if (!document.getElementById("ly-co2").checked) {
      document.getElementById("ly-co2").checked = true;
      syncLayersFromCheckboxes();
    }
  });

  const opacitySlider = document.getElementById("rasterOpacity");
  const opacityVal = document.getElementById("opacityVal");
  opacitySlider.addEventListener("input", () => {
    const v = Number(opacitySlider.value) / 100;
    opacityVal.textContent = `${opacitySlider.value}%`;
    atmOverlay.setOpacity(v);
    seaIceOverlay.setOpacity(Math.min(1, v + 0.14));
  });

  // Guided 5-Sphere Lenses
  const LENS_CONFIG = {
    all: { atm: true, iceSea: true, iceLand: true, pf: true, coral: true, co2: false, hotspots: true },
    atm: { atm: true, iceSea: false, iceLand: false, pf: false, coral: false, co2: false, hotspots: true },
    hyd: { atm: false, iceSea: true, iceLand: true, pf: false, coral: false, co2: false, hotspots: true },
    lit: { atm: false, iceSea: false, iceLand: false, pf: true, coral: false, co2: false, hotspots: true },
    bio: { atm: false, iceSea: false, iceLand: false, pf: false, coral: true, co2: false, hotspots: true },
    hum: { atm: false, iceSea: false, iceLand: false, pf: false, coral: false, co2: true, hotspots: true },
  };

  document.querySelectorAll(".lens-bar [data-lens]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cfg = LENS_CONFIG[btn.dataset.lens];
      if (!cfg) return;
      document.querySelectorAll(".lens-bar [data-lens]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("ly-atm").checked = cfg.atm;
      document.getElementById("ly-ice-sea").checked = cfg.iceSea;
      document.getElementById("ly-ice-land").checked = cfg.iceLand;
      document.getElementById("ly-permafrost").checked = cfg.pf;
      document.getElementById("ly-coral").checked = cfg.coral;
      document.getElementById("ly-co2").checked = cfg.co2;
      document.getElementById("ly-hotspots").checked = cfg.hotspots;
      syncLayersFromCheckboxes();
    });
  });

  // ------------------------------------------------------------- Cursor Probe
  function updateProbe(latlng) {
    const coordsEl = document.getElementById("probeCoords");
    const anomEl = document.getElementById("probeAnom");
    const beltEl = document.getElementById("probeBelt");
    const sigEl = document.getElementById("probeSignal");
    const ns = latlng.lat >= 0 ? "N" : "S";
    const ew = latlng.lng >= 0 ? "E" : "W";
    coordsEl.textContent = `${Math.abs(latlng.lat).toFixed(1)}°${ns}, ${Math.abs(latlng.lng).toFixed(1)}°${ew}`;
    if (!probeData) return;

    const [west, south, east, north] = probeData.bounds;
    if (latlng.lng < west || latlng.lng > east || latlng.lat < south || latlng.lat > north) {
      anomEl.textContent = "—";
      beltEl.textContent = "Polar cap";
      sigEl.textContent = "Move inside mapped bounds (-62°S to 81°N)";
      return;
    }
    const c = Math.min(probeData.cols - 1, Math.max(0, Math.floor((latlng.lng - west) / probeData.step)));
    const r = Math.min(probeData.rows - 1, Math.max(0, Math.floor((north - latlng.lat) / probeData.step)));
    const val = probeData.anom[r * probeData.cols + c];

    anomEl.textContent = val != null ? `${val >= 0 ? "+" : ""}${val.toFixed(2)} °C` : "No station data";
    const absLat = Math.abs(latlng.lat);
    beltEl.textContent = latlng.lat >= 60 ? "High Arctic" : absLat >= 35 ? "Mid-Latitudes" : "Tropics / Subtropics";
    sigEl.textContent = latlng.lat >= 60
      ? "Arctic amplification: Ice–albedo & permafrost thaw"
      : absLat <= 25
      ? "Marine heatwaves, coral stress & subtropical heat/Ep"
      : "Mid-latitude heatwaves, drought & mountain melt";
  }

  map.on("mousemove", (e) => updateProbe(e.latlng));
  map.on("click", (e) => updateProbe(e.latlng));

  // ----------------------------------------------------------- Interactive SVG
  function renderGlobalChart(kind) {
    activeChart = kind;
    const wrap = document.getElementById("globalChart");
    const readout = document.getElementById("chartReadout");
    if (!wrap || !probeData) return;

    const isDark = currentTheme === "dark";
    const ink = isDark ? "#c0ccde" : "#42526b";
    const grid = isDark ? "#2a3952" : "#e2e8f0";
    const lineCol = isDark ? "#f97316" : "#dc2626";

    const W = 720, H = 245;
    const m = { t: 20, r: 24, b: 36, l: 50 };
    const pw = W - m.l - m.r;
    const ph = H - m.t - m.b;

    gLatGuide.clearLayers();

    if (kind === "lat") {
      document.getElementById("chartTitle").textContent = "Latitude vs. NASA GISTEMP Warming Anomaly (60°S → 80°N)";
      const pts = probeData.lat_profile;
      const minX = -60, maxX = 80;
      const minY = -0.2, maxY = 4.0;
      const xScale = (la) => m.l + ((la - minX) / (maxX - minX)) * pw;
      const yScale = (a) => m.t + ph - ((a - minY) / (maxY - minY)) * ph;

      let yTicks = "";
      [0, 1, 2, 3, 4].forEach((v) => {
        const y = yScale(v);
        yTicks += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="${grid}" stroke-dasharray="${v === 0 ? "2 2" : "3 3"}"/>`;
        yTicks += `<text x="${m.l - 6}" y="${y + 4}" text-anchor="end" fill="${ink}" font-size="11">+${v}°C</text>`;
      });
      let xTicks = "";
      [-60, -30, 0, 30, 60, 75].forEach((la) => {
        xTicks += `<text x="${xScale(la)}" y="${H - 12}" text-anchor="middle" fill="${ink}" font-size="11">${la === 0 ? "0° Eq" : (la > 0 ? `${la}°N` : `${Math.abs(la)}°S`)}</text>`;
      });

      const areaPts = [
        `${xScale(pts[0].lat).toFixed(1)},${yScale(0).toFixed(1)}`,
        ...pts.map((d) => `${xScale(d.lat).toFixed(1)},${yScale(d.anom).toFixed(1)}`),
        `${xScale(pts[pts.length - 1].lat).toFixed(1)},${yScale(0).toFixed(1)}`,
      ].join(" ");
      const linePts = pts.map((d) => `${xScale(d.lat).toFixed(1)},${yScale(d.anom).toFixed(1)}`).join(" ");

      wrap.innerHTML = `
        <svg id="gSvg" viewBox="0 0 ${W} ${H}" width="100%" style="max-width:760px;display:block">
          ${yTicks}
          <polygon points="${areaPts}" fill="${lineCol}" opacity="0.18"/>
          <polyline fill="none" stroke="${lineCol}" stroke-width="2.8" points="${linePts}"/>
          <line id="gHover" x1="${m.l}" y1="${m.t}" x2="${m.l}" y2="${m.t + ph}" stroke="#0284c7" stroke-width="1.8" stroke-dasharray="4 3" opacity="0"/>
          <text x="${xScale(71)}" y="${yScale(3.3)}" text-anchor="end" fill="${lineCol}" font-size="11" font-weight="700">Arctic Amplification (>2.7°C)</text>
          ${xTicks}
          <rect id="gOver" x="${m.l}" y="${m.t}" width="${pw}" height="${ph}" fill="transparent" style="cursor:crosshair"/>
        </svg>
      `;

      const over = document.getElementById("gOver");
      const hLine = document.getElementById("gHover");
      over.addEventListener("mousemove", (e) => {
        const rect = document.getElementById("gSvg").getBoundingClientRect();
        const sx = Math.max(m.l, Math.min(W - m.r, ((e.clientX - rect.left) / rect.width) * W));
        const laApprox = minX + ((sx - m.l) / pw) * (maxX - minX);
        let best = pts[0], bd = Infinity;
        for (const p of pts) { const d = Math.abs(p.lat - laApprox); if (d < bd) { bd = d; best = p; } }
        hLine.setAttribute("x1", xScale(best.lat));
        hLine.setAttribute("x2", xScale(best.lat));
        hLine.setAttribute("opacity", "1");
        readout.innerHTML = `<span><strong>Latitude ${best.lat >= 0 ? best.lat + "°N" : Math.abs(best.lat) + "°S"}</strong></span><span>Zonal 10-yr Anomaly: <strong>+${best.anom.toFixed(2)} °C</strong></span><span>Arctic Sea Ice 1979→2025: <strong>${probeData.sea_ice.area_1979_mkm2} → ${probeData.sea_ice.area_2025_mkm2} M km² (−${probeData.sea_ice.pct_loss}%)</strong></span>`;
        gLatGuide.clearLayers();
        L.polyline([[best.lat, -180], [best.lat, 180]], {
          pane: "guidePane", color: "#0284c7", weight: 2, dashArray: "6 5", interactive: false,
        }).addTo(gLatGuide);
      });
      over.addEventListener("mouseleave", () => {
        hLine.setAttribute("opacity", "0");
        gLatGuide.clearLayers();
      });
    } else {
      document.getElementById("chartTitle").textContent = "Global Mean Temperature Anomaly (1880–Present, NASA GISTEMP v4)";
      const pts = probeData.annual_ts;
      const minX = pts[0].year, maxX = pts[pts.length - 1].year;
      const minY = -0.6, maxY = 1.6;
      const xScale = (yr) => m.l + ((yr - minX) / (maxX - minX)) * pw;
      const yScale = (a) => m.t + ph - ((a - minY) / (maxY - minY)) * ph;

      let yTicks = "";
      [-0.4, 0, 0.5, 1.0, 1.5].forEach((v) => {
        const y = yScale(v);
        yTicks += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="${grid}" stroke-dasharray="${v === 0 ? "2 2" : "3 3"}"/>`;
        yTicks += `<text x="${m.l - 6}" y="${y + 4}" text-anchor="end" fill="${ink}" font-size="11">${v >= 0 ? "+" : ""}${v.toFixed(1)}°C</text>`;
      });
      let xTicks = "";
      [1880, 1920, 1960, 2000, 2025].forEach((yr) => {
        xTicks += `<text x="${xScale(yr)}" y="${H - 12}" text-anchor="middle" fill="${ink}" font-size="11">${yr}</text>`;
      });
      const linePts = pts.map((d) => `${xScale(d.year).toFixed(1)},${yScale(d.anom).toFixed(1)}`).join(" ");
      wrap.innerHTML = `
        <svg id="gSvg" viewBox="0 0 ${W} ${H}" width="100%" style="max-width:760px;display:block">
          ${yTicks}
          <polyline fill="none" stroke="${lineCol}" stroke-width="2.8" points="${linePts}"/>
          ${xTicks}
        </svg>
      `;
      const last = pts[pts.length - 1];
      readout.innerHTML = `<span><strong>Latest Complete Year (${last.year}): +${last.anom.toFixed(2)} °C</strong> vs 1951–1980 baseline</span><span>Sep Arctic Sea Ice Loss: <strong>${probeData.sea_ice.area_1979_mkm2} → ${probeData.sea_ice.area_2025_mkm2} M km² (−${probeData.sea_ice.pct_loss}%)</strong></span>`;
    }
  }

  document.querySelectorAll("[data-chart]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-chart]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderGlobalChart(btn.dataset.chart);
    });
  });

  loadAllLayers().catch((err) => console.error("Failed loading CP7 Global layers:", err));
})();
