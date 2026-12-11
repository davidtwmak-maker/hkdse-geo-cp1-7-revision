/* Southern California Farming Systems GIS Map — HKDSE Geography CP5
   Shows how Rainfall, Mountain Relief, and Human Modification (Aqueducts, Canals, Dams)
   interact to produce Southern California's distinct farming systems and negative trade-offs. */

(function () {
  "use strict";

  const STORAGE_KEY = "nplc_hkdse_geo_cp1_7_v1";
  const BOUNDS = [[32.3, -121.6], [37.4, -113.8]];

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
  let activeTransectId = "imperial";

  function applyTheme(theme) {
    currentTheme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", currentTheme);
    const icon = document.getElementById("themeIcon");
    if (icon) icon.innerHTML = currentTheme === "dark" ? "&#9728;" : "&#9790;";
    swapBasemap();
    if (probeData) renderTransect(activeTransectId);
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
    center: [34.85, -117.7],
    zoom: 6.5,
    zoomSnap: 0.25,
    zoomDelta: 0.5,
    minZoom: 5,
    maxZoom: 11,
    maxBounds: L.latLngBounds(BOUNDS).pad(0.22),
  });
  const isWide = window.innerWidth > 900;
  map.fitBounds(BOUNDS, isWide ? { paddingTopLeft: [18, 12], paddingBottomRight: [245, 12] } : { padding: [12, 12] });

  map.createPane("reliefPane").style.zIndex = 230;
  map.createPane("rainPane").style.zIndex = 245;
  map.createPane("cropPane").style.zIndex = 265;
  map.createPane("zonePane").style.zIndex = 320;
  map.createPane("isoPane").style.zIndex = 360;
  map.createPane("riverPane").style.zIndex = 390;
  map.createPane("canalPane").style.zIndex = 430;
  map.createPane("labelPane").style.zIndex = 470;
  const refPane = map.createPane("refPane");
  refPane.style.zIndex = 485;
  refPane.style.pointerEvents = "none";
  map.createPane("transectPane").style.zIndex = 520;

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
      attribution: "Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ",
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
  const reliefOverlay = L.imageOverlay("data/socal_relief.png", BOUNDS, {
    opacity: 0.85,
    pane: "reliefPane",
    interactive: false,
  }).addTo(map);

  const rainOverlay = L.imageOverlay("data/socal_rainfall.png", BOUNDS, {
    opacity: 0.48,
    pane: "rainPane",
    interactive: false,
  }).addTo(map);

  const cropOverlay = L.imageOverlay("data/socal_cropland.png", BOUNDS, {
    opacity: 0.88,
    pane: "cropPane",
    interactive: false,
  }).addTo(map);

  // Vector Layer Groups
  const gRainVectors = L.layerGroup().addTo(map);
  const gLandforms = L.layerGroup().addTo(map);
  const gCanals = L.layerGroup().addTo(map);
  const gZones = L.layerGroup().addTo(map);
  const gTransect = L.layerGroup().addTo(map);

  const ZONE_NAMES = {
    0: "Outside study zone / Coastal water",
    1: "Imperial & Coachella Irrigated Desert Oasis",
    2: "Southern San Joaquin Valley Agribusiness",
    3: "Coastal Plains & Valleys Market Gardening",
    4: "Mountain Ranges & Orographic Catchments",
    5: "Mojave & Colorado Rain-Shadow Desert",
  };

  let transectMarker = null;

  // -------------------------------------------------------- Load Vector Layers
  async function loadAllLayers() {
    const [isohyets, waterProj, riversLakes, infra, zones, landforms, winds, probe] = await Promise.all([
      fetch("data/socal_isohyets.geojson").then((r) => r.json()),
      fetch("data/socal_water_projects.geojson").then((r) => r.json()),
      fetch("data/socal_rivers_lakes.geojson").then((r) => r.json()),
      fetch("data/socal_infrastructure.geojson").then((r) => r.json()),
      fetch("data/socal_farming_zones.geojson").then((r) => r.json()),
      fetch("data/socal_landforms.geojson").then((r) => r.json()),
      fetch("data/socal_wind_arrows.geojson").then((r) => r.json()),
      fetch("data/socal_probe.json").then((r) => r.json()),
    ]);

    // 1. Isohyets
    L.geoJSON(isohyets, {
      pane: "isoPane",
      style: (ft) => ({
        color: ft.properties.mm <= 200 ? "#b45309" : "#1d4ed8",
        weight: ft.properties.mm === 200 || ft.properties.mm === 500 ? 1.8 : 1.1,
        dashArray: "5 4",
        opacity: 0.78,
      }),
      onEachFeature: (ft, layer) => {
        layer.bindTooltip(`${ft.properties.mm} mm/yr isohyet`, { sticky: true });
      },
    }).addTo(gRainVectors);

    // 2. Pacific Westerlies Wind Flow Arrows + Landform Labels
    L.geoJSON(winds, {
      pane: "labelPane",
      style: { color: "#0284c7", weight: 2.8, dashArray: "6 4", opacity: 0.9 },
      onEachFeature: (ft, layer) => {
        const pts = ft.geometry.coordinates;
        const end = pts[pts.length - 1];
        const start = pts[0];
        const angle = (Math.atan2(start[0] - end[0], end[1] - start[1]) * 180) / Math.PI;
        L.marker([end[1], end[0]], {
          pane: "labelPane",
          interactive: false,
          icon: L.divIcon({
            className: "",
            html: `<div style="transform:rotate(${Math.round(angle + 90)}deg);color:#0284c7;font-size:15px;font-weight:900;line-height:1;">&#10148;</div>`,
            iconSize: [16, 16],
            iconAnchor: [8, 8],
          }),
        }).addTo(gLandforms);
        layer.bindTooltip(esc(ft.properties.label), { sticky: true });
      },
    }).addTo(gLandforms);

    L.geoJSON(landforms, {
      pane: "labelPane",
      pointToLayer: (ft, latlng) => {
        const shortName = String(ft.properties.name || "").replace(/\s*\([^)]*\)/g, "");
        return L.marker(latlng, {
          pane: "labelPane",
          interactive: false,
          icon: L.divIcon({
            className: "map-text-label",
            html: `<span style="display:inline-block;transform:translate(-50%,-50%)">${esc(shortName)}</span>`,
            iconSize: [0, 0],
          }),
        });
      },
    }).addTo(gLandforms);

    // 3. Natural Rivers/Lakes + Human Water Transfer Projects + Infrastructure Pins
    L.geoJSON(riversLakes, {
      pane: "riverPane",
      style: (ft) => ft.properties.kind === "lake"
        ? { color: "#0369a1", weight: 1.1, fillColor: "#38bdf8", fillOpacity: 0.65 }
        : { color: "#0ea5e9", weight: 2.0, opacity: 0.72 },
      onEachFeature: (ft, layer) => {
        layer.bindTooltip(esc(ft.properties.name), { sticky: true });
      },
    }).addTo(gCanals);

    L.geoJSON(waterProj, {
      pane: "canalPane",
      style: (ft) => ({
        color: ft.properties.color || "#e11d48",
        weight: ft.properties.weight || 3.0,
        opacity: 0.95,
      }),
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        layer.bindTooltip(`${esc(p.name)} (${esc(p.system)})`, { sticky: true });
        layer.bindPopup(
          `<span class="pop-tag">${esc(p.system)}</span>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <p class="pop-body">${esc(p.role)}</p>
           <div class="pop-kv"><div><b>Trade-off / Limit:</b> ${esc(p.tradeoff)}</div></div>`
        );
      },
    }).addTo(gCanals);

    L.geoJSON(infra, {
      pointToLayer: (ft, latlng) => {
        const isNeg = ft.properties.kind === "Negative Trade-off";
        return L.circleMarker(latlng, {
          radius: 7,
          color: "#ffffff",
          weight: 2,
          fillColor: isNeg ? "#b42318" : "#0f172a",
          fillOpacity: 0.95,
        });
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        layer.bindTooltip(`${esc(p.name)} (${esc(p.kind)})`, { direction: "top", offset: [0, -6] });
        layer.bindPopup(
          `<span class="pop-tag">${esc(p.kind)}</span>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <p class="pop-body">${esc(p.note)}</p>`
        );
      },
    }).addTo(gCanals);

    // 4. Farming System Zones (Polygons)
    L.geoJSON(zones, {
      pane: "zonePane",
      style: (ft) => ({
        color: ft.properties.color || "#1b365d",
        weight: 2.0,
        dashArray: "6 4",
        fillColor: ft.properties.color || "#1b365d",
        fillOpacity: 0.09,
      }),
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        layer.on("mouseover", () => layer.setStyle({ fillOpacity: 0.22, weight: 2.6 }));
        layer.on("mouseout", () => layer.setStyle({ fillOpacity: 0.09, weight: 2.0 }));
        layer.bindPopup(
          `<span class="pop-tag">Farming System Zone</span>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <div class="pop-kv">
             <div><b>System:</b> ${esc(p.farming_type)}</div>
             <div><b>Rainfall:</b> ${esc(p.rainfall_summary)}</div>
             <div><b>Relief:</b> ${esc(p.relief_summary)}</div>
             <div><b>Human Modification:</b> ${esc(p.human_mod)}</div>
             <div><b>Key Crops:</b> ${esc(p.key_crops)}</div>
             <div><b>Trade-offs:</b> ${esc(p.tradeoffs)}</div>
           </div>`
        );
      },
    }).addTo(gZones);

    // 5. Probe & Cross-Sections
    probeData = probe;
    renderTransect(activeTransectId);
  }

  // ------------------------------------------------------------- Layer Toggles
  function syncLayersFromCheckboxes() {
    const toggle = (id, layer) => {
      const checked = document.getElementById(id).checked;
      if (checked && !map.hasLayer(layer)) map.addLayer(layer);
      if (!checked && map.hasLayer(layer)) map.removeLayer(layer);
    };
    toggle("ly-relief", reliefOverlay);
    toggle("ly-rain", rainOverlay);
    toggle("ly-rain", gRainVectors);
    toggle("ly-landforms", gLandforms);
    toggle("ly-canals", gCanals);
    toggle("ly-crop", cropOverlay);
    toggle("ly-zones", gZones);
    toggle("ly-transect", gTransect);
  }

  ["ly-relief", "ly-rain", "ly-landforms", "ly-canals", "ly-crop", "ly-zones", "ly-transect"].forEach((id) => {
    document.getElementById(id).addEventListener("change", () => {
      syncLayersFromCheckboxes();
      document.querySelectorAll(".lens-bar .lens-btn").forEach((b) => b.classList.remove("active"));
    });
  });

  const opacitySlider = document.getElementById("rainOpacity");
  const opacityVal = document.getElementById("opacityVal");
  opacitySlider.addEventListener("input", () => {
    const v = Number(opacitySlider.value) / 100;
    opacityVal.textContent = `${opacitySlider.value}%`;
    rainOverlay.setOpacity(v);
  });

  // Guided 3-step HKDSE Causal Sequence Lenses
  const LENS_CONFIG = {
    physical: {
      relief: true, rain: true, landforms: true, canals: false, crop: false, zones: false, transect: true,
      rainOpacity: 68,
      caption: "Step 1 — Physical Constraints: Pacific moisture rises over mountain barriers (wet windward slopes) and creates arid rain shadows in inland valleys & deserts.",
    },
    human: {
      relief: true, rain: false, landforms: true, canals: true, crop: true, zones: false, transect: true,
      rainOpacity: 0,
      caption: "Step 2 — Human Modification: Aqueducts & canals cross mountains and deserts to transform flat alluvial basins (San Joaquin & Imperial) into green cropland; un-irrigated Mojave stays barren.",
    },
    full: {
      relief: true, rain: true, landforms: true, canals: true, crop: true, zones: true, transect: true,
      rainOpacity: 48,
      caption: "Step 3 — Full Causal Synthesis: Relief + Rainfall + Water Transfers together explain S. California's 5 farming zones (click any zone or canal to inspect).",
    },
  };

  document.querySelectorAll(".lens-bar .lens-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cfg = LENS_CONFIG[btn.dataset.lens];
      if (!cfg) return;
      document.querySelectorAll(".lens-bar .lens-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("ly-relief").checked = cfg.relief;
      document.getElementById("ly-rain").checked = cfg.rain;
      document.getElementById("ly-landforms").checked = cfg.landforms;
      document.getElementById("ly-canals").checked = cfg.canals;
      document.getElementById("ly-crop").checked = cfg.crop;
      document.getElementById("ly-zones").checked = cfg.zones;
      document.getElementById("ly-transect").checked = cfg.transect;
      opacitySlider.value = cfg.rainOpacity;
      opacityVal.textContent = `${cfg.rainOpacity}%`;
      rainOverlay.setOpacity(cfg.rainOpacity / 100);
      document.getElementById("lensCaption").textContent = cfg.caption;
      syncLayersFromCheckboxes();
    });
  });

  // ------------------------------------------------------------- Cursor Probe
  function updateProbe(latlng) {
    const coordsEl = document.getElementById("probeCoords");
    const elevEl = document.getElementById("probeElev");
    const rainEl = document.getElementById("probeRain");
    const cropEl = document.getElementById("probeCrop");
    const wbEl = document.getElementById("probeWb");
    const zoneEl = document.getElementById("probeZone");
    coordsEl.textContent = `${latlng.lat.toFixed(2)}°N, ${Math.abs(latlng.lng).toFixed(2)}°W`;
    if (!probeData) return;

    const [west, south, east, north] = probeData.bounds;
    if (latlng.lng < west || latlng.lng > east || latlng.lat < south || latlng.lat > north) {
      elevEl.textContent = "—";
      rainEl.textContent = "—";
      cropEl.textContent = "—";
      wbEl.textContent = "—";
      zoneEl.textContent = "Outside extent";
      return;
    }
    const c = Math.min(probeData.cols - 1, Math.max(0, Math.floor((latlng.lng - west) / probeData.step)));
    const r = Math.min(probeData.rows - 1, Math.max(0, Math.floor((north - latlng.lat) / probeData.step)));
    const idx = r * probeData.cols + c;

    const elev = probeData.elev[idx];
    const rain = probeData.rain[idx];
    const crop = probeData.crop[idx];
    const zone = probeData.zone[idx];

    if (rain < 0 || elev <= -9000) {
      elevEl.textContent = "Sea level";
      rainEl.textContent = "Ocean";
      cropEl.textContent = "—";
      wbEl.textContent = "Pacific moisture source";
      zoneEl.textContent = "Pacific Ocean";
      return;
    }

    elevEl.textContent = `${elev} m${elev < 0 ? " (Below sea!)" : ""}`;
    rainEl.textContent = `${rain} mm/yr`;
    cropEl.textContent = crop ? "Yes (Cultivated)" : "No / Non-crop";
    wbEl.textContent = rain < 250
      ? "Acute deficit (P << Ep)"
      : rain < 500
      ? "Seasonal deficit (Dry summer)"
      : "Orographic surplus (Winter snow/rain)";
    zoneEl.textContent = ZONE_NAMES[zone] || "Southern California";
  }

  map.on("mousemove", (e) => updateProbe(e.latlng));
  map.on("click", (e) => updateProbe(e.latlng));

  // ------------------------------------------------ W -> E Cross-Section SVG
  function renderTransect(transectId) {
    activeTransectId = transectId;
    if (!probeData || !probeData.transects || !probeData.transects[transectId]) return;
    const t = probeData.transects[transectId];
    document.getElementById("transectTitle").textContent = t.title;

    // Draw transect line on Leaflet map
    gTransect.clearLayers();
    L.polyline([[t.lat, t.lonStart], [t.lat, t.lonEnd]], {
      pane: "transectPane",
      color: "#f59e0b",
      weight: 3,
      dashArray: "7 5",
    }).addTo(gTransect);

    transectMarker = L.circleMarker([t.lat, (t.lonStart + t.lonEnd) / 2], {
      pane: "transectPane",
      radius: 7,
      color: "#ffffff",
      weight: 2,
      fillColor: "#f59e0b",
      fillOpacity: 1,
    });

    const wrap = document.getElementById("transectChart");
    const isDark = currentTheme === "dark";
    const ink = isDark ? "#c0ccde" : "#42526b";
    const grid = isDark ? "#2a3952" : "#e2e8f0";
    const rainCol = isDark ? "#60a5fa" : "#1d4ed8";
    const terrFill = isDark ? "#7d5a44" : "#cbb392";
    const terrStroke = isDark ? "#d6b892" : "#785534";

    const W = 740, H = 265;
    const m = { t: 26, r: 52, b: 36, l: 54 };
    const pw = W - m.l - m.r;
    const ph = H - m.t - m.b;

    const pts = t.points;
    const minLon = pts[0].lon, maxLon = pts[pts.length - 1].lon;
    const maxElev = Math.max(2000, Math.ceil(Math.max(...pts.map((p) => p.elev)) / 500) * 500);
    const minElev = -100;
    const maxRain = Math.max(800, Math.ceil(Math.max(...pts.map((p) => p.rain)) / 200) * 200);

    const xScale = (lon) => m.l + ((lon - minLon) / (maxLon - minLon)) * pw;
    const yElev = (el) => m.t + ph - ((el - minElev) / (maxElev - minElev)) * ph;
    const yRain = (rn) => m.t + ph - (Math.min(rn, maxRain) / maxRain) * ph;

    // Terrain area polygon
    const yZero = yElev(0);
    const yBottom = m.t + ph;
    const polyPts = [
      `${xScale(pts[0].lon).toFixed(1)},${yBottom}`,
      ...pts.map((p) => `${xScale(p.lon).toFixed(1)},${yElev(p.elev).toFixed(1)}`),
      `${xScale(pts[pts.length - 1].lon).toFixed(1)},${yBottom}`,
    ].join(" ");

    const elevLine = pts.map((p) => `${xScale(p.lon).toFixed(1)},${yElev(p.elev).toFixed(1)}`).join(" ");
    const rainLine = pts.map((p) => `${xScale(p.lon).toFixed(1)},${yRain(p.rain).toFixed(1)}`).join(" ");

    // Green cropland activity strip along bottom
    const stripW = Math.max(3, pw / pts.length);
    let cropStrip = "";
    pts.forEach((p) => {
      if (p.crop >= 8) {
        const op = Math.min(0.95, 0.25 + (p.crop / 100) * 0.75).toFixed(2);
        cropStrip += `<rect x="${(xScale(p.lon) - stripW / 2).toFixed(1)}" y="${(yBottom - 9).toFixed(1)}" width="${stripW.toFixed(1)}" height="9" fill="#16a34a" opacity="${op}"/>`;
      }
    });

    // Gridlines
    let yTicks = "";
    [0, 500, 1000, 1500, 2000, 2500].filter((v) => v <= maxElev).forEach((el) => {
      const y = yElev(el);
      yTicks += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="${grid}" stroke-dasharray="${el === 0 ? "2 2" : "3 3"}"/>`;
      yTicks += `<text x="${m.l - 6}" y="${y + 4}" text-anchor="end" fill="${ink}" font-size="11">${el}m</text>`;
    });
    [0, 200, 400, 600, 800, 1000].filter((v) => v <= maxRain).forEach((rn) => {
      const y = yRain(rn);
      yTicks += `<text x="${W - m.r + 6}" y="${y + 4}" text-anchor="start" fill="${rainCol}" font-size="11">${rn}</text>`;
    });

    let labelSvg = "";
    (t.labels || []).forEach((lb, idx) => {
      const lx = xScale(lb.lon);
      const ly = idx % 2 === 0 ? 13 : 23;
      labelSvg += `<text x="${lx.toFixed(1)}" y="${ly}" text-anchor="middle" fill="${ink}" font-size="10.5" font-weight="700">${esc(lb.text)}</text>`;
    });

    let xTicks = "";
    const stepLon = 1.0;
    for (let lo = Math.ceil(minLon); lo <= Math.floor(maxLon); lo += stepLon) {
      xTicks += `<text x="${xScale(lo).toFixed(1)}" y="${H - 12}" text-anchor="middle" fill="${ink}" font-size="11">${Math.abs(lo)}°W</text>`;
    }

    wrap.innerHTML = `
      <svg id="weSvg" viewBox="0 0 ${W} ${H}" width="100%" style="max-width:780px;display:block" role="img" aria-label="West to East relief, rainfall and cropland cross-section">
        ${yTicks}
        <line x1="${m.l}" y1="${yZero.toFixed(1)}" x2="${W - m.r}" y2="${yZero.toFixed(1)}" stroke="#0ea5e9" stroke-width="1" stroke-dasharray="2 2" opacity="0.6"/>
        <polygon points="${polyPts}" fill="${terrFill}" opacity="0.55" />
        <polyline fill="none" stroke="${terrStroke}" stroke-width="2" points="${elevLine}" />
        <polyline fill="none" stroke="${rainCol}" stroke-width="2.6" points="${rainLine}" />
        ${cropStrip}
        <line id="weHoverLine" x1="${m.l}" y1="${m.t}" x2="${m.l}" y2="${yBottom}" stroke="#f59e0b" stroke-width="1.8" stroke-dasharray="4 3" opacity="0" />
        <text x="${m.l}" y="${H - 2}" fill="#16a34a" font-size="10.5" font-weight="700">Green bar = USDA Cultivated Cropland density</text>
        <text x="${W - m.r}" y="12" text-anchor="end" fill="${rainCol}" font-size="10.5" font-weight="700">Rain (mm/yr)</text>
        ${labelSvg}
        ${xTicks}
        <rect id="weOverlay" x="${m.l}" y="${m.t}" width="${pw}" height="${ph}" fill="transparent" style="cursor:crosshair" />
      </svg>
    `;

    const overlay = document.getElementById("weOverlay");
    const hoverLine = document.getElementById("weHoverLine");
    const readout = document.getElementById("transectReadout");

    function setLonFocus(clientX) {
      const svg = document.getElementById("weSvg");
      const rect = svg.getBoundingClientRect();
      const svgX = ((clientX - rect.left) / rect.width) * W;
      const clampedX = Math.max(m.l, Math.min(W - m.r, svgX));
      const lonApprox = minLon + ((clampedX - m.l) / pw) * (maxLon - minLon);
      let best = pts[0];
      let bestDiff = Infinity;
      for (const p of pts) {
        const d = Math.abs(p.lon - lonApprox);
        if (d < bestDiff) { bestDiff = d; best = p; }
      }
      const bx = xScale(best.lon);
      hoverLine.setAttribute("x1", bx);
      hoverLine.setAttribute("x2", bx);
      hoverLine.setAttribute("opacity", "1");

      readout.innerHTML =
        `<span><strong>${best.lat.toFixed(2)}°N, ${Math.abs(best.lon).toFixed(2)}°W</strong></span>` +
        `<span>Elevation: <strong>${best.elev} m</strong></span>` +
        `<span>Rainfall: <strong>${best.rain} mm/yr</strong></span>` +
        `<span>USDA Cropland Density: <strong>${best.crop}%</strong></span>`;

      if (transectMarker) {
        transectMarker.setLatLng([best.lat, best.lon]);
        if (!gTransect.hasLayer(transectMarker)) transectMarker.addTo(gTransect);
      }
    }

    overlay.addEventListener("mousemove", (e) => setLonFocus(e.clientX));
    overlay.addEventListener("mouseleave", () => {
      hoverLine.setAttribute("opacity", "0");
      if (transectMarker && gTransect.hasLayer(transectMarker)) gTransect.removeLayer(transectMarker);
    });
  }

  document.querySelectorAll("[data-transect]").forEach((btn) => {
    btn.addEventListener("click", () => {
      document.querySelectorAll("[data-transect]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      renderTransect(btn.dataset.transect);
    });
  });

  loadAllLayers().catch((err) => {
    console.error("Failed loading Southern California layers:", err);
  });
})();
