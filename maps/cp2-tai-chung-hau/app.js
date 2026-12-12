/* CP2 Tai Chung Hau River Fieldwork GIS Map
   Exact WGS84 Sites A–C + OpenStreetMap waterways/roads + AWS Terrarium z15 DEM
   contours, shaded relief, cursor probe, thematic data lenses & longitudinal river profile. */

(function () {
  "use strict";

  const STORAGE_KEY = "nplc_hkdse_geo_cp1_7_v1";
  const FULL_BOUNDS = [[22.3655, 114.2495], [22.3810, 114.2655]];
  const INITIAL_BOUNDS = [[22.3674, 114.2528], [22.3768, 114.2622]];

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
  let activeBasemap = "sat";
  let currentLens = "overview";
  let selectedSiteId = null;
  let activeStatTab = "hydro";
  let xsecMode = "side";
  let radarSites = { A: true, B: true, C: true };
  let selectedClastSample = null;
  let baseLayer = null;
  let refLayer = null;

  let sitesData = null;
  let anchorsData = null;
  let probeData = null;
  const siteMarkersById = {};
  const anchorMarkersById = {};

  function esc(s) {
    return String(s == null ? "" : s).replace(/[&<>"]/g, (c) => (
      { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]
    ));
  }

  function haversineM(lat1, lon1, lat2, lon2) {
    const R = 6371000;
    const p1 = (lat1 * Math.PI) / 180;
    const p2 = (lat2 * Math.PI) / 180;
    const dp = ((lat2 - lat1) * Math.PI) / 180;
    const dl = ((lon2 - lon1) * Math.PI) / 180;
    const a = Math.sin(dp / 2) ** 2 + Math.cos(p1) * Math.cos(p2) * Math.sin(dl / 2) ** 2;
    return 2 * R * Math.atan2(Math.sqrt(a), Math.sqrt(1 - a));
  }

  // ----------------------------------------------------------------- Map Init
  const map = L.map("map", {
    center: [22.3728, 114.2580],
    zoom: 16,
    zoomSnap: 0.25,
    zoomDelta: 0.5,
    minZoom: 13,
    maxZoom: 19,
    maxBounds: L.latLngBounds(FULL_BOUNDS).pad(0.6),
  });

  const isWide = window.innerWidth > 900;
  map.fitBounds(INITIAL_BOUNDS, isWide ? { paddingTopLeft: [16, 16], paddingBottomRight: [265, 16] } : { padding: [12, 12] });

  map.createPane("reliefPane").style.zIndex = 240;
  map.createPane("contourPane").style.zIndex = 310;
  map.createPane("roadPane").style.zIndex = 330;
  map.createPane("streamPane").style.zIndex = 360;
  const refPane = map.createPane("refPane");
  refPane.style.zIndex = 460;
  refPane.style.pointerEvents = "none";

  function applyBasemap() {
    if (!map) return;
    if (baseLayer && map.hasLayer(baseLayer)) map.removeLayer(baseLayer);
    if (refLayer && map.hasLayer(refLayer)) map.removeLayer(refLayer);
    refLayer = null;

    if (activeBasemap === "sat") {
      baseLayer = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}", {
        attribution: "Tiles &copy; Esri &mdash; Source: Esri, Maxar, Earthstar Geographics",
        maxZoom: 19,
      }).addTo(map);
      refLayer = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/Reference/World_Boundaries_and_Places/MapServer/tile/{z}/{y}/{x}", {
        pane: "refPane",
        maxZoom: 19,
        opacity: 0.72,
      }).addTo(map);
    } else if (activeBasemap === "topo") {
      baseLayer = L.tileLayer("https://server.arcgisonline.com/ArcGIS/rest/services/World_Topo_Map/MapServer/tile/{z}/{y}/{x}", {
        attribution: "Tiles &copy; Esri &mdash; Topographic Reference",
        maxZoom: 19,
      }).addTo(map);
    } else if (activeBasemap === "osm") {
      baseLayer = L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
        attribution: "&copy; OpenStreetMap contributors",
        maxZoom: 19,
      }).addTo(map);
    } else {
      const svc = currentTheme === "dark" ? "World_Dark_Gray" : "World_Light_Gray";
      baseLayer = L.tileLayer(`https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/${svc}_Base/MapServer/tile/{z}/{y}/{x}`, {
        attribution: "Tiles &copy; Esri",
        maxZoom: 16,
      }).addTo(map);
      refLayer = L.tileLayer(`https://server.arcgisonline.com/ArcGIS/rest/services/Canvas/${svc}_Reference/MapServer/tile/{z}/{y}/{x}`, {
        pane: "refPane",
        maxZoom: 16,
        opacity: 0.78,
      }).addTo(map);
    }
  }

  function applyTheme(theme) {
    currentTheme = theme === "dark" ? "dark" : "light";
    document.documentElement.setAttribute("data-theme", currentTheme);
    const icon = document.getElementById("themeIcon");
    if (icon) icon.innerHTML = currentTheme === "dark" ? "&#9728;" : "&#9790;";
    applyBasemap();
    if (probeData) renderProfileChart();
    if (sitesData) renderStatStudio();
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

  applyTheme(currentTheme);

  // ----------------------------------------------------------------- Overlays
  const reliefOverlay = L.imageOverlay("data/terrain_relief.png", FULL_BOUNDS, {
    opacity: 0.48,
    pane: "reliefPane",
    interactive: false,
  });

  const gContours = L.layerGroup().addTo(map);
  const gRoads = L.layerGroup().addTo(map);
  const gStreams = L.layerGroup().addTo(map);
  const gAnchors = L.layerGroup().addTo(map);
  const gSites = L.layerGroup().addTo(map);

  // ------------------------------------------------------------- Popup & Pins
  function buildSitePopup(p) {
    return `
      <div class="sphere-badges">
        <span class="sph-pill hyd">${esc(p.short)} · ${esc(p.time_hkt)} HKT</span>
        <span class="sph-pill lit">Elev ${p.map_elev_m} m (DEM ${p.dem_elev_m} m)</span>
      </div>
      <h3 class="pop-title">${esc(p.name)}</h3>
      <div style="font-size:11.2px;color:var(--ink-muted);font-family:ui-monospace,SFMono-Regular,Menlo,monospace">
        WGS84: ${p.lat.toFixed(5)}°N, ${p.lon.toFixed(5)}°E · Chainage ${p.dist_from_a_stream_m} m from Site A
      </div>
      ${p.photo ? `<img class="pop-photo" src="${esc(p.photo)}" alt="${esc(p.name)}" loading="lazy" />` : ""}
      <p class="pop-body" style="font-size:12px">${esc(p.takeaway)}</p>
      <div class="pop-metrics">
        <div><span>Width × Mean Depth</span><strong>${p.width_m.toFixed(2)} m × ${p.depth_m.toFixed(3)} m</strong></div>
        <div><span>Area / Velocity</span><strong>${p.area_m2.toFixed(3)} m² · ${p.velocity_ms.toFixed(3)} m/s</strong></div>
        <div><span>River Discharge (Q)</span><strong>${p.discharge_m3s.toFixed(6)} m³/s</strong></div>
        <div><span>Water Temp / DO</span><strong>${p.temp_c.toFixed(1)} °C · ${p.do_pct}%</strong></div>
        <div><span>pH / EC / Salinity</span><strong>${p.ph.toFixed(2)} · ${p.ec.toFixed(2)} · ${p.salinity_ppt} ppt</strong></div>
        <div><span>Bedload (${esc(p.bedload_samples)})</span><strong>${p.bedload_max_cm}/${p.bedload_min_cm} cm · R ${p.roundness}</strong></div>
      </div>
    `;
  }

  function siteTooltipConfig(id) {
    if (id === "B") return { direction: "left", offset: [-14, -8] };
    if (id === "C") return { direction: "right", offset: [14, 10] };
    return { direction: "top", offset: [0, -14] };
  }

  function siteMarkerAppearance(p) {
    const baseColors = { A: "#dc2626", B: "#0284c7", C: "#1d4ed8" };
    const col = baseColors[p.id] || "#1d4ed8";

    if (currentLens === "discharge") {
      const sz = p.id === "C" ? 42 : p.id === "A" ? 30 : 22;
      return {
        sz,
        col,
        badge: p.discharge_m3s.toFixed(3),
        fontSize: p.id === "C" ? 11 : 9.5,
        label: `${p.short}: Q = ${p.discharge_m3s.toFixed(3)} m³/s`,
      };
    }
    if (currentLens === "velocity") {
      const sz = p.id === "B" ? 36 : p.id === "C" ? 34 : 24;
      const vCol = p.id === "B" ? "#059669" : p.id === "C" ? "#0284c7" : "#d97706";
      return {
        sz,
        col: vCol,
        badge: p.velocity_ms.toFixed(2),
        fontSize: 10.5,
        label: `${p.short}: v = ${p.velocity_ms.toFixed(3)} m/s`,
      };
    }
    if (currentLens === "bedload") {
      const sz = p.id === "B" ? 38 : p.id === "C" ? 34 : 26;
      return {
        sz,
        col: "#b45309",
        badge: p.bedload_max_cm.toFixed(1),
        fontSize: 10.5,
        label: `${p.short}: Max ${p.bedload_max_cm} cm · R ${p.roundness}`,
      };
    }
    if (currentLens === "water") {
      const sz = p.id === "A" ? 38 : 30;
      const wCol = p.id === "A" ? "#15803d" : "#0369a1";
      return {
        sz,
        col: wCol,
        badge: `${Math.round(p.do_pct)}%`,
        fontSize: 10,
        label: `${p.short}: ${p.temp_c.toFixed(1)} °C · DO ${p.do_pct}% · pH ${p.ph}`,
      };
    }
    return {
      sz: 26,
      col,
      badge: p.id,
      fontSize: 13,
      label: `${p.short} (${p.map_elev_m} m) · Q ${p.discharge_m3s.toFixed(3)}`,
    };
  }

  function renderSitesLayer() {
    if (!sitesData) return;
    gSites.clearLayers();

    L.geoJSON(sitesData, {
      pointToLayer: (ft, latlng) => {
        const p = ft.properties;
        const ap = siteMarkerAppearance(p);
        const isSel = selectedSiteId === p.id;
        const dim = selectedSiteId && !isSel ? "opacity:0.45;" : "";
        const ring = isSel ? "box-shadow:0 0 0 4px #facc15, 0 3px 10px rgba(15,23,42,.65);transform:scale(1.12);" : "";
        const marker = L.marker(latlng, {
          icon: L.divIcon({
            className: "site-div-icon",
            html: `<div class="site-pin-badge" style="width:${ap.sz}px;height:${ap.sz}px;background:${ap.col};font-size:${ap.fontSize}px;${dim}${ring}">${esc(ap.badge)}</div>`,
            iconSize: [ap.sz, ap.sz],
            iconAnchor: [ap.sz / 2, ap.sz / 2],
          }),
          zIndexOffset: isSel ? 900 : (p.id === "C" ? 600 : p.id === "B" ? 550 : 500),
        });
        siteMarkersById[p.id] = marker;
        return marker;
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        const ap = siteMarkerAppearance(p);
        const tt = siteTooltipConfig(p.id);
        layer.bindTooltip(ap.label, {
          permanent: true,
          direction: tt.direction,
          offset: tt.offset,
          className: "site-label-pill",
        });
        layer.bindPopup(buildSitePopup(p), {
          maxWidth: 350,
          maxHeight: 430,
          autoPanPaddingTopLeft: L.point(20, 24),
          autoPanPaddingBottomRight: L.point(285, 24),
        });
        layer.on("click", () => {
          setSiteFocus(p.id, false);
        });
      },
    }).addTo(gSites);
  }

  // -------------------------------------------------------- Load All GeoJSONs
  async function loadAllData() {
    const [streams, roads, contours, sites, anchors, probe] = await Promise.all([
      fetch("data/streams.geojson").then((r) => r.json()),
      fetch("data/roads.geojson").then((r) => r.json()),
      fetch("data/contours.geojson").then((r) => r.json()),
      fetch("data/field_sites.geojson").then((r) => r.json()),
      fetch("data/reference_anchors.geojson").then((r) => r.json()),
      fetch("data/probe_grid.json").then((r) => r.json()),
    ]);

    // 20 m Contours
    L.geoJSON(contours, {
      pane: "contourPane",
      style: (ft) => ({
        color: ft.properties.is_index ? "#f59e0b" : "#fef08a",
        weight: ft.properties.is_index ? 1.8 : 1.0,
        opacity: ft.properties.is_index ? 0.78 : 0.45,
        dashArray: ft.properties.is_index ? null : "4,3",
      }),
      onEachFeature: (ft, layer) => {
        layer.bindTooltip(`${ft.properties.elevation_m} m contour (Terrarium DEM)`, { sticky: true });
      },
    }).addTo(gContours);

    // OSM Roads
    L.geoJSON(roads, {
      pane: "roadPane",
      style: (ft) => ({
        color: ft.properties.highway === "primary" ? "#f97316" : "#fb923c",
        weight: ft.properties.highway === "primary" ? 3.2 : 2.0,
        opacity: 0.78,
      }),
      onEachFeature: (ft, layer) => {
        layer.bindTooltip(esc(ft.properties.name), { sticky: true });
      },
    }).addTo(gRoads);

    // OSM Streams (dark casing + bright stream line)
    const roleColors = {
      western_tributary: "#38bdf8",
      northern_tributary: "#2dd4bf",
      lower_main_stem: "#2563eb",
      other_stream: "#93c5fd",
    };
    L.geoJSON(streams, {
      pane: "streamPane",
      style: () => ({ color: "#0f172a", weight: 7, opacity: 0.55 }),
      interactive: false,
    }).addTo(gStreams);
    L.geoJSON(streams, {
      pane: "streamPane",
      style: (ft) => ({
        color: roleColors[ft.properties.role] || "#93c5fd",
        weight: ft.properties.role === "lower_main_stem" ? 4.8 : 3.6,
        opacity: 0.95,
        dashArray: ft.properties.tunnel === "culvert" ? "5,4" : null,
      }),
      onEachFeature: (ft, layer) => {
        layer.bindTooltip(esc(ft.properties.name), { sticky: true });
      },
    }).addTo(gStreams);

    // Reference Anchors
    anchorsData = anchors;
    L.geoJSON(anchors, {
      pointToLayer: (ft, latlng) => {
        const id = ft.properties.id;
        const fill = id === "confluence" ? "#facc15" : id === "site_d" ? "#64748b" : "#a855f7";
        const m = L.circleMarker(latlng, {
          radius: id === "confluence" ? 6.5 : 6,
          color: "#0f172a",
          weight: 1.8,
          fillColor: fill,
          fillOpacity: 0.95,
        });
        anchorMarkersById[id] = m;
        return m;
      },
      onEachFeature: (ft, layer) => {
        const p = ft.properties;
        layer.bindTooltip(esc(p.name), { direction: "top", offset: [0, -6] });
        layer.bindPopup(
          `<div class="sphere-badges"><span class="sph-pill lit">${esc(p.kind)}</span></div>
           <h3 class="pop-title">${esc(p.name)}</h3>
           <p class="pop-body">${esc(p.summary)}</p>`,
          { maxWidth: 320 }
        );
      },
    }).addTo(gAnchors);

    sitesData = sites;
    renderSitesLayer();

    probeData = probe;
    renderDistanceSummary();
    renderProfileChart();
    renderStatStudio();
  }

  // ----------------------------------------------------- Inter-Site Summary
  function renderDistanceSummary() {
    const el = document.getElementById("distSummary");
    if (!el || !probeData) return;
    const d = probeData.site_distances;
    el.innerHTML = `
      <strong>Computed WGS84 Distances:</strong><br/>
      &bull; Site A &rarr; Site B: <strong>${d.ab_straight} m</strong> straight &middot; <strong>${d.ab_stream} m</strong> along stream<br/>
      &bull; Site B &rarr; Site C: <strong>${d.bc_straight} m</strong> straight &middot; <strong>${d.bc_stream} m</strong> past confluence<br/>
      &bull; Site A &rarr; Site C: <strong>${d.ac_straight} m</strong> straight &middot; <strong>${d.ac_stream} m</strong> along stream<br/>
      &bull; Site C &rarr; Site D*: <strong>${d.cd_straight} m</strong> straight &middot; <strong>${d.cd_stream} m</strong> to estuary
    `;
  }

  // ---------------------------------------------- Longitudinal Profile Chart
  function renderProfileChart() {
    const wrap = document.getElementById("profileChart");
    if (!wrap || !probeData || !sitesData) return;

    const isDark = currentTheme === "dark";
    const bg = isDark ? "#0f172a" : "#f8fafc";
    const grid = isDark ? "#334155" : "#cbd5e1";
    const ink = isDark ? "#f1f5f9" : "#0f172a";
    const sub = isDark ? "#94a3b8" : "#475569";

    const pts = probeData.long_profile || [];
    if (!pts.length) return;

    const W = 680, H = 250;
    const L_PAD = 48, R_PAD = 24, T_PAD = 22, B_PAD = 36;
    const PW = W - L_PAD - R_PAD;
    const PH = H - T_PAD - B_PAD;

    const maxD = pts[pts.length - 1].dist_m;
    const maxE = Math.max(85, Math.ceil(Math.max(...pts.map((p) => p.elev_m)) / 10) * 10);

    const xOf = (d) => L_PAD + (d / maxD) * PW;
    const yOf = (e) => T_PAD + (1 - Math.max(0, e) / maxE) * PH;

    let pathD = "";
    pts.forEach((p, idx) => {
      pathD += (idx === 0 ? "M" : "L") + `${xOf(p.dist_m).toFixed(1)},${yOf(p.elev_m).toFixed(1)} `;
    });
    const areaD = `${pathD} L${xOf(maxD).toFixed(1)},${yOf(0).toFixed(1)} L${xOf(0).toFixed(1)},${yOf(0).toFixed(1)} Z`;

    let gridHtml = "";
    for (let e = 0; e <= maxE; e += 20) {
      const y = yOf(e).toFixed(1);
      gridHtml += `<line x1="${L_PAD}" y1="${y}" x2="${W - R_PAD}" y2="${y}" stroke="${grid}" stroke-dasharray="3,3" stroke-width="1"/>`;
      gridHtml += `<text x="${L_PAD - 6}" y="${Number(y) + 4}" text-anchor="end" fill="${sub}" font-size="10.5">${e}m</text>`;
    }
    for (let d = 0; d <= maxD; d += 300) {
      const x = xOf(d).toFixed(1);
      gridHtml += `<line x1="${x}" y1="${T_PAD}" x2="${x}" y2="${H - B_PAD}" stroke="${grid}" stroke-dasharray="3,3" stroke-width="0.8"/>`;
      gridHtml += `<text x="${x}" y="${H - B_PAD + 15}" text-anchor="middle" fill="${sub}" font-size="10.5">${d}m</text>`;
    }

    const ch = probeData.site_chainage;
    const nodes = [
      { id: "A", label: "Site A (25.1m)", dist: ch.A, elev: 24.6, col: "#dc2626", dy: -12 },
      { id: "B", label: "Site B (6.4m)", dist: ch.B, elev: 9.9, col: "#0284c7", dy: -22 },
      { id: "C", label: "Site C (~5m)", dist: ch.C, elev: 8.8, col: "#1d4ed8", dy: 18 },
      { id: "D", label: "Site D (0m)", dist: ch.D, elev: 2.0, col: "#64748b", dy: -12 },
    ];

    // Confluence vertical marker just before C
    const confX = xOf(ch.C - 2).toFixed(1);
    const confHtml = `
      <line x1="${confX}" y1="${T_PAD}" x2="${confX}" y2="${H - B_PAD}" stroke="#eab308" stroke-width="1.5" stroke-dasharray="4,3"/>
      <text x="${confX}" y="${T_PAD + 12}" text-anchor="middle" fill="#b45309" font-size="10" font-weight="700">+ Pak Kong Confluence</text>
    `;

    const nodesHtml = nodes.map((n) => {
      const nx = xOf(n.dist).toFixed(1);
      const ny = yOf(n.elev).toFixed(1);
      const ly = Number(ny) + n.dy;
      return `
        <g class="prof-node" data-site="${n.id}" style="cursor:pointer">
          <circle cx="${nx}" cy="${ny}" r="6.5" fill="${n.col}" stroke="#ffffff" stroke-width="2"/>
          <text x="${nx}" y="${ly}" text-anchor="middle" fill="${ink}" font-size="11" font-weight="750">${n.label}</text>
        </g>
      `;
    }).join("");

    wrap.innerHTML = `
      <svg viewBox="0 0 ${W} ${H}" width="100%" style="max-width:740px;display:block;border-radius:8px;background:${bg};border:1px solid ${grid}" role="img" aria-label="Tai Chung Hau longitudinal river elevation profile">
        ${gridHtml}
        ${confHtml}
        <path d="${areaD}" fill="#38bdf8" opacity="0.18"/>
        <path d="${pathD}" fill="none" stroke="#1d4ed8" stroke-width="3" stroke-linejoin="round"/>
        ${nodesHtml}
        <text x="${W / 2}" y="${H - 5}" text-anchor="middle" fill="${sub}" font-size="10.5">Distance Downstream along OSM Channel (metres from Pik Shan headwater)</text>
      </svg>
    `;

    wrap.querySelectorAll(".prof-node").forEach((g) => {
      g.addEventListener("click", () => zoomToTarget(g.dataset.site));
    });
  }

  // ------------------------------------------------------------- Zoom Actions
  function zoomToTarget(target) {
    if (target === "all") {
      map.flyToBounds(INITIAL_BOUNDS, { paddingTopLeft: [16, 16], paddingBottomRight: [265, 16], duration: 0.7 });
      return;
    }
    if (target === "confluence") {
      map.flyTo([22.37292, 114.25961], 18.5, { duration: 0.7 });
      return;
    }
    if (target === "D") {
      const m = anchorMarkersById.site_d;
      if (m) {
        map.flyTo(m.getLatLng(), 17.5, { duration: 0.7 });
        setTimeout(() => m.openPopup(), 720);
      }
      return;
    }
    const marker = siteMarkersById[target];
    if (marker) {
      map.flyTo(marker.getLatLng(), 18, { duration: 0.7 });
      setTimeout(() => marker.openPopup(), 720);
    }
  }

  // ------------------------------------------------------------- Cursor Probe
  function updateProbe(latlng) {
    const coordsEl = document.getElementById("probeCoords");
    const elevEl = document.getElementById("probeElev");
    const slopeEl = document.getElementById("probeSlope");
    const nearEl = document.getElementById("probeNearest");

    coordsEl.textContent = `${latlng.lat.toFixed(5)}°N, ${latlng.lng.toFixed(5)}°E`;
    if (!probeData) return;

    const [west, south, east, north] = probeData.bounds;
    if (latlng.lng < west || latlng.lng > east || latlng.lat < south || latlng.lat > north) {
      elevEl.textContent = "—";
      slopeEl.textContent = "—";
      nearEl.textContent = "Outside catchment bounds";
      return;
    }

    const c = Math.min(probeData.cols - 1, Math.max(0, Math.floor(((latlng.lng - west) / (east - west)) * probeData.cols)));
    const r = Math.min(probeData.rows - 1, Math.max(0, Math.floor(((north - latlng.lat) / (north - south)) * probeData.rows)));
    const idx = r * probeData.cols + c;
    elevEl.textContent = `${probeData.elev[idx].toFixed(1)} m`;
    slopeEl.textContent = `${probeData.slope[idx].toFixed(1)}°`;

    if (sitesData) {
      let best = null;
      let bestD = Infinity;
      sitesData.features.forEach((ft) => {
        const [lon, lat] = ft.geometry.coordinates;
        const d = haversineM(latlng.lat, latlng.lng, lat, lon);
        if (d < bestD) {
          bestD = d;
          best = ft.properties;
        }
      });
      if (best) {
        nearEl.textContent = `${best.short} (${Math.round(bestD)} m away · Q=${best.discharge_m3s.toFixed(3)} m³/s)`;
      }
    }
  }

  map.on("mousemove", (e) => updateProbe(e.latlng));
  map.on("click", (e) => updateProbe(e.latlng));

  // ----------------------------------------- Interactive Statistical Studio
  const SITE_COLS = { A: "#dc2626", B: "#0284c7", C: "#1d4ed8" };

  function siteList() {
    return sitesData ? sitesData.features.map((f) => f.properties) : [];
  }

  function themePalette() {
    const isDark = currentTheme === "dark";
    return {
      isDark,
      bg: isDark ? "#0f172a" : "#ffffff",
      card: isDark ? "#172033" : "#f8fafc",
      grid: isDark ? "#334155" : "#cbd5e1",
      soft: isDark ? "#1e293b" : "#e2e8f0",
      ink: isDark ? "#f1f5f9" : "#0f172a",
      sub: isDark ? "#94a3b8" : "#475569",
    };
  }

  function setSiteFocus(siteId, flyToMap = true) {
    selectedSiteId = siteId === "all" || !siteId ? null : siteId;
    document.querySelectorAll(".focus-pill").forEach((b) => {
      const target = selectedSiteId || "all";
      b.classList.toggle("active", b.dataset.focus === target);
    });
    renderSitesLayer();
    renderStatStudio();
    if (flyToMap && selectedSiteId) {
      zoomToTarget(selectedSiteId);
    } else if (flyToMap && !selectedSiteId) {
      zoomToTarget("all");
    }
  }

  function setStatTab(tabId) {
    activeStatTab = tabId;
    document.querySelectorAll(".stat-tab").forEach((b) => {
      const act = b.dataset.statTab === tabId;
      b.classList.toggle("active", act);
      b.setAttribute("aria-selected", String(act));
    });
    renderStatStudio();
  }

  function renderDefaultReadout(sites) {
    const el = document.getElementById("statReadout");
    if (!el || !sites.length) return;
    if (selectedSiteId) {
      const s = sites.find((x) => x.id === selectedSiteId);
      if (s) {
        el.innerHTML =
          `<span><strong>Selected ${esc(s.short)}</strong> (${s.lat.toFixed(5)}°N, ${s.lon.toFixed(5)}°E):</span>` +
          `<span>Area <strong>${s.area_m2.toFixed(3)} m²</strong> &middot; Velocity <strong>${s.velocity_ms.toFixed(3)} m/s</strong> &middot; Discharge <strong>${s.discharge_m3s.toFixed(3)} m³/s</strong></span>` +
          `<span>Bedload <strong>${s.bedload_max_cm}/${s.bedload_min_cm} cm</strong> (R ${s.roundness}) &middot; <strong>${s.temp_c.toFixed(1)} °C</strong> &middot; DO <strong>${s.do_pct}%</strong> &middot; pH <strong>${s.ph.toFixed(2)}</strong></span>`;
        return;
      }
    }
    if (activeStatTab === "bedload" && selectedClastSample) {
      for (const s of sites) {
        const c = (s.bedload_clasts || []).find((k) => k.sample === selectedClastSample);
        if (c) {
          el.innerHTML =
            `<span><strong>Sample #${c.sample} (${esc(s.short)}):</strong> Max <strong>${c.max_cm} cm</strong> &times; Min <strong>${c.min_cm} cm</strong> (aspect ${(c.max_cm / c.min_cm).toFixed(2)}:1)</span>` +
            `<span>Power's Roundness: <strong>Class ${c.roundness} (${esc(c.label)})</strong></span>`;
          return;
        }
      }
    }
    const hints = {
      hydro: "Confluence impact: Crossing Pak Kong junction (B → C = 22.8 m) boosts cross-sectional area 8.8× (0.276 → 2.430 m²) and discharge 8.2× (0.080 → 0.659 m³/s). Click any cross-section or bar to inspect.",
      bedload: "All 9 calipered clasts plotted: Site A averages smaller (4.73 cm) because giant immobile boulders could not be lifted; Site B has highest roundness (4.17); Site C dips (3.33) near highway/tributary input.",
      water: "Longitudinal water gradient: Temperature warms +0.8 °C (20.0 → 20.8 °C) under open canopy; DO drops from turbulent supersaturation (159.7% → ~94%); salinity stays 0 ppt freshwater.",
      radar: "Normalized multi-variable fingerprint (100% = highest site value): Notice how Site A dominates DO, Site B dominates Velocity & Roundness, and Site C dominates Area & Discharge.",
      bradshaw: "Bradshaw synthesis: Discharge and channel dimensions jump dramatically at the Pak Kong confluence, whereas Site A's boulder roughness and sampling bias invert textbook velocity & bedload trends.",
    };
    el.innerHTML = `<span>${hints[activeStatTab] || ""}</span>`;
  }

  function renderHydroDiagram(sites, pal) {
    const subctl = document.getElementById("statSubcontrols");
    subctl.innerHTML = `
      <span>Compare scaled channel geometry (1 m W = 50 px, 1 m depth = 135 px) &amp; hydraulic variables:</span>
      <div class="stat-toggle-group" role="group" aria-label="Cross-section display mode">
        <button class="stat-toggle-btn ${xsecMode === "side" ? "active" : ""}" data-xsec="side" type="button">Side-by-Side</button>
        <button class="stat-toggle-btn ${xsecMode === "overlay" ? "active" : ""}" data-xsec="overlay" type="button">Superimposed Overlay</button>
      </div>
    `;
    subctl.querySelectorAll("[data-xsec]").forEach((b) => {
      b.addEventListener("click", () => {
        xsecMode = b.dataset.xsec;
        renderStatStudio();
      });
    });

    // Left SVG: Scaled Cross-Sections
    const W1 = 540, H1 = 275;
    let xsecSvg = "";
    if (xsecMode === "side") {
      const centers = { A: 98, B: 266, C: 438 };
      const wScale = 27; // 4.9m -> 132px
      const dScale = 165; // 0.496m -> 82px
      const wsY = 76;
      const cards = sites.map((s) => {
        const cx = centers[s.id];
        const halfW = (s.width_m * wScale) / 2;
        const depPx = s.depth_m * dScale;
        const col = SITE_COLS[s.id];
        const dim = selectedSiteId && selectedSiteId !== s.id ? 0.35 : 1;
        const x0 = cx - halfW, x1 = cx + halfW;
        const path = `M ${(x0 - 10).toFixed(1)},${wsY - 12} L ${x0.toFixed(1)},${wsY} L ${(x0 + halfW * 0.22).toFixed(1)},${(wsY + depPx * 0.92).toFixed(1)} Q ${cx},${(wsY + depPx * 1.12).toFixed(1)} ${(x1 - halfW * 0.22).toFixed(1)},${(wsY + depPx * 0.92).toFixed(1)} L ${x1.toFixed(1)},${wsY} L ${(x1 + 10).toFixed(1)},${wsY - 12}`;
        const water = `M ${x0.toFixed(1)},${wsY} L ${(x0 + halfW * 0.22).toFixed(1)},${(wsY + depPx * 0.92).toFixed(1)} Q ${cx},${(wsY + depPx * 1.12).toFixed(1)} ${(x1 - halfW * 0.22).toFixed(1)},${(wsY + depPx * 0.92).toFixed(1)} L ${x1.toFixed(1)},${wsY} Z`;
        return `
          <g class="stat-pick" data-site-pick="${s.id}" style="cursor:pointer;opacity:${dim}">
            <rect x="${cx - 78}" y="12" width="156" height="248" rx="8" fill="${pal.bg}" stroke="${selectedSiteId === s.id ? "#facc15" : pal.grid}" stroke-width="${selectedSiteId === s.id ? 2.5 : 1.2}"/>
            <text x="${cx}" y="32" text-anchor="middle" fill="${col}" font-size="13" font-weight="800">${esc(s.short)}</text>
            <text x="${cx}" y="52" text-anchor="middle" fill="${pal.sub}" font-size="12">W ${s.width_m.toFixed(2)} m · d ${s.depth_m.toFixed(3)} m</text>
            <path d="${water}" fill="${col}" opacity="0.22"/>
            <path d="${path}" fill="none" stroke="${col}" stroke-width="2.5" stroke-linejoin="round"/>
            <line x1="${x0.toFixed(1)}" y1="${wsY}" x2="${x1.toFixed(1)}" y2="${wsY}" stroke="${col}" stroke-width="2"/>
            <text x="${cx}" y="198" text-anchor="middle" fill="${pal.ink}" font-size="12.5" font-weight="750">Area = ${s.area_m2.toFixed(3)} m²</text>
            <text x="${cx}" y="218" text-anchor="middle" fill="${col}" font-size="12.5" font-weight="750">Q = ${s.discharge_m3s.toFixed(3)} m³/s</text>
            <text x="${cx}" y="238" text-anchor="middle" fill="${pal.sub}" font-size="12">v = ${s.velocity_ms.toFixed(3)} m/s</text>
          </g>
        `;
      }).join("");
      xsecSvg = `
        <svg viewBox="0 0 ${W1} ${H1}" width="100%" style="display:block;border-radius:8px;background:${pal.card}" role="img" aria-label="Side by side scaled channel cross sections">
          ${cards}
        </svg>
      `;
    } else {
      // Superimposed centered overlay
      const cx = 270, wsY = 66, wScale = 76, dScale = 260;
      const order = [sites[2], sites[0], sites[1]]; // C (largest), A, B (smallest)
      const shapes = order.map((s) => {
        const halfW = (s.width_m * wScale) / 2;
        const depPx = s.depth_m * dScale;
        const col = SITE_COLS[s.id];
        const dim = selectedSiteId && selectedSiteId !== s.id ? 0.22 : 1;
        const x0 = cx - halfW, x1 = cx + halfW;
        const water = `M ${x0.toFixed(1)},${wsY} L ${(x0 + halfW * 0.16).toFixed(1)},${(wsY + depPx * 0.92).toFixed(1)} Q ${cx},${(wsY + depPx * 1.1).toFixed(1)} ${(x1 - halfW * 0.16).toFixed(1)},${(wsY + depPx * 0.92).toFixed(1)} L ${x1.toFixed(1)},${wsY} Z`;
        return `
          <g class="stat-pick" data-site-pick="${s.id}" style="cursor:pointer;opacity:${dim}">
            <path d="${water}" fill="${col}" fill-opacity="${s.id === "B" ? 0.35 : 0.16}" stroke="${col}" stroke-width="${selectedSiteId === s.id ? 3.5 : 2.4}" stroke-dasharray="${s.id === "A" ? "6,3" : s.id === "B" ? "3,2" : ""}"/>
          </g>
        `;
      }).join("");
      xsecSvg = `
        <svg viewBox="0 0 ${W1} ${H1}" width="100%" style="display:block;border-radius:8px;background:${pal.bg};border:1px solid ${pal.grid}" role="img" aria-label="Superimposed channel cross sections">
          <text x="270" y="26" text-anchor="middle" fill="${pal.ink}" font-size="13" font-weight="750">Superimposed Wetted Cross-Sections (Centered at Water Surface)</text>
          <line x1="65" y1="${wsY}" x2="475" y2="${wsY}" stroke="${pal.grid}" stroke-width="1.5"/>
          <text x="72" y="${wsY - 8}" fill="${pal.sub}" font-size="12">Water Surface (0.00 m depth)</text>
          ${shapes}
          <text x="270" y="${wsY + 48}" text-anchor="middle" fill="#0284c7" font-size="12" font-weight="750">Site B: 2.60 × 0.106 m (0.276 m²)</text>
          <text x="270" y="${wsY + 124}" text-anchor="middle" fill="#dc2626" font-size="12" font-weight="750">Site A: 4.67 × 0.382 m (1.783 m²)</text>
          <text x="270" y="${wsY + 162}" text-anchor="middle" fill="#1d4ed8" font-size="12.5" font-weight="800">Site C: 4.90 × 0.496 m (2.430 m² · 8.8× Site B)</text>
          <text x="270" y="256" text-anchor="middle" fill="${pal.sub}" font-size="12">Consistent scale across all three channels (click any outline to focus)</text>
        </svg>
      `;
    }

    // Right SVG: Comparative Bars (Area, Velocity, Discharge)
    const W2 = 540, H2 = 275;
    const metrics = [
      { title: "Cross-Section Area (m²)", key: "area_m2", max: 2.6, fmt: (v) => v.toFixed(3), unit: "m²" },
      { title: "Mean Velocity (m/s)", key: "velocity_ms", max: 0.33, fmt: (v) => v.toFixed(3), unit: "m/s" },
      { title: "River Discharge Q (m³/s)", key: "discharge_m3s", max: 0.72, fmt: (v) => v.toFixed(3), unit: "m³/s" },
    ];
    let barsHtml = "";
    metrics.forEach((m, mi) => {
      const gx = 16 + mi * 174;
      barsHtml += `<text x="${gx + 80}" y="26" text-anchor="middle" fill="${pal.ink}" font-size="12.5" font-weight="750">${m.title}</text>`;
      barsHtml += `<line x1="${gx + 8}" y1="228" x2="${gx + 154}" y2="228" stroke="${pal.grid}" stroke-width="1.2"/>`;
      sites.forEach((s, si) => {
        const val = s[m.key];
        const bh = Math.max(8, (val / m.max) * 162);
        const bx = gx + 18 + si * 46;
        const by = 228 - bh;
        const col = SITE_COLS[s.id];
        const dim = selectedSiteId && selectedSiteId !== s.id ? 0.3 : 0.92;
        barsHtml += `
          <g class="stat-pick" data-site-pick="${s.id}" style="cursor:pointer;opacity:${dim}">
            <rect x="${bx}" y="${by.toFixed(1)}" width="34" height="${bh.toFixed(1)}" rx="5" fill="${col}" stroke="${selectedSiteId === s.id ? "#facc15" : "none"}" stroke-width="2.5"/>
            <text x="${bx + 17}" y="${(by - 6).toFixed(1)}" text-anchor="middle" fill="${pal.ink}" font-size="12" font-weight="750">${m.fmt(val)}</text>
            <text x="${bx + 17}" y="246" text-anchor="middle" fill="${col}" font-size="12" font-weight="800">${s.id}</text>
          </g>
        `;
      });
    });
    const barsSvg = `
      <svg viewBox="0 0 ${W2} ${H2}" width="100%" style="display:block;border-radius:8px;background:${pal.bg};border:1px solid ${pal.grid}" role="img" aria-label="Area, velocity, and discharge comparison bars">
        ${barsHtml}
        <text x="${W2 / 2}" y="266" text-anchor="middle" fill="${pal.sub}" font-size="12">Site B has fastest velocity (0.291 m/s) but smallest area &amp; Q; Site C surges 8.2× after Pak Kong joins</text>
      </svg>
    `;

    return `
      <div class="stat-grid-2">
        <div class="stat-subcard"><h3>Channel Cross-Section Geometry</h3>${xsecSvg}</div>
        <div class="stat-subcard"><h3>Area, Velocity &amp; Discharge Comparison</h3>${barsSvg}</div>
      </div>
    `;
  }

  function renderBedloadDiagram(sites, pal) {
    document.getElementById("statSubcontrols").innerHTML =
      `<span>All <strong>9 individual bedload clasts</strong> (Samples 1&ndash;3 at A, 7&ndash;9 at B, 4&ndash;6 at C) &middot; Click any stone or range column to inspect and jump on map.</span>`;

    // Left SVG: Max vs Min Length Scatter Plot + Aspect Ratio Lines
    const W1 = 540, H1 = 290;
    const L = 52, R = 20, T = 28, B = 42;
    const PW = W1 - L - R, PH = H1 - T - B;
    const maxX = 13.0, maxY = 7.5;
    const xOf = (v) => L + (v / maxX) * PW;
    const yOf = (v) => T + (1 - v / maxY) * PH;

    let grid = "";
    [2, 4, 6, 8, 10, 12].forEach((x) => {
      grid += `<line x1="${xOf(x).toFixed(1)}" y1="${T}" x2="${xOf(x).toFixed(1)}" y2="${H1 - B}" stroke="${pal.grid}" stroke-dasharray="3,3" stroke-width="0.9"/>`;
      grid += `<text x="${xOf(x).toFixed(1)}" y="${H1 - B + 16}" text-anchor="middle" fill="${pal.sub}" font-size="12">${x}</text>`;
    });
    [2, 4, 6].forEach((y) => {
      grid += `<line x1="${L}" y1="${yOf(y).toFixed(1)}" x2="${W1 - R}" y2="${yOf(y).toFixed(1)}" stroke="${pal.grid}" stroke-dasharray="3,3" stroke-width="0.9"/>`;
      grid += `<text x="${L - 8}" y="${(yOf(y) + 4).toFixed(1)}" text-anchor="end" fill="${pal.sub}" font-size="12">${y}</text>`;
    });

    // Reference elongation ratio lines (1:1 equant, 2:1, 4:1 platy)
    const refLines = [
      { ratio: 1, xEnd: 7.5, yEnd: 7.5, lbl: "1:1 (Equant)", lx: xOf(6.8), ly: yOf(7.1) },
      { ratio: 2, xEnd: 13.0, yEnd: 6.5, lbl: "2:1", lx: xOf(12.2), ly: yOf(6.2) },
      { ratio: 4, xEnd: 13.0, yEnd: 3.25, lbl: "4:1 (Elongated)", lx: xOf(11.3), ly: yOf(3.45) },
    ].map((r) => `
      <line x1="${xOf(0)}" y1="${yOf(0)}" x2="${xOf(r.xEnd).toFixed(1)}" y2="${yOf(r.yEnd).toFixed(1)}" stroke="${pal.sub}" stroke-dasharray="5,4" stroke-width="1" opacity="0.55"/>
      <text x="${r.lx.toFixed(1)}" y="${r.ly.toFixed(1)}" fill="${pal.sub}" font-size="12" opacity="0.85">${r.lbl}</text>
    `).join("");

    // Mean crosshairs + individual stones
    let stonesSvg = "";
    sites.forEach((s) => {
      const col = SITE_COLS[s.id];
      const dim = selectedSiteId && selectedSiteId !== s.id ? 0.28 : 1;
      const mx = xOf(s.bedload_max_cm), my = yOf(s.bedload_min_cm);
      stonesSvg += `
        <g style="opacity:${dim}">
          <line x1="${mx - 8}" y1="${my}" x2="${mx + 8}" y2="${my}" stroke="${col}" stroke-width="2"/>
          <line x1="${mx}" y1="${my - 8}" x2="${mx}" y2="${my + 8}" stroke="${col}" stroke-width="2"/>
        </g>
      `;
      (s.bedload_clasts || []).forEach((c) => {
        const cx = xOf(c.max_cm), cy = yOf(c.min_cm);
        const rad = 5 + c.roundness * 1.1;
        const isClast = selectedClastSample === c.sample;
        const lblDx = c.sample === 3 ? 12 : c.sample === 1 ? -14 : 11;
        const lblDy = c.sample === 6 ? 14 : -8;
        stonesSvg += `
          <g class="clast-pick" data-site-pick="${s.id}" data-clast="${c.sample}" style="cursor:pointer;opacity:${dim}">
            <circle cx="${cx.toFixed(1)}" cy="${cy.toFixed(1)}" r="${rad.toFixed(1)}" fill="${col}" fill-opacity="0.85" stroke="${isClast ? "#facc15" : "#ffffff"}" stroke-width="${isClast ? 3 : 2}"/>
            <text x="${(cx + lblDx).toFixed(1)}" y="${(cy + lblDy).toFixed(1)}" fill="${pal.ink}" font-size="12" font-weight="700">S${c.sample}</text>
          </g>
        `;
      });
    });

    const scatterSvg = `
      <svg viewBox="0 0 ${W1} ${H1}" width="100%" style="display:block;border-radius:8px;background:${pal.bg};border:1px solid ${pal.grid}" role="img" aria-label="Bedload max length vs min length scatter plot">
        ${grid}
        ${refLines}
        <rect x="${L}" y="${T}" width="${PW}" height="${PH}" fill="none" stroke="${pal.grid}" stroke-width="1.2"/>
        ${stonesSvg}
        <text x="${L + PW / 2}" y="${H1 - 6}" text-anchor="middle" fill="${pal.sub}" font-size="12">Max Clast Length (cm) · + = Site Mean · Bubble size = Roundness</text>
        <text x="16" y="${T + PH / 2}" text-anchor="middle" fill="${pal.sub}" font-size="12" transform="rotate(-90 16 ${T + PH / 2})">Min Length (cm)</text>
      </svg>
    `;

    // Right SVG: Mean & Min-Max Range Plot + Power's Roundness
    const W2 = 540, H2 = 290;
    let rangeSvg = "";
    // Left half: Max Length Range (0..13 cm)
    const yScale = (cm) => 228 - (cm / 13.0) * 175;
    [0, 4, 8, 12].forEach((cm) => {
      const yy = yScale(cm).toFixed(1);
      rangeSvg += `<line x1="42" y1="${yy}" x2="262" y2="${yy}" stroke="${pal.grid}" stroke-dasharray="3,3" stroke-width="0.9"/>`;
      rangeSvg += `<text x="36" y="${Number(yy) + 4}" text-anchor="end" fill="${pal.sub}" font-size="12">${cm}</text>`;
    });
    rangeSvg += `<text x="152" y="24" text-anchor="middle" fill="${pal.ink}" font-size="12.5" font-weight="750">Max Length Mean &amp; Range (cm)</text>`;
    sites.forEach((s, i) => {
      const col = SITE_COLS[s.id];
      const dim = selectedSiteId && selectedSiteId !== s.id ? 0.3 : 1;
      const vals = (s.bedload_clasts || []).map((c) => c.max_cm);
      const lo = Math.min(...vals), hi = Math.max(...vals), mean = s.bedload_max_cm;
      const cx = 82 + i * 66;
      rangeSvg += `
        <g class="stat-pick" data-site-pick="${s.id}" style="cursor:pointer;opacity:${dim}">
          <line x1="${cx}" y1="${yScale(lo).toFixed(1)}" x2="${cx}" y2="${yScale(hi).toFixed(1)}" stroke="${col}" stroke-width="4" stroke-linecap="round"/>
          <circle cx="${cx}" cy="${yScale(lo).toFixed(1)}" r="4.5" fill="${col}"/>
          <circle cx="${cx}" cy="${yScale(hi).toFixed(1)}" r="4.5" fill="${col}"/>
          <rect x="${cx - 11}" y="${(yScale(mean) - 5).toFixed(1)}" width="22" height="10" rx="3" fill="${col}" stroke="#ffffff" stroke-width="1.5"/>
          <text x="${cx}" y="${(yScale(hi) - 10).toFixed(1)}" text-anchor="middle" fill="${col}" font-size="12" font-weight="800">${mean.toFixed(2)}</text>
          <text x="${cx}" y="250" text-anchor="middle" fill="${col}" font-size="12" font-weight="800">Site ${s.id}</text>
        </g>
      `;
    });

    // Right half: Power's Roundness (1..6)
    const rScale = (r) => 228 - (r / 6.0) * 175;
    [1, 2, 3, 4, 5, 6].forEach((r) => {
      const yy = rScale(r).toFixed(1);
      rangeSvg += `<line x1="308" y1="${yy}" x2="520" y2="${yy}" stroke="${pal.grid}" stroke-dasharray="3,3" stroke-width="0.9"/>`;
      rangeSvg += `<text x="302" y="${Number(yy) + 4}" text-anchor="end" fill="${pal.sub}" font-size="12">${r}</text>`;
    });
    rangeSvg += `<text x="414" y="24" text-anchor="middle" fill="${pal.ink}" font-size="12.5" font-weight="750">Power&rsquo;s Roundness (1–6)</text>`;
    sites.forEach((s, i) => {
      const col = SITE_COLS[s.id];
      const dim = selectedSiteId && selectedSiteId !== s.id ? 0.3 : 1;
      const vals = (s.bedload_clasts || []).map((c) => c.roundness);
      const lo = Math.min(...vals), hi = Math.max(...vals), mean = s.roundness;
      const cx = 346 + i * 66;
      rangeSvg += `
        <g class="stat-pick" data-site-pick="${s.id}" style="cursor:pointer;opacity:${dim}">
          <line x1="${cx}" y1="${rScale(lo).toFixed(1)}" x2="${cx}" y2="${rScale(hi).toFixed(1)}" stroke="${col}" stroke-width="4" stroke-linecap="round"/>
          <circle cx="${cx}" cy="${rScale(lo).toFixed(1)}" r="4.5" fill="${col}"/>
          <circle cx="${cx}" cy="${rScale(hi).toFixed(1)}" r="4.5" fill="${col}"/>
          <rect x="${cx - 11}" y="${(rScale(mean) - 5).toFixed(1)}" width="22" height="10" rx="3" fill="${col}" stroke="#ffffff" stroke-width="1.5"/>
          <text x="${cx}" y="${(rScale(hi) - 10).toFixed(1)}" text-anchor="middle" fill="${col}" font-size="12" font-weight="800">${mean.toFixed(2)}</text>
          <text x="${cx}" y="250" text-anchor="middle" fill="${col}" font-size="12" font-weight="800">Site ${s.id}</text>
        </g>
      `;
    });

    const rightSvg = `
      <svg viewBox="0 0 ${W2} ${H2}" width="100%" style="display:block;border-radius:8px;background:${pal.bg};border:1px solid ${pal.grid}" role="img" aria-label="Bedload size and roundness range comparison">
        ${rangeSvg}
        <text x="${W2 / 2}" y="276" text-anchor="middle" fill="${pal.sub}" font-size="12">Vertical whisker = min–max spread (n=3) · Wide rectangle = site mean</text>
      </svg>
    `;

    return `
      <div class="stat-grid-2">
        <div class="stat-subcard"><h3>Individual Clasts (Max vs. Min Length)</h3>${scatterSvg}</div>
        <div class="stat-subcard"><h3>Size &amp; Power&rsquo;s Roundness Spread</h3>${rightSvg}</div>
      </div>
    `;
  }

  function renderWaterDiagram(sites, pal) {
    document.getElementById("statSubcontrols").innerHTML =
      `<span>Physicochemical longitudinal comparison across Sites A (11:07) &rarr; B (12:08) &rarr; C (12:19 HKT). Click any point or bar to focus site.</span>`;

    const panels = [
      { title: "Water Temperature (°C)", key: "temp_c", min: 19.5, max: 21.2, ref: null, refLbl: "", fmt: (v) => v.toFixed(1) + "°C", type: "line" },
      { title: "Dissolved Oxygen (%)", key: "do_pct", min: 60, max: 175, ref: 100, refLbl: "100% sat.", fmt: (v) => v.toFixed(1) + "%", type: "bar" },
      { title: "pH Value (Alkaline → Neutral)", key: "ph", min: 6.5, max: 9.6, ref: 7.0, refLbl: "pH 7.0 neutral", fmt: (v) => v.toFixed(2), type: "line" },
      { title: "Conductivity (EC) & Floating Matter", key: "ec", min: 0, max: 0.10, ref: null, refLbl: "", fmt: (v) => v.toFixed(2), type: "bar" },
    ];

    const W = 520, H = 205;
    const cardsHtml = panels.map((pn) => {
      const L = 52, R = 28, T = 26, B = 36;
      const PW = W - L - R, PH = H - T - B;
      const xs = [L + PW * 0.16, L + PW * 0.50, L + PW * 0.84];
      const yOf = (v) => T + (1 - (v - pn.min) / (pn.max - pn.min)) * PH;

      let refHtml = "";
      if (pn.ref != null) {
        const ry = yOf(pn.ref).toFixed(1);
        refHtml = `<line x1="${L}" y1="${ry}" x2="${W - R}" y2="${ry}" stroke="#10b981" stroke-dasharray="5,4" stroke-width="1.4"/>
                   <text x="${W - R}" y="${Number(ry) - 5}" text-anchor="end" fill="#10b981" font-size="12" font-weight="700">${pn.refLbl}</text>`;
      }

      let body = "";
      if (pn.type === "line") {
        const pts = sites.map((s, i) => `${xs[i].toFixed(1)},${yOf(s[pn.key]).toFixed(1)}`).join(" ");
        body += `<polyline points="${pts}" fill="none" stroke="${pal.ink}" stroke-width="2.5" opacity="0.65"/>`;
        sites.forEach((s, i) => {
          const col = SITE_COLS[s.id];
          const dim = selectedSiteId && selectedSiteId !== s.id ? 0.3 : 1;
          const cy = yOf(s[pn.key]);
          body += `
            <g class="stat-pick" data-site-pick="${s.id}" style="cursor:pointer;opacity:${dim}">
              <circle cx="${xs[i].toFixed(1)}" cy="${cy.toFixed(1)}" r="7.5" fill="${col}" stroke="${selectedSiteId === s.id ? "#facc15" : "#ffffff"}" stroke-width="2.5"/>
              <text x="${xs[i].toFixed(1)}" y="${(cy - 12).toFixed(1)}" text-anchor="middle" fill="${pal.ink}" font-size="12.5" font-weight="750">${pn.fmt(s[pn.key])}</text>
              <text x="${xs[i].toFixed(1)}" y="${H - 12}" text-anchor="middle" fill="${col}" font-size="12" font-weight="800">Site ${s.id}</text>
            </g>
          `;
        });
      } else {
        sites.forEach((s, i) => {
          const col = SITE_COLS[s.id];
          const dim = selectedSiteId && selectedSiteId !== s.id ? 0.3 : 0.92;
          const topY = yOf(s[pn.key]);
          const botY = H - B;
          const bh = Math.max(8, botY - topY);
          const extra = pn.key === "ec" ? ` (FM:${s.floating_matter})` : "";
          body += `
            <g class="stat-pick" data-site-pick="${s.id}" style="cursor:pointer;opacity:${dim}">
              <rect x="${(xs[i] - 28).toFixed(1)}" y="${topY.toFixed(1)}" width="56" height="${bh.toFixed(1)}" rx="5" fill="${col}" stroke="${selectedSiteId === s.id ? "#facc15" : "none"}" stroke-width="2.5"/>
              <text x="${xs[i].toFixed(1)}" y="${(topY - 7).toFixed(1)}" text-anchor="middle" fill="${pal.ink}" font-size="12" font-weight="750">${pn.fmt(s[pn.key])}${extra}</text>
              <text x="${xs[i].toFixed(1)}" y="${H - 12}" text-anchor="middle" fill="${col}" font-size="12" font-weight="800">Site ${s.id}</text>
            </g>
          `;
        });
      }

      const svg = `
        <svg viewBox="0 0 ${W} ${H}" width="100%" style="display:block;border-radius:8px;background:${pal.bg};border:1px solid ${pal.grid}" role="img" aria-label="${esc(pn.title)}">
          <line x1="${L}" y1="${T}" x2="${L}" y2="${H - B}" stroke="${pal.grid}" stroke-width="1.2"/>
          <line x1="${L}" y1="${H - B}" x2="${W - R}" y2="${H - B}" stroke="${pal.grid}" stroke-width="1.2"/>
          ${refHtml}
          ${body}
        </svg>
      `;
      return `<div class="stat-subcard"><h3>${pn.title}</h3>${svg}</div>`;
    }).join("");

    return `
      <div class="stat-grid-2">${cardsHtml}</div>
      <div class="stat-chips">
        <span class="stat-chip"><strong>Phosphorous:</strong> 0.05 mg/L (all sites)</span>
        <span class="stat-chip"><strong>Ammonia / Nitrate:</strong> 0.005 mg/L (all sites)</span>
        <span class="stat-chip"><strong>Salinity:</strong> 0 ppt freshwater (all sites above Site D)</span>
        <span class="stat-chip stat-chip-warn"><strong>Turbidity caveat:</strong> Recorded as <code>1</code> across all sites; photos confirm clear water (likely rubric L1/L4 scale-inversion).</span>
      </div>
    `;
  }

  function renderRadarDiagram(sites, pal) {
    const subctl = document.getElementById("statSubcontrols");
    subctl.innerHTML = `
      <span>Toggle sites to isolate pairwise comparisons (values normalized to max observed = 100%):</span>
      <div style="display:flex;gap:12px;align-items:center;flex-wrap:wrap">
        ${["A", "B", "C"].map((id) => `
          <label style="display:inline-flex;align-items:center;gap:5px;cursor:pointer;font-weight:750;color:${SITE_COLS[id]}">
            <input type="checkbox" class="radar-chk" value="${id}" ${radarSites[id] ? "checked" : ""} style="accent-color:${SITE_COLS[id]}" />
            Site ${id}
          </label>
        `).join("")}
      </div>
    `;
    subctl.querySelectorAll(".radar-chk").forEach((chk) => {
      chk.addEventListener("change", () => {
        radarSites[chk.value] = chk.checked;
        renderStatStudio();
      });
    });

    const axes = [
      { key: "discharge_m3s", label: "Discharge Q", max: 0.658638, fmt: (s) => s.discharge_m3s.toFixed(3) + " m³/s" },
      { key: "area_m2", label: "Area A", max: 2.4304, fmt: (s) => s.area_m2.toFixed(3) + " m²" },
      { key: "velocity_ms", label: "Velocity v", max: 0.291, fmt: (s) => s.velocity_ms.toFixed(3) + " m/s" },
      { key: "bedload_max_cm", label: "Bedload Size", max: 9.23, fmt: (s) => s.bedload_max_cm.toFixed(2) + " cm" },
      { key: "roundness", label: "Roundness", max: 4.17, fmt: (s) => "R " + s.roundness.toFixed(2) },
      { key: "do_pct", label: "DO %", max: 159.7, fmt: (s) => s.do_pct.toFixed(1) + "%" },
    ];

    const W = 540, H = 310, cx = 270, cy = 158, R = 106;
    let rings = "";
    [0.25, 0.5, 0.75, 1.0].forEach((f) => {
      const pts = axes.map((_, i) => {
        const ang = -Math.PI / 2 + (i * 2 * Math.PI) / axes.length;
        return `${(cx + Math.cos(ang) * R * f).toFixed(1)},${(cy + Math.sin(ang) * R * f).toFixed(1)}`;
      }).join(" ");
      rings += `<polygon points="${pts}" fill="none" stroke="${pal.grid}" stroke-width="1"/>`;
    });

    let axisLines = "";
    axes.forEach((ax, i) => {
      const ang = -Math.PI / 2 + (i * 2 * Math.PI) / axes.length;
      const x2 = cx + Math.cos(ang) * R;
      const y2 = cy + Math.sin(ang) * R;
      const lx = cx + Math.cos(ang) * (R + 24);
      const ly = cy + Math.sin(ang) * (R + 20);
      const anchor = Math.abs(Math.cos(ang)) < 0.2 ? "middle" : Math.cos(ang) > 0 ? "start" : "end";
      axisLines += `<line x1="${cx}" y1="${cy}" x2="${x2.toFixed(1)}" y2="${y2.toFixed(1)}" stroke="${pal.grid}" stroke-width="1"/>`;
      axisLines += `<text x="${lx.toFixed(1)}" y="${(ly + 4).toFixed(1)}" text-anchor="${anchor}" fill="${pal.ink}" font-size="12" font-weight="750">${ax.label}</text>`;
    });

    let polys = "";
    sites.forEach((s) => {
      if (!radarSites[s.id]) return;
      const col = SITE_COLS[s.id];
      const dim = selectedSiteId && selectedSiteId !== s.id ? 0.25 : 1;
      const pts = axes.map((ax, i) => {
        const frac = s[ax.key] / ax.max;
        const ang = -Math.PI / 2 + (i * 2 * Math.PI) / axes.length;
        return [(cx + Math.cos(ang) * R * frac), (cy + Math.sin(ang) * R * frac)];
      });
      const polyStr = pts.map((p) => `${p[0].toFixed(1)},${p[1].toFixed(1)}`).join(" ");
      polys += `
        <g class="stat-pick" data-site-pick="${s.id}" style="cursor:pointer;opacity:${dim}">
          <polygon points="${polyStr}" fill="${col}" fill-opacity="0.18" stroke="${col}" stroke-width="${selectedSiteId === s.id ? 3.5 : 2.4}"/>
          ${pts.map((p) => `<circle cx="${p[0].toFixed(1)}" cy="${p[1].toFixed(1)}" r="4.5" fill="${col}" stroke="#ffffff" stroke-width="1.5"/>`).join("")}
        </g>
      `;
    });

    const radarSvg = `
      <svg viewBox="0 0 ${W} ${H}" width="100%" style="display:block;border-radius:8px;background:${pal.bg};border:1px solid ${pal.grid}" role="img" aria-label="6-variable normalized radar comparison">
        ${rings}
        ${axisLines}
        ${polys}
      </svg>
    `;

    const tableRows = axes.map((ax) => `
      <tr>
        <td><strong>${ax.label}</strong></td>
        <td style="color:${SITE_COLS.A}">${ax.fmt(sites[0])} <small>(${Math.round((sites[0][ax.key] / ax.max) * 100)}%)</small></td>
        <td style="color:${SITE_COLS.B}">${ax.fmt(sites[1])} <small>(${Math.round((sites[1][ax.key] / ax.max) * 100)}%)</small></td>
        <td style="color:${SITE_COLS.C}">${ax.fmt(sites[2])} <small>(${Math.round((sites[2][ax.key] / ax.max) * 100)}%)</small></td>
      </tr>
    `).join("");

    return `
      <div class="stat-grid-2">
        <div class="stat-subcard"><h3>6-Variable Normalized Profile</h3>${radarSvg}</div>
        <div class="stat-subcard">
          <h3>Exact Values &amp; % of Peak</h3>
          <table class="bradshaw-table">
            <thead><tr><th>Variable</th><th>Site A</th><th>Site B</th><th>Site C</th></tr></thead>
            <tbody>${tableRows}</tbody>
          </table>
        </div>
      </div>
    `;
  }

  function renderBradshawScorecard(sites, pal) {
    document.getElementById("statSubcontrols").innerHTML =
      `<span>Comparing textbook <strong>Bradshaw Fluvial Model</strong> expectations against observed Tai Chung Hau field data across Sites A &rarr; B &rarr; C.</span>`;

    const rows = [
      ["River Discharge (Q)", "Increases downstream", "0.239 → 0.080 → 0.659 m³/s", "Confluence Step", "st-step", "Dips slightly at shallow Site B (possible water abstraction/loss), then jumps 8.2× at Site C below the Pak Kong confluence."],
      ["Channel Width & Depth", "Increase downstream", "W: 4.67 → 2.60 → 4.90 m · d: 0.38 → 0.11 → 0.50 m", "Confluence Step", "st-step", "Site B is a narrow riffle contraction (0.276 m²), then Site C expands to max width (4.90 m) and depth (0.496 m)."],
      ["Mean Velocity (v)", "Increases gently downstream", "0.134 → 0.291 → 0.271 m/s", "Matches A→C (Roughness)", "st-match", "Doubles downstream of Site A because boulder roughness in Site A's step-pool slows flow; Site C stays brisk despite gentle slope."],
      ["Bedload Particle Size", "Decreases downstream (attrition)", "Max: 4.73 → 9.23 → 7.73 cm", "Sampling Anomaly", "st-anom", "Immobile boulders at Site A could not be lifted with calipers, biasing sampling toward small interstitial gravel between boulders."],
      ["Bedload Roundness", "Increases downstream", "3.67 → 4.17 → 3.33 (Power's 1–6)", "Mixed / Local Input", "st-anom", "Rises A→B via attrition (3.67 → 4.17), then dips at Site C (3.33) due to angular highway/embankment debris or Pak Kong tributary clasts."],
      ["Dissolved Oxygen & Temp", "Temp rises; DO moderates", "20.0 → 20.6 → 20.8 °C · DO: 159.7 → 94.1 → 93.8%", "Matches Theory", "st-match", "Turbulent cascades aerate Site A to 159.7%; reduced shade + midday heating warm water +0.8 °C toward Site C."],
    ];

    return `
      <div class="matrix-table-wrap">
        <table class="bradshaw-table">
          <thead>
            <tr>
              <th>Fluvial Variable</th>
              <th>Bradshaw Model</th>
              <th>Observed (A &rarr; B &rarr; C)</th>
              <th>Fit Status</th>
              <th>On-Site Explanation (HKDSE Evaluation)</th>
            </tr>
          </thead>
          <tbody>
            ${rows.map((r) => `
              <tr>
                <td><strong>${r[0]}</strong></td>
                <td>${r[1]}</td>
                <td><code>${r[2]}</code></td>
                <td><span class="st-badge ${r[4]}">${r[3]}</span></td>
                <td>${r[5]}</td>
              </tr>
            `).join("")}
          </tbody>
        </table>
      </div>
    `;
  }

  function renderStatStudio() {
    const stage = document.getElementById("statStage");
    if (!stage || !sitesData) return;
    const sites = siteList();
    const pal = themePalette();

    let html = "";
    if (activeStatTab === "hydro") html = renderHydroDiagram(sites, pal);
    else if (activeStatTab === "bedload") html = renderBedloadDiagram(sites, pal);
    else if (activeStatTab === "water") html = renderWaterDiagram(sites, pal);
    else if (activeStatTab === "radar") html = renderRadarDiagram(sites, pal);
    else html = renderBradshawScorecard(sites, pal);

    stage.innerHTML = html;
    renderDefaultReadout(sites);

    stage.querySelectorAll("[data-site-pick]").forEach((el) => {
      el.addEventListener("click", () => {
        if (el.dataset.clast) {
          selectedClastSample = Number(el.dataset.clast);
        } else {
          selectedClastSample = null;
        }
        setSiteFocus(el.dataset.sitePick, true);
      });
    });
  }

  // --------------------------------------------------------- Control Wiring
  document.querySelectorAll('input[name="basemap"]').forEach((radio) => {
    radio.addEventListener("change", () => {
      if (radio.checked) {
        activeBasemap = radio.value;
        applyBasemap();
      }
    });
  });

  function syncOverlays() {
    const toggle = (id, layer) => {
      const checked = document.getElementById(id).checked;
      if (checked && !map.hasLayer(layer)) map.addLayer(layer);
      if (!checked && map.hasLayer(layer)) map.removeLayer(layer);
    };
    toggle("ly-sites", gSites);
    toggle("ly-streams", gStreams);
    toggle("ly-anchors", gAnchors);
    toggle("ly-roads", gRoads);
    toggle("ly-contours", gContours);
    toggle("ly-relief", reliefOverlay);
  }

  ["ly-sites", "ly-streams", "ly-anchors", "ly-roads", "ly-contours", "ly-relief"].forEach((id) => {
    document.getElementById(id).addEventListener("change", syncOverlays);
  });

  const opSlider = document.getElementById("reliefOpacity");
  const opVal = document.getElementById("opacityVal");
  opSlider.addEventListener("input", () => {
    const v = Number(opSlider.value) / 100;
    opVal.textContent = `${opSlider.value}%`;
    reliefOverlay.setOpacity(v);
  });

  document.querySelectorAll(".lens-bar [data-lens]").forEach((btn) => {
    btn.addEventListener("click", () => {
      currentLens = btn.dataset.lens;
      document.querySelectorAll(".lens-bar [data-lens]").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      document.getElementById("ly-sites").checked = true;
      syncOverlays();
      renderSitesLayer();
      if (currentLens === "discharge" || currentLens === "velocity") setStatTab("hydro");
      else if (currentLens === "bedload") setStatTab("bedload");
      else if (currentLens === "water") setStatTab("water");
    });
  });

  document.querySelectorAll(".lens-bar [data-zoom]").forEach((btn) => {
    btn.addEventListener("click", () => {
      const z = btn.dataset.zoom;
      if (z === "A" || z === "B" || z === "C") {
        setSiteFocus(z, true);
      } else {
        if (z === "all") setSiteFocus("all", false);
        zoomToTarget(z);
      }
    });
  });

  document.querySelectorAll(".stat-tab").forEach((btn) => {
    btn.addEventListener("click", () => setStatTab(btn.dataset.statTab));
  });

  document.querySelectorAll(".focus-pill").forEach((btn) => {
    btn.addEventListener("click", () => setSiteFocus(btn.dataset.focus, true));
  });

  loadAllData().catch((err) => console.error("Failed loading CP2 Tai Chung Hau GIS data:", err));
})();
