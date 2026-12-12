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
        const marker = L.marker(latlng, {
          icon: L.divIcon({
            className: "site-div-icon",
            html: `<div class="site-pin-badge" style="width:${ap.sz}px;height:${ap.sz}px;background:${ap.col};font-size:${ap.fontSize}px">${esc(ap.badge)}</div>`,
            iconSize: [ap.sz, ap.sz],
            iconAnchor: [ap.sz / 2, ap.sz / 2],
          }),
          zIndexOffset: p.id === "C" ? 600 : p.id === "B" ? 550 : 500,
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
    });
  });

  document.querySelectorAll(".lens-bar [data-zoom]").forEach((btn) => {
    btn.addEventListener("click", () => zoomToTarget(btn.dataset.zoom));
  });

  loadAllData().catch((err) => console.error("Failed loading CP2 Tai Chung Hau GIS data:", err));
})();
