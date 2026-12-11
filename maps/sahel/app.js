/* Sahel Multi-Layer GIS Map — HKDSE Geography CP5 (Combating Famine)
   All layers (Rainfall, Isohyets, Rivers/Lakes, Vegetation, Cropland, Countries & Case Anchors)
   live inside ONE Leaflet 1.9 map with independent toggles and synced N-S transect. */

(function () {
  "use strict";

  const STORAGE_KEY = "nplc_hkdse_geo_cp1_7_v1";
  const BOUNDS = [[4.5, -18.5], [24.5, 43.5]];

  // Embed mode & theme sync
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

  function applyTheme(theme) {
    currentTheme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", currentTheme);
    const icon = document.getElementById("themeIcon");
    if (icon) icon.innerHTML = currentTheme === "dark" ? "&#9728;" : "&#9790;";
    swapBasemap();
    if (probeData) renderTransectSvg(probeData.profile);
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
    center: [14.2, 11.5],
    zoom: 4,
    zoomSnap: 0.25,
    zoomDelta: 0.5,
    minZoom: 3,
    maxZoom: 9,
    maxBounds: L.latLngBounds(BOUNDS).pad(0.48),
  });
  const isWide = window.innerWidth > 900;
  map.fitBounds(BOUNDS, isWide ? { paddingTopLeft: [14, 10], paddingBottomRight: [245, 10] } : { padding: [10, 10] });

  // Custom z-ordered panes so vectors always sit crisply above rasters
  map.createPane("vegPane").style.zIndex = 240;
  map.createPane("rainPane").style.zIndex = 250;
  map.createPane("cropPane").style.zIndex = 265;
  map.createPane("countryPane").style.zIndex = 320;
  map.createPane("isoPane").style.zIndex = 360;
  map.createPane("hydroPane").style.zIndex = 410;
  map.createPane("herderPane").style.zIndex = 435;
  map.createPane("guidePane").style.zIndex = 460;
  const refPane = map.createPane("refPane");
  refPane.style.zIndex = 485;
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
      attribution: "Tiles &copy; Esri &mdash; Esri, DeLorme, NAVTEQ",
      maxZoom: 16,
    });
    refTile = L.tileLayer(refUrl, {
      pane: "refPane",
      maxZoom: 16,
      opacity: 0.82,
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
  const initOpacity = 0.72;
  const vegOverlay = L.imageOverlay("data/sahel_vegetation.png", BOUNDS, {
    opacity: initOpacity,
    pane: "vegPane",
    interactive: false,
  });
  const rainOverlay = L.imageOverlay("data/sahel_rainfall.png", BOUNDS, {
    opacity: initOpacity,
    pane: "rainPane",
    interactive: false,
  }).addTo(map);
  const cropOverlay = L.imageOverlay("data/sahel_cropland.png", BOUNDS, {
    opacity: Math.min(1, initOpacity + 0.14),
    pane: "cropPane",
    interactive: false,
  }).addTo(map);

  // Vector Layer Groups
  const gCountries = L.layerGroup().addTo(map);
  const gIsohyets = L.layerGroup().addTo(map);
  const gRivers = L.layerGroup().addTo(map);
  const gHerders = L.layerGroup().addTo(map);
  const gAnchors = L.layerGroup().addTo(map);
  const gLatGuide = L.layerGroup().addTo(map);

  // -------------------------------------------------------- Load Vector Layers
  async function loadAllLayers() {
    const [countries, isohyets, rivers, lakes, herders, anchors, probe] = await Promise.all([
      fetch("data/sahel_countries.geojson").then((r) => r.json()),
      fetch("data/sahel_isohyets.geojson").then((r) => r.json()),
      fetch("data/sahel_rivers.geojson").then((r) => r.json()),
      fetch("data/sahel_lakes.geojson").then((r) => r.json()),
      fetch("data/sahel_herder_routes.geojson").then((r) => r.json()),
      fetch("data/sahel_anchors.geojson").then((r) => r.json()),
      fetch("data/sahel_probe.json").then((r) => r.json()),
    ]);

    // 1. Countries
    L.geoJSON(countries, {
      pane: "countryPane",
      style: (ft) => ({
        color: ft.properties.sahel_core ? "#475569" : "#94a3b8",
        weight: ft.properties.sahel_core ? 1.2 : 0.8,
        dashArray: "4 3",
        fillOpacity: 0,
      }),
      onEachFeature: (ft, layer) => {
        layer.bindTooltip(
          `${esc(ft.properties.name)}${ft.properties.sahel_core ? " (Core Sahel Zone)" : ""}`,
          { sticky: true, direction: "top" }
        );
      },
    }).addTo(gCountries);

    // 2. Isohyets + inline labels
    L.geoJSON(isohyets, {
      pane: "isoPane",
      style: (ft) => {
        const isBound = Boolean(ft.properties.sahel_boundary);
        return {
          color: isBound ? "#1e3a8a" : "#2563eb",
          weight: isBound ? 2.2 : 1.3,
          dashArray: isBound ? null : "5 4",
          opacity: isBound ? 0.92 : 0.72,
        };
      },
      onEachFeature: (ft, layer) => {
        const mm = ft.properties.mm;
        const role = mm === 200
          ? "Northern Sahel boundary (~200 mm): pastoral limit"
          : mm === 600
          ? "Southern Sahel boundary (~600 mm): Sudanian savanna transition"
          : `${mm} mm/yr isohyet`;
        layer.bindTooltip(role, { sticky: true });

        // Place clean staggered labels across longitudes so badges never stack
        const targetLon = { 100: -6.5, 200: 21.5, 400: -11.0, 600: 19.5, 800: 15.0, 1000: 27.5 }[mm] ?? 4.0;
        const coords = ft.geometry.type === "LineString"
          ? [ft.geometry.coordinates]
          : ft.geometry.coordinates;
        let bestPt = null;
        let bestDist = Infinity;
        for (const line of coords) {
          for (const pt of line) {
            const d = Math.abs(pt[0] - targetLon);
            if (d < bestDist && pt[1] > 5.5 && pt[1] < 23.0) {
              bestDist = d;
              bestPt = pt;
            }
          }
        }
        if (bestPt) {
          L.marker([bestPt[1], bestPt[0]], {
            pane: "isoPane",
            interactive: false,
            icon: L.divIcon({
              className: "iso-label",
              html: `${mm} mm`,
              iconSize: null,
            }),
          }).addTo(gIsohyets);
        }
      },
    }).addTo(gIsohyets);

    // 3. Lakes + Major Rivers
    L.geoJSON(lakes, {
      pane: "hydroPane",
      style: {
        color: "#0369a1",
        weight: 1.2,
        fillColor: "#38bdf8",
        fillOpacity: 0.75,
      },
      onEachFeature: (ft, layer) => {
        layer.bindPopup(
          `<span class="pop-tag">Major Waterbody</span>
           <h3 class="pop-title">${esc(ft.properties.name)}</h3>
           <p class="pop-body">Crucial dry-season water store supporting recession cropping, pastoral watering, and fisheries.</p>`
        );
      },
    }).addTo(gRivers);

    L.geoJSON(rivers, {
      pane: "hydroPane",
      style: (ft) => {
        const prim = Boolean(ft.properties.primary);
        return {
          color: prim ? "#0284c7" : "#38bdf8",
          weight: prim ? 2.8 : 1.5,
          opacity: prim ? 0.95 : 0.72,
        };
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        layer.bindTooltip(`${esc(p.name)} River`, { sticky: true });
        layer.bindPopup(
          `<span class="pop-tag">${p.primary ? "Primary Exotic / Basin River" : "Tributary"}</span>
           <h3 class="pop-title">${esc(p.name)} River</h3>
           <p class="pop-body">${esc(p.note)}</p>`
        );
      },
    }).addTo(gRivers);

    // 4. Nomadic Herder Transhumance Corridors + Seasonal Arrows
    function bearingDeg(p0, p1) {
      const dx = (p1[0] - p0[0]) * Math.cos(((p0[1] + p1[1]) * Math.PI) / 360);
      const dy = p1[1] - p0[1];
      return Math.round((Math.atan2(dx, dy) * 180) / Math.PI);
    }
    function arrowMarker(pt, deg, color, tooltipText) {
      return L.marker([pt[1], pt[0]], {
        pane: "herderPane",
        icon: L.divIcon({
          className: "",
          html: `<div style="transform:translate(-50%,-50%) rotate(${deg}deg);color:${color};font-size:13px;font-weight:900;line-height:1;text-shadow:-1px -1px 0 #fff,1px -1px 0 #fff,-1px 1px 0 #fff,1px 1px 0 #fff;">&#9650;</div>`,
          iconSize: [0, 0],
        }),
      }).bindTooltip(tooltipText, { direction: "top", offset: [0, -6] });
    }

    L.geoJSON(herders, {
      pane: "herderPane",
      style: {
        color: "#ffffff",
        weight: 5.2,
        opacity: 0.78,
      },
      interactive: false,
    }).addTo(gHerders);

    L.geoJSON(herders, {
      pane: "herderPane",
      style: {
        color: "#9333ea",
        weight: 3.0,
        dashArray: "7 6",
        opacity: 0.96,
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        const popupHtml =
          `<span class="pop-tag">Seasonal Transhumance Corridor</span>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <div class="pop-kv">
             <div><b>Pastoral Groups:</b> ${esc(p.groups)}</div>
             <div><b style="color:#0f766e">&#9650; Wet Season (North):</b> ${esc(p.wet_north)}</div>
             <div><b style="color:#9333ea">&#9660; Dry Season (South):</b> ${esc(p.dry_south)}</div>
             <div><b>CP5 Pressure:</b> ${esc(p.pressure)}</div>
           </div>`;
        layer.bindTooltip(`${esc(p.name)} — Transhumance Route`, { sticky: true });
        layer.bindPopup(popupHtml);

        const coords = ft.geometry.coordinates;
        if (coords && coords.length >= 2) {
          const n = coords.length;
          arrowMarker(
            coords[n - 1],
            bearingDeg(coords[n - 2], coords[n - 1]),
            "#0f766e",
            `${esc(p.name)}: Wet season (Jun–Sep) northward shift`
          ).bindPopup(popupHtml).addTo(gHerders);
          arrowMarker(
            coords[0],
            bearingDeg(coords[1], coords[0]),
            "#9333ea",
            `${esc(p.name)}: Dry season (Nov–May) southward retreat`
          ).bindPopup(popupHtml).addTo(gHerders);
        }
      },
    }).addTo(gHerders);

    // 5. HKDSE CP5 Case Anchors
    L.geoJSON(anchors, {
      pointToLayer: (ft, latlng) => L.circleMarker(latlng, {
        radius: 7,
        color: "#ffffff",
        weight: 2,
        fillColor: "#b45309",
        fillOpacity: 0.95,
      }),
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        layer.bindTooltip(esc(p.name), { direction: "top", offset: [0, -6] });
        layer.bindPopup(
          `<span class="pop-tag">${esc(p.category)}</span>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <p class="pop-body">${esc(p.summary)}</p>`
        );
      },
    }).addTo(gAnchors);

    // 6. Probe & N-S Profile
    probeData = probe;
    renderTransectSvg(probe.profile);
  }

  // ------------------------------------------------------------- Layer Toggles
  function syncLayersFromCheckboxes() {
    const toggle = (id, layer) => {
      const checked = document.getElementById(id).checked;
      if (checked && !map.hasLayer(layer)) map.addLayer(layer);
      if (!checked && map.hasLayer(layer)) map.removeLayer(layer);
    };
    toggle("ly-rain", rainOverlay);
    toggle("ly-iso", gIsohyets);
    toggle("ly-rivers", gRivers);
    toggle("ly-veg", vegOverlay);
    toggle("ly-crop", cropOverlay);
    toggle("ly-herders", gHerders);
    toggle("ly-countries", gCountries);
    toggle("ly-anchors", gAnchors);
  }

  ["ly-rain", "ly-iso", "ly-rivers", "ly-veg", "ly-crop", "ly-herders", "ly-countries", "ly-anchors"].forEach((id) => {
    document.getElementById(id).addEventListener("change", () => {
      syncLayersFromCheckboxes();
      document.querySelectorAll(".lens-btn").forEach((b) => b.classList.remove("active"));
    });
  });

  const opacitySlider = document.getElementById("rasterOpacity");
  const opacityVal = document.getElementById("opacityVal");
  opacitySlider.addEventListener("input", () => {
    const v = Number(opacitySlider.value) / 100;
    opacityVal.textContent = `${opacitySlider.value}%`;
    rainOverlay.setOpacity(v);
    vegOverlay.setOpacity(v);
    cropOverlay.setOpacity(Math.min(1, v + 0.14));
  });

  // Guided View Presets
  const LENS_CONFIG = {
    synthesis: {
      rain: true, iso: true, rivers: true, veg: false, crop: true, herders: true, countries: true, anchors: true,
      caption: "Notice how rain-fed cropland clusters between 300–800 mm, while herders migrate between northern wet-season pastures and southern rivers/stubble.",
    },
    rain: {
      rain: true, iso: true, rivers: true, veg: false, crop: false, herders: false, countries: true, anchors: false,
      caption: "Sharp North–South monsoon gradient: <100 mm in the Sahara rises to >1,000 mm in the Sudanian/Guinean belt.",
    },
    veg: {
      rain: false, iso: true, rivers: true, veg: true, crop: true, herders: true, countries: false, anchors: true,
      caption: "MODIS biomes transition from barren desert → sparse steppe → dry savanna → woody savanna; herders bridge the steppe–cropland frontier.",
    },
    hydro: {
      rain: true, iso: true, rivers: true, veg: false, crop: true, herders: true, countries: true, anchors: true,
      caption: "Exotic rivers (Niger, Senegal, Chari–Logone, Nile) support both irrigation and dry-season pastoral watering.",
    },
    herders: {
      rain: true, iso: true, rivers: true, veg: false, crop: true, herders: true, countries: true, anchors: true,
      caption: "Seasonal transhumance: herds follow summer ITCZ rains north (▲ Jul–Sep, 150–350 mm pastures) and retreat south (▼ Nov–May) to rivers & harvested stubble.",
    },
  };

  document.querySelectorAll(".lens-btn").forEach((btn) => {
    btn.addEventListener("click", () => {
      const cfg = LENS_CONFIG[btn.dataset.lens];
      if (!cfg) return;
      document.querySelectorAll(".lens-btn").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("ly-rain").checked = cfg.rain;
      document.getElementById("ly-iso").checked = cfg.iso;
      document.getElementById("ly-rivers").checked = cfg.rivers;
      document.getElementById("ly-veg").checked = cfg.veg;
      document.getElementById("ly-crop").checked = cfg.crop;
      document.getElementById("ly-herders").checked = cfg.herders;
      document.getElementById("ly-countries").checked = cfg.countries;
      document.getElementById("ly-anchors").checked = cfg.anchors;
      document.getElementById("lensCaption").textContent = cfg.caption;
      syncLayersFromCheckboxes();
    });
  });

  // ------------------------------------------------------------- Cursor Probe
  const LC_NAMES = {
    0: "Water / Wetland / Urban",
    1: "Barren / Sahara Desert",
    2: "Sparse Steppe & Shrubland",
    3: "Dry Savanna & Grassland",
    4: "Woody Savanna / Woodland",
    5: "Intensive Cropland",
    6: "Cropland / Natural Mosaic",
  };

  function deriveSahelBelt(rain, lc) {
    if (rain < 0) return "Ocean / Outside Sahel Land";
    if (lc === 5 || lc === 6) {
      return rain < 300
        ? "Irrigated / Recession Farming (<300 mm arid belt)"
        : "Rain-Fed Cropping Belt (Millet, Sorghum, Groundnuts)";
    }
    if (rain < 100) return "Hyper-Arid Sahara (<100 mm · Uncultivable)";
    if (rain < 200) return "Northern Sahel Pastoral Fringe (Nomadic Herding)";
    if (rain < 450) return "Core Semi-Arid Sahel (P < Ep · High Drought Risk)";
    if (rain < 700) return "Southern Sahel Transition (Mixed Farming)";
    return "Sudanian / Sub-Humid Savanna (>700 mm)";
  }

  function updateProbe(latlng) {
    const coordsEl = document.getElementById("probeCoords");
    const rainEl = document.getElementById("probeRain");
    const lcEl = document.getElementById("probeLc");
    const zoneEl = document.getElementById("probeZone");
    coordsEl.textContent = `${latlng.lat.toFixed(2)}°N, ${latlng.lng.toFixed(2)}°`;
    if (!probeData) return;

    const [west, south, east, north] = probeData.bounds;
    if (latlng.lng < west || latlng.lng > east || latlng.lat < south || latlng.lat > north) {
      rainEl.textContent = "—";
      lcEl.textContent = "Outside extent";
      zoneEl.textContent = "Move cursor inside Sahel frame";
      return;
    }
    const c = Math.min(probeData.cols - 1, Math.max(0, Math.floor((latlng.lng - west) / probeData.step)));
    const r = Math.min(probeData.rows - 1, Math.max(0, Math.floor((north - latlng.lat) / probeData.step)));
    const idx = r * probeData.cols + c;
    const rain = probeData.rain[idx];
    const lc = probeData.lc[idx];

    rainEl.textContent = rain >= 0 ? `${rain} mm/yr` : "Ocean";
    lcEl.textContent = rain >= 0 ? (LC_NAMES[lc] || "Other") : "Atlantic / Sea";
    zoneEl.textContent = deriveSahelBelt(rain, lc);
  }

  map.on("mousemove", (e) => updateProbe(e.latlng));
  map.on("click", (e) => updateProbe(e.latlng));

  // ------------------------------------------------ North-South Transect SVG
  function renderTransectSvg(profile) {
    const wrap = document.getElementById("transectChart");
    if (!wrap || !profile || !profile.length) return;
    const isDark = currentTheme === "dark";
    const ink = isDark ? "#c0ccde" : "#42526b";
    const grid = isDark ? "#2a3952" : "#e2e8f0";
    const rainCol = isDark ? "#60a5fa" : "#1d4ed8";

    const W = 700, H = 250;
    const m = { t: 18, r: 48, b: 36, l: 50 };
    const pw = W - m.l - m.r;
    const ph = H - m.t - m.b;

    const lats = profile.map((d) => d.lat);
    const minLat = lats[0], maxLat = lats[lats.length - 1];
    const xScale = (lat) => m.l + ((lat - minLat) / (maxLat - minLat)) * pw;
    const yPct = (pct) => m.t + ph - (pct / 100) * ph;
    const maxRain = 1600;
    const yRain = (mm) => m.t + ph - (Math.min(mm, maxRain) / maxRain) * ph;

    const barW = Math.max(4, pw / profile.length - 1.5);
    const stackSpecs = [
      { key: "woodland", color: "#2f6f4e", name: "Woodland" },
      { key: "savanna", color: "#9ab85d", name: "Savanna" },
      { key: "cropland", color: "#ea580c", name: "Cropland" },
      { key: "steppe", color: "#d4a373", name: "Steppe" },
      { key: "desert", color: "#e5d3b3", name: "Desert" },
    ];

    let barsSvg = "";
    profile.forEach((d) => {
      const x = xScale(d.lat) - barW / 2;
      let acc = 0;
      stackSpecs.forEach((sp) => {
        const val = d[sp.key] || 0;
        if (val <= 0) return;
        const yTop = yPct(acc + val);
        const yBot = yPct(acc);
        barsSvg += `<rect x="${x.toFixed(1)}" y="${yTop.toFixed(1)}" width="${barW.toFixed(1)}" height="${Math.max(0.5, yBot - yTop).toFixed(1)}" fill="${sp.color}" opacity="0.86"/>`;
        acc += val;
      });
    });

    const rainPts = profile.map((d) => `${xScale(d.lat).toFixed(1)},${yRain(d.rain).toFixed(1)}`).join(" ");
    const x200 = xScale(15.5);

    let yTicks = "";
    [0, 400, 800, 1200, 1600].forEach((mm) => {
      const y = yRain(mm);
      yTicks += `<line x1="${m.l}" y1="${y}" x2="${W - m.r}" y2="${y}" stroke="${grid}" stroke-dasharray="3 3"/>`;
      yTicks += `<text x="${m.l - 6}" y="${y + 4}" text-anchor="end" fill="${rainCol}" font-size="11">${mm}</text>`;
      const pct = Math.round((mm / maxRain) * 100);
      yTicks += `<text x="${W - m.r + 6}" y="${y + 4}" text-anchor="start" fill="${ink}" font-size="11">${pct}%</text>`;
    });

    let xTicks = "";
    [6, 10, 14, 18, 22].forEach((la) => {
      const x = xScale(la);
      xTicks += `<text x="${x}" y="${H - 12}" text-anchor="middle" fill="${ink}" font-size="11">${la}°N</text>`;
    });

    wrap.innerHTML = `
      <svg id="nsSvg" viewBox="0 0 ${W} ${H}" width="100%" style="max-width:760px;display:block" role="img" aria-label="North-South Sahel rainfall and land cover profile">
        ${yTicks}
        ${barsSvg}
        <polyline fill="none" stroke="${rainCol}" stroke-width="2.8" points="${rainPts}" />
        <line id="nsHoverLine" x1="${x200}" y1="${m.t}" x2="${x200}" y2="${m.t + ph}" stroke="#b45309" stroke-width="1.6" stroke-dasharray="4 3" opacity="0" />
        <text x="${m.l}" y="12" fill="${rainCol}" font-size="11" font-weight="700">Rainfall (mm/yr)</text>
        <text x="${W - m.r}" y="12" text-anchor="end" fill="${ink}" font-size="11" font-weight="700">Land-Cover Share (%)</text>
        ${xTicks}
        <rect id="nsOverlay" x="${m.l}" y="${m.t}" width="${pw}" height="${ph}" fill="transparent" style="cursor:crosshair" />
      </svg>
    `;

    const overlay = document.getElementById("nsOverlay");
    const hoverLine = document.getElementById("nsHoverLine");
    const readout = document.getElementById("transectReadout");

    function setLatFocus(clientX) {
      const svg = document.getElementById("nsSvg");
      const rect = svg.getBoundingClientRect();
      const svgX = ((clientX - rect.left) / rect.width) * W;
      const clampedX = Math.max(m.l, Math.min(W - m.r, svgX));
      const latApprox = minLat + ((clampedX - m.l) / pw) * (maxLat - minLat);
      let best = profile[0];
      let bestDiff = Infinity;
      for (const d of profile) {
        const diff = Math.abs(d.lat - latApprox);
        if (diff < bestDiff) { bestDiff = diff; best = d; }
      }
      const bx = xScale(best.lat);
      hoverLine.setAttribute("x1", bx);
      hoverLine.setAttribute("x2", bx);
      hoverLine.setAttribute("opacity", "1");

      readout.innerHTML =
        `<span><strong>Latitude ${best.lat.toFixed(1)}°N</strong></span>` +
        `<span>Mean Rainfall: <strong>${best.rain} mm/yr</strong></span>` +
        `<span>Cropland &amp; Mosaic: <strong>${best.cropland}%</strong></span>` +
        `<span>Savanna &amp; Woodland: <strong>${(best.savanna + best.woodland).toFixed(1)}%</strong></span>` +
        `<span>Steppe &amp; Desert: <strong>${(best.steppe + best.desert).toFixed(1)}%</strong></span>`;

      gLatGuide.clearLayers();
      L.polyline([[best.lat, -18.5], [best.lat, 43.5]], {
        pane: "guidePane",
        color: "#b45309",
        weight: 2,
        dashArray: "6 5",
        interactive: false,
      }).addTo(gLatGuide);
    }

    overlay.addEventListener("mousemove", (e) => setLatFocus(e.clientX));
    overlay.addEventListener("mouseleave", () => {
      hoverLine.setAttribute("opacity", "0");
      gLatGuide.clearLayers();
    });
  }

  loadAllLayers().catch((err) => {
    console.error("Failed loading Sahel layers:", err);
  });
})();
