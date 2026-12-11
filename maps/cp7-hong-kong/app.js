/* CP7 Hong Kong Local 5-Sphere Climate Change Impacts Map
   Layers: Atmospheric (HKO Urban vs Rural UHI), Hydrological (<5m DTM + 267 DSD Flood Sites),
   Lithological (CEDD/LandsD Landslide Susceptibility + Slope Failures), Biological (Corals & Mangroves),
   Human (Coastal Adaptation & Climate Action Plan 2050), plus Student Discovery Mode. */

(function () {
  "use strict";

  const STORAGE_KEY = "nplc_hkdse_geo_cp1_7_v1";
  const BOUNDS = [[22.138033, 113.825288], [22.571658, 114.442613]];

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
  let stationsData = null;
  let sphereSitesData = null;

  function applyTheme(theme) {
    currentTheme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", currentTheme);
    const icon = document.getElementById("themeIcon");
    if (icon) icon.innerHTML = currentTheme === "dark" ? "&#9728;" : "&#9790;";
    swapBasemap();
    if (probeData) renderHkChart();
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
    center: [22.36, 114.14],
    zoom: 11,
    zoomSnap: 0.25,
    zoomDelta: 0.5,
    minZoom: 10,
    maxZoom: 16,
    maxBounds: L.latLngBounds(BOUNDS).pad(0.85),
  });
  const isWide = window.innerWidth > 900;
  map.fitBounds(BOUNDS, isWide ? { paddingTopLeft: [14, 10], paddingBottomRight: [240, 10] } : { padding: [10, 10] });

  map.createPane("lowlandPane").style.zIndex = 240;
  map.createPane("lsPane").style.zIndex = 255;
  map.createPane("floodPane").style.zIndex = 360;
  const refPane = map.createPane("refPane");
  refPane.style.zIndex = 470;
  refPane.style.pointerEvents = "none";

  const osmFallback = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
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
      attribution: "Tiles &copy; Esri &mdash; HKSAR Gov't open data via NPLGIS",
      maxZoom: 16,
    });
    refTile = L.tileLayer(refUrl, {
      pane: "refPane",
      maxZoom: 16,
      opacity: 0.78,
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
  const initOp = 0.76;
  const lowOverlay = L.imageOverlay("data/hk_lowland_under5m.png", BOUNDS, {
    opacity: initOp,
    pane: "lowlandPane",
    interactive: false,
  }).addTo(map);

  const lsOverlay = L.imageOverlay("data/hk_landslide_surface.png", BOUNDS, {
    opacity: initOp,
    pane: "lsPane",
    interactive: false,
  }).addTo(map);

  const gAtm = L.layerGroup().addTo(map);
  const gFloods = L.layerGroup().addTo(map);
  const gLitPts = L.layerGroup().addTo(map);
  const gBio = L.layerGroup().addTo(map);
  const gHum = L.layerGroup().addTo(map);

  // --------------------------------------------------- Student Discovery State
  let discoveryMode = false;
  let missionIdx = 0;
  const discoveredNames = new Set();
  const HK_MISSIONS = [
    { target: "Ta Kwu Ling (Rural NT North)", spheres: "Atmospheric (UHI Check)", text: "Find the rural northern NT station (+0.10 °C/decade) used to separate global warming from Hong Kong's local Urban Heat Island." },
    { target: "Tai O Stilt Village (Lantau)", spheres: "Hydrological + Human", text: "Find the <5 m Lantau coastal village adapting to stronger typhoon storm surges with riverwalls, barriers & early warning." },
    { target: "Yiu Hing Road (Shau Kei Wan)", spheres: "Atmospheric + Lithological", text: "Find the eastern HK Island slope hit by an extreme 158 mm/hr Black Rainstorm landslide in 2023." },
    { target: "Hoi Ha Wan Marine Park", spheres: "Biological", text: "Find the Sai Kung marine park where summer marine heatwaves bleach corals and extreme rain runoff stresses reef communities." },
    { target: "Black Point Power Station (Tuen Mun)", spheres: "Human Mitigation (2050)", text: "Find a HK Climate Action Plan 2050 mitigation hub illustrating coal-to-gas transition & local land limits on utility solar." },
  ];

  const MISSION_TARGETS = new Set(HK_MISSIONS.map((m) => m.target));

  function makePin(latlng, name, color, radius = 7) {
    if (discoveryMode && MISSION_TARGETS.has(name) && !discoveredNames.has(name)) {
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
      radius,
      color: "#ffffff",
      weight: 2,
      fillColor: discoveredNames.has(name) ? "#15803d" : color,
      fillOpacity: 0.95,
    });
  }

  function wirePinInteractions(layer, name, labelText, popupHtml) {
    if (discoveryMode && MISSION_TARGETS.has(name) && !discoveredNames.has(name)) {
      layer.bindTooltip("Mystery HK site — click to test Mission match", { direction: "top", offset: [0, -8] });
      layer.on("click", () => handleDiscoveryClick(name, layer.getLatLng(), popupHtml));
    } else {
      layer.bindTooltip(labelText, { direction: "top", offset: [0, -6] });
      layer.bindPopup(popupHtml, {
        maxWidth: 340,
        maxHeight: 320,
        autoPanPaddingTopLeft: L.point(20, 24),
        autoPanPaddingBottomRight: L.point(292, 24),
      });
    }
  }

  function renderPointLayers() {
    if (!stationsData || !sphereSitesData) return;
    gAtm.clearLayers();
    gLitPts.clearLayers();
    gBio.clearLayers();
    gHum.clearLayers();

    // HKO Stations
    L.geoJSON(stationsData, {
      pointToLayer: (ft, latlng) => {
        const p = ft.properties;
        const isRural = p.kind.includes("Rural") || p.kind.includes("Offshore") || p.kind.includes("Maritime");
        return makePin(latlng, p.name, isRural ? "#2563eb" : "#dc2626", 7);
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        const popupHtml =
          `<div class="sphere-badges"><span class="sph-pill atm">Atmospheric · HKO</span></div>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <div class="pop-kv">
             <div><b>Station Role:</b> ${esc(p.kind)}</div>
             <div><b>Observed Trend:</b> ${esc(p.rate_decade)}</div>
           </div>
           <p class="pop-body" style="margin-top:6px">${esc(p.summary)}</p>`;
        wirePinInteractions(layer, p.name, `${esc(p.name)} (${esc(p.rate_decade)})`, popupHtml);
      },
    }).addTo(gAtm);

    // Sphere Sites (Lithological, Biological, Human)
    const sphereMeta = {
      Lithological: { group: gLitPts, color: "#b45309", cls: "lit" },
      Biological:   { group: gBio,    color: "#15803d", cls: "bio" },
      Human:        { group: gHum,    color: "#7c3aed", cls: "hum" },
    };
    L.geoJSON(sphereSitesData, {
      pointToLayer: (ft, latlng) => {
        const meta = sphereMeta[ft.properties.sphere] || sphereMeta.Human;
        return makePin(latlng, ft.properties.name, meta.color, 7);
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        const meta = sphereMeta[p.sphere] || sphereMeta.Human;
        const popupHtml =
          `<div class="sphere-badges"><span class="sph-pill ${meta.cls}">${esc(p.sphere)} · ${esc(p.kind)}</span></div>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <p class="pop-body">${esc(p.summary)}</p>`;
        wirePinInteractions(layer, p.name, `${esc(p.name)} (${esc(p.sphere)})`, popupHtml);
        meta.group.addLayer(layer);
      },
    });
  }

  function updateDiscoveryUI(feedbackHtml = "", feedbackType = "") {
    const card = document.getElementById("discoveryCard");
    const btn = document.getElementById("discoveryBtn");
    btn.classList.toggle("active", discoveryMode);
    btn.setAttribute("aria-pressed", String(discoveryMode));
    btn.innerHTML = discoveryMode ? "&#128269; Student Discovery Mode: ON" : "&#128269; Student Discovery Mode: OFF";
    card.hidden = !discoveryMode;
    if (!discoveryMode) return;

    const m = HK_MISSIONS[missionIdx % HK_MISSIONS.length];
    document.getElementById("discoveryPrompt").innerHTML =
      `<strong>HK Mission ${missionIdx + 1} of ${HK_MISSIONS.length} [${esc(m.spheres)}]:</strong> ${esc(m.text)}`;
    document.getElementById("discoveryScore").textContent = `${discoveredNames.size} / ${HK_MISSIONS.length} Discovered`;
    const fb = document.getElementById("discoveryFeedback");
    fb.className = "discovery-feedback" + (feedbackType ? ` ${feedbackType}` : "");
    fb.innerHTML = feedbackHtml;
  }

  function handleDiscoveryClick(name, latlng, popupHtml) {
    const m = HK_MISSIONS[missionIdx % HK_MISSIONS.length];
    if (name === m.target) {
      discoveredNames.add(name);
      renderPointLayers();
      updateDiscoveryUI(`Correct! Unlocked <strong>${esc(name)}</strong> — inspect its details in the popup.`, "ok");
      L.popup({
        maxWidth: 340,
        maxHeight: 320,
        autoPanPaddingTopLeft: L.point(20, 24),
        autoPanPaddingBottomRight: L.point(292, 24),
      }).setLatLng(latlng).setContent(popupHtml).openOn(map);
    } else {
      updateDiscoveryUI(`That's <strong>${esc(name)}</strong> — look for the matching clue in HK Mission ${missionIdx + 1}.`, "warn");
    }
  }

  document.getElementById("discoveryBtn").addEventListener("click", () => {
    discoveryMode = !discoveryMode;
    if (discoveryMode) {
      ["ly-atm", "ly-lit-pts", "ly-bio", "ly-hum"].forEach((id) => {
        document.getElementById(id).checked = true;
      });
      syncLayersFromCheckboxes();
    }
    updateDiscoveryUI();
    renderPointLayers();
  });

  document.getElementById("discoveryNext").addEventListener("click", () => {
    missionIdx = (missionIdx + 1) % HK_MISSIONS.length;
    updateDiscoveryUI();
  });

  // -------------------------------------------------------- Load Vector Layers
  async function loadAllLayers() {
    const [floods, stations, sphereSites, probe] = await Promise.all([
      fetch("data/hk_flood_sites.geojson").then((r) => r.json()),
      fetch("data/hk_climate_stations.geojson").then((r) => r.json()),
      fetch("data/hk_sphere_sites.geojson").then((r) => r.json()),
      fetch("data/hk_probe.json").then((r) => r.json()),
    ]);

    // 267 DSD Flood Sites (Hydrological)
    L.geoJSON(floods, {
      pane: "floodPane",
      pointToLayer: (ft, latlng) => {
        const isSurge = ft.properties.dominant_hazard === "storm_surge";
        return L.circleMarker(latlng, {
          radius: isSurge ? 4.8 : 3.4,
          color: "#ffffff",
          weight: 0.9,
          fillColor: isSurge ? "#0369a1" : "#38bdf8",
          fillOpacity: isSurge ? 0.92 : 0.72,
        });
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        const isSurge = p.dominant_hazard === "storm_surge";
        layer.bindTooltip(`${esc(p.title)} (${isSurge ? "Storm surge" : "Flash flood"})`, { direction: "top" });
        layer.bindPopup(
          `<div class="sphere-badges"><span class="sph-pill hyd">${isSurge ? "Hydrological · Storm Surge Dominated" : "Hydrological · Flash Flood Dominated"}</span></div>
           <h3 class="pop-title">${esc(p.title)}</h3>
           <div class="pop-kv">
             <div><b>Mechanism:</b> ${esc(p.mechanism)}</div>
             <div><b>Elevation:</b> ${p.elevation_m != null ? p.elevation_m + " m" : "—"} · <b>Distance to sea:</b> ${p.d_coast_km != null ? p.d_coast_km + " km" : "—"}</div>
             <div><b>Max Gauge Daily Rain:</b> ${p.max_daily_mm != null ? p.max_daily_mm + " mm" : "—"} · <b>Wave Hmax:</b> ${p.max_wave_m != null ? p.max_wave_m + " m" : "—"}</div>
             ${p.cedd_coastal ? `<div><b>CEDD Coastal Hazard Area:</b> ${esc(p.cedd_coastal)}</div>` : ""}
           </div>`,
          {
            maxWidth: 340,
            maxHeight: 320,
            autoPanPaddingTopLeft: L.point(20, 24),
            autoPanPaddingBottomRight: L.point(292, 24),
          }
        );
      },
    }).addTo(gFloods);

    stationsData = stations;
    sphereSitesData = sphereSites;
    renderPointLayers();
    probeData = probe;
    renderHkChart();
  }

  // ------------------------------------------------------------- Layer Toggles
  function syncLayersFromCheckboxes() {
    const toggle = (id, layer) => {
      const checked = document.getElementById(id).checked;
      if (checked && !map.hasLayer(layer)) map.addLayer(layer);
      if (!checked && map.hasLayer(layer)) map.removeLayer(layer);
    };
    toggle("ly-atm", gAtm);
    toggle("ly-lowland", lowOverlay);
    toggle("ly-floods", gFloods);
    toggle("ly-landslide", lsOverlay);
    toggle("ly-lit-pts", gLitPts);
    toggle("ly-bio", gBio);
    toggle("ly-hum", gHum);
  }

  ["ly-atm", "ly-lowland", "ly-floods", "ly-landslide", "ly-lit-pts", "ly-bio", "ly-hum"].forEach((id) => {
    document.getElementById(id).addEventListener("change", () => {
      syncLayersFromCheckboxes();
      document.querySelectorAll(".lens-bar [data-lens]").forEach((b) => b.classList.remove("active"));
    });
  });

  const opacitySlider = document.getElementById("rasterOpacity");
  const opacityVal = document.getElementById("opacityVal");
  opacitySlider.addEventListener("input", () => {
    const v = Number(opacitySlider.value) / 100;
    opacityVal.textContent = `${opacitySlider.value}%`;
    lowOverlay.setOpacity(v);
    lsOverlay.setOpacity(v);
  });

  const LENS_CONFIG = {
    all: { atm: true, low: true, floods: true, ls: true, litPts: true, bio: true, hum: true },
    atm: { atm: true, low: false, floods: false, ls: false, litPts: false, bio: false, hum: false },
    hyd: { atm: false, low: true, floods: true, ls: false, litPts: false, bio: false, hum: false },
    lit: { atm: false, low: false, floods: false, ls: true, litPts: true, bio: false, hum: false },
    bio: { atm: false, low: true, floods: false, ls: false, litPts: false, bio: true, hum: false },
    hum: { atm: false, low: true, floods: false, ls: false, litPts: false, bio: false, hum: true },
  };

  document.querySelectorAll(".lens-bar [data-lens]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cfg = LENS_CONFIG[btn.dataset.lens];
      if (!cfg) return;
      document.querySelectorAll(".lens-bar [data-lens]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("ly-atm").checked = cfg.atm;
      document.getElementById("ly-lowland").checked = cfg.low;
      document.getElementById("ly-floods").checked = cfg.floods;
      document.getElementById("ly-landslide").checked = cfg.ls;
      document.getElementById("ly-lit-pts").checked = cfg.litPts;
      document.getElementById("ly-bio").checked = cfg.bio;
      document.getElementById("ly-hum").checked = cfg.hum;
      syncLayersFromCheckboxes();
    });
  });

  // ------------------------------------------------------------- Cursor Probe
  const LS_NAMES = ["Very Low", "Low", "Moderate", "High", "Very High"];

  function updateProbe(latlng) {
    const coordsEl = document.getElementById("probeCoords");
    const lowEl = document.getElementById("probeLow");
    const lsEl = document.getElementById("probeLs");
    const expEl = document.getElementById("probeExposure");
    coordsEl.textContent = `${latlng.lat.toFixed(3)}°N, ${latlng.lng.toFixed(3)}°E`;
    if (!probeData) return;

    const [west, south, east, north] = probeData.bounds;
    if (latlng.lng < west || latlng.lng > east || latlng.lat < south || latlng.lat > north) {
      lowEl.textContent = "—";
      lsEl.textContent = "—";
      expEl.textContent = "Outside HK grid";
      return;
    }
    const c = Math.min(probeData.cols - 1, Math.max(0, Math.floor((latlng.lng - west) / (east - west) * probeData.cols)));
    const r = Math.min(probeData.rows - 1, Math.max(0, Math.floor((north - latlng.lat) / (north - south) * probeData.rows)));
    const idx = r * probeData.cols + c;
    const isLow = probeData.low[idx];
    const ls = probeData.ls[idx];

    if (ls < 0 && !isLow) {
      lowEl.textContent = "Harbour / Sea";
      lsEl.textContent = "—";
      expEl.textContent = "Marine / Coastal waters";
      return;
    }
    lowEl.textContent = isLow ? "Yes (< 5 m!)" : "No (≥ 5 m)";
    lsEl.textContent = ls >= 0 ? LS_NAMES[ls] : "Coastal edge";
    if (isLow) {
      expEl.textContent = "Hydrological: High coastal storm-surge & flooding exposure";
    } else if (ls >= 3) {
      expEl.textContent = "Lithological: Steep slope prone to Black Rainstorm landslides";
    } else {
      expEl.textContent = "Urban / Foothill zone (check HKO UHI & drainage sites)";
    }
  }

  map.on("mousemove", (e) => updateProbe(e.latlng));
  map.on("click", (e) => updateProbe(e.latlng));

  // -------------------------------------------------------- HKO Urban vs Rural
  function renderHkChart() {
    const wrap = document.getElementById("hkChart");
    if (!wrap || !probeData) return;
    const isDark = currentTheme === "dark";
    const ink = isDark ? "#eef2f8" : "#14223b";
    const sub = isDark ? "#c0ccde" : "#42526b";
    const track = isDark ? "#1e2a40" : "#eef1f6";

    const rows = probeData.uhi_comparison;
    const W = 680, H = 195;
    const maxRate = 0.22;
    let svgRows = "";
    rows.forEach((r, idx) => {
      const y = 26 + idx * 54;
      const barW = Math.round((r.rate / maxRate) * 340);
      svgRows += `
        <text x="14" y="${y + 13}" fill="${ink}" font-size="12.5" font-weight="700">${esc(r.label)}</text>
        <text x="14" y="${y + 29}" fill="${sub}" font-size="11">${esc(r.note)}</text>
        <rect x="270" y="${y + 4}" width="340" height="22" rx="6" fill="${track}"/>
        <rect x="270" y="${y + 4}" width="${barW}" height="22" rx="6" fill="${r.color}" opacity="0.9"/>
        <text x="${278 + barW}" y="${y + 20}" fill="${ink}" font-size="12.5" font-weight="800">+${r.rate.toFixed(2)} °C/dec</text>
      `;
    });
    wrap.innerHTML = `<svg viewBox="0 0 ${W} ${H}" width="100%" style="max-width:720px;display:block" role="img" aria-label="Hong Kong urban vs rural decadal warming rate comparison">${svgRows}</svg>`;
  }

  loadAllLayers().catch((err) => console.error("Failed loading CP7 Hong Kong layers:", err));
})();
