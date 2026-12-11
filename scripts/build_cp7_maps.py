#!/usr/bin/env python3
"""
Build real-data geospatial layers, Web Mercator PNG overlays, vector GeoJSONs,
cursor probe grids, and interactive chart profiles for the HKDSE Geography CP7
(Climate Change) 5-Sphere Interactive GIS Maps:
  1. CP7 Global 5-Sphere Climate Change Impacts (maps/cp7-impacts/data/)
  2. CP7 Hong Kong Local 5-Sphere Climate Impacts (maps/cp7-hong-kong/data/)

Data sources:
  - NASA GISTEMP v4 Gridded Temperature Anomaly (2x2 deg NetCDF4)
  - NSIDC Sea Ice Index v4.0 (Sep 1979 vs Sep 2025 Polar Stereographic polygons)
  - Natural Earth 1:50m Glaciated Areas & 1:110m Countries
  - Northern Hemisphere Permafrost Zones (IPA/NSIDC via ArcGIS FeatureServer)
  - Global Warm-Water Coral Reefs (UNEP-WCMC via ArcGIS FeatureServer)
  - Our World in Data (OWID) Global CO2 & Greenhouse Gas Emissions dataset
  - Hong Kong LandsD <5m Lowland DTM, 267 DSD Flood Hazard Locations & CEDD/LandsD
    200m Landslide Susceptibility Grid (via davidtwmak-maker/NPLGIS)
  - Hong Kong Observatory (HKO) Urban vs Rural climate station benchmarks
"""

from __future__ import annotations

import csv
import gzip
import hashlib
import json
import math
import pathlib
import shutil
import time
import zipfile

import netCDF4
import numpy as np
import pyproj
import rasterio
import requests
import shapefile
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_bounds
from rasterio.warp import Resampling, reproject
from scipy.ndimage import binary_erosion, map_coordinates
from shapely.geometry import Polygon, box, mapping, shape

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = pathlib.Path("/tmp/cp7_raw_cache")
CACHE.mkdir(parents=True, exist_ok=True)

GLOB_OUT = ROOT / "maps" / "cp7-impacts" / "data"
HK_OUT = ROOT / "maps" / "cp7-hong-kong" / "data"
GLOB_OUT.mkdir(parents=True, exist_ok=True)
HK_OUT.mkdir(parents=True, exist_ok=True)

MAX_MERC = 20037508.342789244
SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "NPLGIS-CP7-Builder/1.0 (+https://github.com/davidtwmak-maker/hkdse-geo-cp1-7-revision)"})


def merc_x(lon: np.ndarray | float) -> np.ndarray | float:
    return np.asarray(lon, dtype=np.float64) * MAX_MERC / 180.0 if isinstance(lon, np.ndarray) else lon * MAX_MERC / 180.0


def merc_y(lat: np.ndarray | float) -> np.ndarray | float:
    lat_rad = np.radians(lat)
    return np.log(np.tan(np.pi / 4.0 + lat_rad / 2.0)) * MAX_MERC / np.pi


def inv_lon(x: np.ndarray) -> np.ndarray:
    return x * 180.0 / MAX_MERC


def inv_lat(y: np.ndarray) -> np.ndarray:
    return np.degrees(2.0 * np.arctan(np.exp(y * np.pi / MAX_MERC)) - np.pi / 2.0)


def build_mercator_grid(west: float, south: float, east: float, north: float, width: int):
    mx0, mx1 = merc_x(west), merc_x(east)
    my0, my1 = merc_y(south), merc_y(north)
    height = int(round(width * (my1 - my0) / (mx1 - mx0)))
    xs = np.linspace(mx0, mx1, width, endpoint=False) + (mx1 - mx0) / (2.0 * width)
    ys = np.linspace(my1, my0, height, endpoint=False) - (my1 - my0) / (2.0 * height)
    lons = inv_lon(xs)[None, :]
    lats = inv_lat(ys)[:, None]
    lon2d = np.broadcast_to(lons, (height, width))
    lat2d = np.broadcast_to(lats, (height, width))
    return height, lon2d, lat2d, (mx0, my0, mx1, my1)


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


def round_coords(coords, ndigits: int):
    if isinstance(coords, (int, float)):
        return round(coords, ndigits)
    return [round_coords(c, ndigits) for c in coords]


def write_geojson(path: pathlib.Path, features: list[dict], ndigits: int = 2):
    cleaned = []
    for f in features:
        g = f["geometry"]
        if hasattr(g, "geom_type"):
            g = mapping(g)
        g = {"type": g["type"], "coordinates": round_coords(g["coordinates"], ndigits)}
        cleaned.append({"type": "Feature", "properties": f["properties"], "geometry": g})
    fc = {"type": "FeatureCollection", "features": cleaned}
    path.write_text(json.dumps(fc, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"  wrote {path.relative_to(ROOT)} ({len(cleaned)} features, {path.stat().st_size // 1024} KB)")


def download_cached(url: str, filename: str, timeout: int = 90) -> pathlib.Path:
    p = CACHE / filename
    if p.exists() and p.stat().st_size > 0:
        return p
    print(f"  downloading {filename} ...")
    r = SESSION.get(url, timeout=timeout, stream=True)
    r.raise_for_status()
    tmp = p.with_suffix(p.suffix + ".tmp")
    with open(tmp, "wb") as f:
        for chunk in r.iter_content(chunk_size=1 << 16):
            if chunk:
                f.write(chunk)
    tmp.replace(p)
    return p


def query_arcgis_geojson(url: str, params: dict) -> dict:
    p = dict(params)
    p.setdefault("f", "geojson")
    p.setdefault("outSR", "4326")
    key = hashlib.md5((url + "|" + json.dumps(p, sort_keys=True)).encode()).hexdigest()[:16]
    cpath = CACHE / f"arcgis_{key}.json"
    if cpath.exists() and cpath.stat().st_size > 0:
        return json.loads(cpath.read_text(encoding="utf-8"))
    last_err = None
    for attempt in range(3):
        try:
            r = SESSION.get(url + "/query", params=p, timeout=60)
            r.raise_for_status()
            data = r.json()
            cpath.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
            return data
        except Exception as exc:
            last_err = exc
            print(f"  [retry {attempt+1}/3] {url} -> {exc}")
            time.sleep(1.5 * (attempt + 1))
    raise last_err


def clean_poly_4326(geom, clip_box, min_area: float = 0.05, tol: float = 0.15):
    """Clip geometry safely inside [-179.6, 179.6] and drop any polygon wrapping >180 deg across antimeridian."""
    if not geom.is_valid:
        geom = geom.buffer(0)
    inter = geom.intersection(clip_box)
    if inter.is_empty:
        return None
    parts = []
    candidates = [inter] if inter.geom_type == "Polygon" else list(getattr(inter, "geoms", []))
    for poly in candidates:
        if poly.geom_type != "Polygon" or poly.area < min_area:
            continue
        b = poly.bounds
        if b[2] - b[0] > 180.0:
            continue
        simp = poly.simplify(tol, preserve_topology=True)
        if not simp.is_empty and simp.area >= min_area:
            if simp.geom_type == "Polygon":
                parts.append(simp)
            elif simp.geom_type == "MultiPolygon":
                parts.extend([sp for sp in simp.geoms if sp.area >= min_area and (sp.bounds[2] - sp.bounds[0] <= 180.0)])
    if not parts:
        return None
    from shapely.geometry import MultiPolygon
    return parts[0] if len(parts) == 1 else MultiPolygon(parts)


# ===========================================================================
# PART 1: CP7 GLOBAL 5-SPHERE DATASET
# ===========================================================================
def build_cp7_global():
    print("\n=== Building CP7 Global 5-Sphere Dataset ===")
    WEST, SOUTH, EAST, NORTH = -180.0, -62.0, 180.0, 81.0
    WIDTH = 1440
    HEIGHT, lon2d, lat2d, merc_bounds = build_mercator_grid(WEST, SOUTH, EAST, NORTH, WIDTH)
    print(f"  Mercator grid: {WIDTH} x {HEIGHT}")

    # 1. ATMOSPHERIC: NASA GISTEMP v4 Temperature Anomaly
    nc_path = CACHE / "gistemp.nc"
    if not nc_path.exists():
        gz = download_cached("https://data.giss.nasa.gov/pub/gistemp/gistemp1200_GHCNv4_ERSSTv5.nc.gz", "gistemp.nc.gz", timeout=120)
        with gzip.open(gz, "rb") as fi, open(nc_path, "wb") as fo:
            shutil.copyfileobj(fi, fo)

    with netCDF4.Dataset(nc_path) as ds:
        lats_nc = np.asarray(ds["lat"][:], dtype=np.float64)   # -89..89 (90)
        lons_nc = np.asarray(ds["lon"][:], dtype=np.float64)   # -179..179 (180)
        ta = ds["tempanomaly"]
        # Last 120 months (~recent 10-yr average)
        recent = np.ma.filled(ta[-120:, :, :], np.nan).astype(np.float32)
        mean_10yr = np.nanmean(recent, axis=0)  # (90, 180)

        # Global annual mean time series (cos(lat) area-weighted, 12-month chunks from 1880)
        n_months = ta.shape[0]
        n_years = n_months // 12
        weights_lat = np.cos(np.radians(lats_nc))[:, None]
        annual_ts = []
        for yi in range(0, n_years, 5):  # 5-year steps + last year for compact crisp chart
            sl = np.ma.filled(ta[yi * 12:(yi + 1) * 12, :, :], np.nan).astype(np.float32)
            ann = np.nanmean(sl, axis=0)
            valid = np.isfinite(ann)
            if valid.any():
                w = np.where(valid, weights_lat, 0.0)
                val = float(np.sum(np.where(valid, ann * w, 0.0)) / np.sum(w))
                annual_ts.append({"year": 1880 + yi, "anom": round(val, 2)})
        # Also include very latest complete year
        last_yi = n_years - 1
        sl_last = np.ma.filled(ta[last_yi * 12:(last_yi + 1) * 12, :, :], np.nan).astype(np.float32)
        ann_last = np.nanmean(sl_last, axis=0)
        valid_last = np.isfinite(ann_last)
        if valid_last.any():
            w = np.where(valid_last, weights_lat, 0.0)
            val = float(np.sum(np.where(valid_last, ann_last * w, 0.0)) / np.sum(w))
            if not annual_ts or annual_ts[-1]["year"] != 1880 + last_yi:
                annual_ts.append({"year": 1880 + last_yi, "anom": round(val, 2)})

    # Wrap longitude cleanly (-181 .. +181) for seamless bilinear interpolation
    mean_wrapped = np.concatenate([mean_10yr[:, -1:], mean_10yr, mean_10yr[:, :1]], axis=1)
    # Fill any tiny high-latitude missing spots via nearest valid
    if not np.isfinite(mean_wrapped).all():
        from scipy.ndimage import distance_transform_edt
        valid = np.isfinite(mean_wrapped)
        idx = distance_transform_edt(~valid, return_distances=False, return_indices=True)
        mean_wrapped = mean_wrapped[tuple(idx)]

    row_f = (lat2d - lats_nc[0]) / 2.0
    col_f = (lon2d - (-181.0)) / 2.0
    anom_merc = map_coordinates(mean_wrapped, [row_f, col_f], order=1, mode="nearest")

    # Colorize smooth warming bins
    warm_stops = [
        (-0.5, hex_rgb("#93c5fd")),
        (0.2,  hex_rgb("#e0f2fe")),
        (0.7,  hex_rgb("#fef08a")),
        (1.2,  hex_rgb("#fdba74")),
        (1.8,  hex_rgb("#f97316")),
        (2.6,  hex_rgb("#dc2626")),
        (3.8,  hex_rgb("#7f1d1d")),
    ]
    xp = [s[0] for s in warm_stops]
    rgba = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(np.interp(anom_merc, xp, [s[1][0] for s in warm_stops]), 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(np.interp(anom_merc, xp, [s[1][1] for s in warm_stops]), 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(np.interp(anom_merc, xp, [s[1][2] for s in warm_stops]), 0, 255).astype(np.uint8)
    rgba[:, :, 3] = 195
    Image.fromarray(rgba, mode="RGBA").save(GLOB_OUT / "gistemp_warming.png", optimize=True)
    print(f"  wrote gistemp_warming.png ({(GLOB_OUT / 'gistemp_warming.png').stat().st_size // 1024} KB)")

    # Latitude vs Warming Anomaly profile (-60 to +80 every 2 deg)
    lat_profile = []
    for li, la in enumerate(lats_nc):
        if -61.0 <= la <= 81.0:
            row_vals = mean_10yr[li, :]
            v = row_vals[np.isfinite(row_vals)]
            if len(v):
                lat_profile.append({"lat": int(round(float(la))), "anom": round(float(np.mean(v)), 2)})

    arctic_mean = float(np.mean([p["anom"] for p in lat_profile if p["lat"] >= 70]))
    tropic_mean = float(np.mean([p["anom"] for p in lat_profile if -20 <= p["lat"] <= 20]))
    print(f"  [GISTEMP Assert] Arctic(>=70N)={arctic_mean:.2f}C, Tropics={tropic_mean:.2f}C, Ratio={arctic_mean/tropic_mean:.2f}x")
    assert arctic_mean > 2.5, f"Expected Arctic anomaly > 2.5C, got {arctic_mean}"
    assert 0.6 <= tropic_mean <= 1.5, f"Expected Tropical anomaly 0.6-1.5C, got {tropic_mean}"
    assert arctic_mean > 2.0 * tropic_mean, "Expected strong Arctic amplification (>2x)"

    # 2. HYDROLOGICAL: NSIDC v4.0 Arctic Sea Ice Retreat (1979 vs 2025)
    def load_nsidc_3413(year: str):
        zname = f"ice_{year}.zip"
        url = f"https://noaadata.apps.nsidc.org/NOAA/G02135/north/monthly/shapefiles/shp_extent/09_Sep/extent_N_{year}09_polygon_v4.0.zip"
        zpath = download_cached(url, zname, timeout=60)
        ex_dir = CACHE / f"ice_{year}"
        if not ex_dir.exists():
            with zipfile.ZipFile(zpath) as zf:
                zf.extractall(ex_dir)
        shp_file = next(ex_dir.glob("*.shp"))
        sf = shapefile.Reader(str(shp_file))
        geoms = [shape(sr.__geo_interface__) for sr in sf.shapes()]
        area_mkm2 = sum(g.area for g in geoms) / 1e12  # m^2 -> million km^2
        return geoms, area_mkm2

    geoms_1979, area_1979 = load_nsidc_3413("1979")
    geoms_2025, area_2025 = load_nsidc_3413("2025")
    pct_loss = round(100.0 * (area_1979 - area_2025) / area_1979, 1)
    print(f"  [NSIDC Assert] Sep 1979={area_1979:.2f} M km2, Sep 2025={area_2025:.2f} M km2 (-{pct_loss}%)")
    assert area_1979 > 6.0 and area_2025 < 5.2 and area_2025 < area_1979

    # Rasterize EPSG:3413 polygons onto an 800x800 polar grid, then sample onto top rows of EPSG:3857 grid
    P_EXT = 4200000.0
    P_SIZE = 900
    tr_3413 = from_bounds(-P_EXT, -P_EXT, P_EXT, P_EXT, P_SIZE, P_SIZE)
    m_1979_p = rasterize([(g, 1) for g in geoms_1979], out_shape=(P_SIZE, P_SIZE), transform=tr_3413, fill=0, dtype=np.uint8)
    m_2025_p = rasterize([(g, 1) for g in geoms_2025], out_shape=(P_SIZE, P_SIZE), transform=tr_3413, fill=0, dtype=np.uint8)

    # Only transform Mercator pixels with lat >= 52N
    north_rows = np.where(lat2d[:, 0] >= 52.0)[0]
    mx0, my0, mx1, my1 = merc_bounds
    xs_m = np.linspace(mx0, mx1, WIDTH, endpoint=False) + (mx1 - mx0) / (2.0 * WIDTH)
    ys_m = np.linspace(my1, my0, HEIGHT, endpoint=False) - (my1 - my0) / (2.0 * HEIGHT)
    mx_sub, my_sub = np.meshgrid(xs_m, ys_m[north_rows])

    tf_3857_to_3413 = pyproj.Transformer.from_crs("EPSG:3857", "EPSG:3413", always_xy=True)
    px_3413, py_3413 = tf_3857_to_3413.transform(mx_sub, my_sub)
    p_col = (px_3413 - (-P_EXT)) / (2.0 * P_EXT) * P_SIZE - 0.5
    p_row = (P_EXT - py_3413) / (2.0 * P_EXT) * P_SIZE - 0.5
    in_polar = (p_col >= 0) & (p_col < P_SIZE - 1) & (p_row >= 0) & (p_row < P_SIZE - 1)

    ice_79_sub = np.where(in_polar, map_coordinates(m_1979_p, [np.clip(p_row, 0, P_SIZE - 1), np.clip(p_col, 0, P_SIZE - 1)], order=0) > 0, False)
    ice_25_sub = np.where(in_polar, map_coordinates(m_2025_p, [np.clip(p_row, 0, P_SIZE - 1), np.clip(p_col, 0, P_SIZE - 1)], order=0) > 0, False)

    ice_rgba = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    lost_sub = ice_79_sub & (~ice_25_sub)
    edge79_sub = ice_79_sub & (~binary_erosion(ice_79_sub, iterations=2))
    edge25_sub = ice_25_sub & (~binary_erosion(ice_25_sub, iterations=1))

    # Color lost ice zone (Ice-Albedo feedback exposure!) in bright cyan-blue; remaining 2025 ice in glacier white
    sub_view = ice_rgba[north_rows, :, :]
    sub_view[lost_sub] = [2, 132, 199, 155]
    sub_view[ice_25_sub] = [240, 249, 255, 225]
    sub_view[edge79_sub] = [14, 116, 144, 240]
    sub_view[edge25_sub] = [3, 105, 161, 240]
    ice_rgba[north_rows, :, :] = sub_view

    Image.fromarray(ice_rgba, mode="RGBA").save(GLOB_OUT / "arctic_sea_ice.png", optimize=True)
    print(f"  wrote arctic_sea_ice.png ({(GLOB_OUT / 'arctic_sea_ice.png').stat().st_size // 1024} KB)")

    # 2b. HYDROLOGICAL: Land-Based Ice Sheets & Glaciers (Natural Earth 1:50m)
    glac_path = download_cached(
        "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_50m_glaciated_areas.geojson",
        "ne_50m_glaciated_areas.geojson",
    )
    with open(glac_path, encoding="utf-8") as f:
        glac_gj = json.load(f)
    clip_glob = box(-179.6, -61.8, 179.6, 80.8)
    land_ice_feats = []
    for ft in glac_gj["features"]:
        g = clean_poly_4326(shape(ft["geometry"]), clip_glob, min_area=0.06, tol=0.14)
        if g is None:
            continue
        cx, cy = g.centroid.x, g.centroid.y
        if cy > 58 and -75 < cx < -10:
            reg = "Greenland Ice Sheet"
        elif cy > 55 and (-175 <= cx <= -75 or 10 <= cx <= 105):
            reg = "Arctic / Alaskan / High-Latitude Glaciers"
        elif 25 <= cy <= 46 and 65 <= cx <= 105:
            reg = "High Mountain Asia (Himalayas & Tibetan Plateau)"
        elif cy < -38:
            reg = "Patagonian / Southern Icefields"
        else:
            reg = "Alpine / Tropical Mountain Glaciers"
        land_ice_feats.append({"geometry": g, "properties": {"region": reg}})
    write_geojson(GLOB_OUT / "land_ice.geojson", land_ice_feats, ndigits=2)

    # 3. LITHOLOGICAL: Northern Hemisphere Permafrost (Continuous & Discontinuous)
    clip_nh = box(-179.5, 25.0, 179.5, 80.8)
    pf_feats = []
    for lid, label in [(1, "Continuous Permafrost (90–100%)"), (2, "Discontinuous Permafrost (50–90%)")]:
        gj = query_arcgis_geojson(
            f"https://services7.arcgis.com/iFGeGXTAJXnjq0YN/arcgis/rest/services/Permafrost/FeatureServer/{lid}",
            {"where": "1=1", "outFields": "Type", "returnGeometry": "true", "maxAllowableOffset": "0.35"},
        )
        for ft in gj.get("features", []):
            if not ft.get("geometry"):
                continue
            g = clean_poly_4326(shape(ft["geometry"]), clip_nh, min_area=0.12, tol=0.25)
            if g is not None:
                pf_feats.append({"geometry": g, "properties": {"zone": label, "level": lid}})
    write_geojson(GLOB_OUT / "permafrost_nh.geojson", pf_feats, ndigits=2)

    # 4. BIOLOGICAL: Global Warm-Water Coral Reefs (UNEP-WCMC Coral Reefs of the World)
    coral_w_gj = query_arcgis_geojson(
        "https://services1.arcgis.com/AXaYBvnJsB5Q7sDF/arcgis/rest/services/Coral_Reefs_of_the_World/FeatureServer/0",
        {"where": "1=1", "outFields": "GRIDCODE", "returnGeometry": "true", "maxAllowableOffset": "0.15"},
    )
    buckets: dict[tuple[int, int], list[tuple[float, float]]] = {}
    for ft in coral_w_gj.get("features", []):
        geom_raw = ft.get("geometry")
        if not geom_raw:
            continue
        geom = shape(geom_raw)
        parts = list(geom.geoms) if hasattr(geom, "geoms") else [geom]
        for part in parts:
            c = part.centroid
            lon, lat = float(c.x), float(c.y)
            if lat < -35.0 or lat > 35.0 or lon < -180.0 or lon > 180.0:
                continue
            bx, by = int(math.floor(lon / 3.0)), int(math.floor(lat / 3.0))
            buckets.setdefault((bx, by), []).append((lon, lat))

    def coral_basin(lon: float, lat: float) -> str:
        if 140 <= lon <= 156 and -26 <= lat <= -9:
            return "Great Barrier Reef (Mass Bleaching Hotspot)"
        if 95 <= lon <= 145 and -12 <= lat <= 25:
            return "Coral Triangle & South China Sea"
        if 32 <= lon <= 44 and 12 <= lat <= 30:
            return "Red Sea Coral Reefs"
        if 32 <= lon < 95 and -26 <= lat <= 28:
            return "Indian Ocean, Persian Gulf & Maldives"
        if -95 <= lon <= -55 and 8 <= lat <= 28:
            return "Caribbean, Florida & Mesoamerican Reefs"
        return "Tropical Pacific Atoll Reefs"

    coral_feats = []
    basin_counts: dict[str, int] = {}
    for (_bx, _by), pts in sorted(buckets.items()):
        if len(pts) < 5:
            continue
        mlon = sum(p[0] for p in pts) / len(pts)
        mlat = sum(p[1] for p in pts) / len(pts)
        basin = coral_basin(mlon, mlat)
        basin_counts[basin] = basin_counts.get(basin, 0) + 1
        coral_feats.append({
            "geometry": {"type": "Point", "coordinates": [round(mlon, 2), round(mlat, 2)]},
            "properties": {
                "basin": basin,
                "sites": len(pts),
            },
        })

    expected_basins = {
        "Great Barrier Reef (Mass Bleaching Hotspot)",
        "Coral Triangle & South China Sea",
        "Red Sea Coral Reefs",
        "Indian Ocean, Persian Gulf & Maldives",
        "Caribbean, Florida & Mesoamerican Reefs",
        "Tropical Pacific Atoll Reefs",
    }
    found_basins = {f["properties"]["basin"] for f in coral_feats}
    print(f"  [Coral Assert] total_clusters={len(coral_feats)}, basins={basin_counts}")
    assert len(coral_feats) >= 100, f"Expected >= 100 global coral clusters, got {len(coral_feats)}"
    assert expected_basins.issubset(found_basins), f"Missing basins: {expected_basins - found_basins}"
    write_geojson(GLOB_OUT / "coral_reefs.geojson", coral_feats, ndigits=2)

    # 5. HUMAN: OWID CO2 Emissions joined to Natural Earth 110m Countries
    owid_csv = download_cached("https://raw.githubusercontent.com/owid/co2-data/master/owid-co2-data.csv", "owid-co2-data.csv", timeout=120)
    co2_by_iso: dict[str, dict] = {}
    with open(owid_csv, encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            iso = (row.get("iso_code") or "").strip()
            if len(iso) != 3:
                continue
            yr = int(row["year"]) if row.get("year") else 0
            if yr < 2019:
                continue
            cur = co2_by_iso.setdefault(iso, {"year": 0, "co2_pc": None, "co2_mt": None, "cum_gt": None})
            def fnum(k):
                v = row.get(k, "")
                return float(v) if v not in ("", None) else None
            pc, mt, cum = fnum("co2_per_capita"), fnum("co2"), fnum("cumulative_co2")
            if yr >= cur["year"]:
                cur["year"] = yr
                if pc is not None: cur["co2_pc"] = round(pc, 2)
                if mt is not None: cur["co2_mt"] = round(mt, 1)
                if cum is not None: cur["cum_gt"] = round(cum / 1000.0, 2)

    cty_path = download_cached(
        "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/ne_110m_admin_0_countries.geojson",
        "ne_110m_admin_0_countries.geojson",
    )
    with open(cty_path, encoding="utf-8") as f:
        cty_gj = json.load(f)
    co2_feats = []
    for ft in cty_gj["features"]:
        pr = ft["properties"]
        iso = pr.get("ISO_A3")
        if not iso or iso == "-99":
            iso = pr.get("ADM0_A3") or pr.get("SOV_A3") or ""
        name = pr.get("NAME_EN") or pr.get("NAME") or pr.get("ADMIN") or iso
        if iso == "ATA":
            continue
        g = clean_poly_4326(shape(ft["geometry"]), clip_glob, min_area=0.04, tol=0.12)
        if g is None:
            continue
        em = co2_by_iso.get(iso, {})
        co2_feats.append({
            "geometry": g,
            "properties": {
                "iso": iso,
                "name": name,
                "year": em.get("year") or 0,
                "co2_pc": em.get("co2_pc"),
                "co2_mt": em.get("co2_mt"),
                "cum_gt": em.get("cum_gt"),
            },
        })
    write_geojson(GLOB_OUT / "countries_co2.geojson", co2_feats, ndigits=2)

    # Sanity assertions on OWID emissions
    assert co2_by_iso["USA"]["co2_pc"] > 10.0, f"USA co2_pc unexpected: {co2_by_iso['USA']}"
    assert co2_by_iso["CHN"]["co2_mt"] > 8000.0, f"CHN co2_mt unexpected: {co2_by_iso['CHN']}"
    assert co2_by_iso["BGD"]["co2_pc"] < 1.5, f"BGD co2_pc unexpected: {co2_by_iso['BGD']}"
    assert co2_by_iso["NER"]["co2_pc"] < 0.5, f"NER co2_pc unexpected: {co2_by_iso['NER']}"
    print(f"  [OWID Assert] USA={co2_by_iso['USA']['co2_pc']}t/cap, CHN={co2_by_iso['CHN']['co2_mt']}Mt, BGD={co2_by_iso['BGD']['co2_pc']}t/cap, NER={co2_by_iso['NER']['co2_pc']}t/cap")

    # 6. 10 Curated 5-Sphere Global Case Hotspots
    hotspots = [
        {
            "id": "siberia",
            "name": "Siberian Arctic & Yamal Peninsula",
            "lat": 68.5, "lon": 78.0,
            "spheres": ["Atmospheric", "Lithological", "Human"],
            "atmosphere": "Arctic amplification drives >+3.0 °C warming, triggering record summer heatwaves and boreal fire weather.",
            "hydrology": "Earlier snowmelt, river ice breakup, and rapid Beaufort/Kara sea-ice retreat lower surface albedo (positive feedback).",
            "lithology": "Deep continuous permafrost thaws, causing thermokarst subsidence, coastal cliff slump, and CH4 (28x GWP) release.",
            "biology": "Boreal treeline creeps northward onto warming tundra while spruce bark-beetle outbreaks expand.",
            "human": "Buckling roads, gas pipelines & apartment foundations; yet summer sea-ice retreat opens the Northern Sea Route.",
            "discovery": "Find the Eurasian Arctic region where >+3 °C atmospheric warming thaws continuous permafrost, releasing CH4 and buckling roads & pipelines.",
            "trap": "Exam trap: Melting permafrost releases stored CH4 & CO2 (biological/lithological positive feedback) — NOT 'ozone depletion'!",
        },
        {
            "id": "greenland",
            "name": "Greenland Ice Sheet (Jakobshavn)",
            "lat": 71.0, "lon": -42.0,
            "spheres": ["Atmospheric", "Hydrological", "Lithological"],
            "atmosphere": "Summer polar warming (+2.5 to +3.5 °C) lengthens surface melt days and darkens snow albedo with melt ponds & soot.",
            "hydrology": "Land-based ice-sheet meltwater pours into the Atlantic — directly raising global sea level (unlike floating sea ice).",
            "lithology": "Glacial retreat unloads bedrock (isostatic rebound) and exposes bare, low-albedo dark rock along fjords.",
            "biology": "Freshwater meltwater plumes alter marine nutrient stratification and Arctic cod/seal feeding grounds.",
            "human": "Accelerated Greenland mass loss threatens global coastal megacities and disrupts local Greenlandic sled/fishery livelihoods.",
            "discovery": "Find the huge Northern Hemisphere LAND-based ice sheet whose meltwater directly raises global sea level (unlike floating Arctic sea ice).",
            "trap": "Exam trap: Floating Arctic sea ice displaces water already; ONLY melting LAND ice (Greenland, Antarctica, glaciers) + thermal expansion raise sea level!",
        },
        {
            "id": "himalayas_ganges",
            "name": "Himalayas & Ganges–Brahmaputra Delta",
            "lat": 24.0, "lon": 89.5,
            "spheres": ["Hydrological", "Lithological", "Human"],
            "atmosphere": "Stronger monsoon moisture extremes alternate between intense cloudbursts and prolonged dry-season heat.",
            "hydrology": "Rapid Himalayan glacier melt triggers Glacial Lake Outburst Floods (GLOFs) in the short term, then long-term river shrinkage; rising sea level drives coastal inundation.",
            "lithology": "Heavy storm rain + deglaciation destabilize steep Himalayan slopes (landslides) while saltwater intrudes into low delta soils.",
            "biology": "Sundarbans mangrove ecosystems face coastal squeeze as rising seas outpace sediment trapping.",
            "human": "Tens of millions of Bangladeshi & Indian delta farmers face flooded rice paddies, salinised wells, and climate displacement despite <1 t/capita CO2.",
            "discovery": "Find the Asian mountain-to-delta system linking Himalayan glacier melt, monsoonal floods, soil salinisation, and low-per-capita-CO2 climate vulnerability.",
            "trap": "Exam trap: Distinguish short-term meltwater FLOODING (glacial retreat/GLOFs) from long-term river DROUGHT once glacier ice reserves shrink!",
        },
        {
            "id": "tuvalu",
            "name": "Tuvalu & Low-Lying Pacific Atolls",
            "lat": -8.5, "lon": 178.0,
            "spheres": ["Hydrological", "Biological", "Human"],
            "atmosphere": "Warmer tropical seas intensify Category 4–5 cyclones and king-tide storm surges.",
            "hydrology": "Thermal expansion + land-ice melt push sea level onto coral atolls (<2–4 m elevation), contaminating freshwater lenses.",
            "lithology": "Wave overtopping accelerates shoreline erosion on narrow coral-sand islands lacking upland soil.",
            "biology": "Warming & ocean acidification degrade protective outer coral reefs that naturally break storm waves.",
            "human": "Negligible emissions (<0.01% global CO2), yet faces existential managed relocation, saltwater crop failure, and high seawall costs.",
            "discovery": "Find the low-lying Pacific coral atoll nation (<4 m elevation) facing freshwater-lens salinisation and potential national relocation despite tiny emissions.",
            "trap": "Exam trap: Seawalls are ultra-costly and fail when storm surges overtop porous coral limestone — forcing managed retreat/relocation.",
        },
        {
            "id": "gbr",
            "name": "Great Barrier Reef (NE Australia)",
            "lat": -18.2, "lon": 147.7,
            "spheres": ["Atmospheric", "Hydrological", "Biological"],
            "atmosphere": "Marine heatwaves push sea-surface temperatures +1.5 to +2.5 °C above summer coral tolerance thresholds.",
            "hydrology": "Oceans absorb ~90% of excess heat & ~25% of anthropogenic CO2, raising seawater acidity (lower pH).",
            "lithology": "Acidified seawater reduces carbonate ions, slowing calcium-carbonate reef skeleton building and bio-erosion recovery.",
            "biology": "Heat-stressed corals expel symbiotic zooxanthellae algae -> mass coral bleaching, collapsing reef biodiversity & fish nurseries.",
            "human": "Loss of reef fisheries, natural coastal storm buffering, and billions in Australian marine tourism revenue.",
            "discovery": "Find the world's largest coral reef system where marine heatwaves cause mass bleaching and ocean acidification slows skeleton growth.",
            "trap": "Exam trap: Coral bleaching is driven by WARM ocean heatwaves + acidification — NOT sea-level rise drowning reefs!",
        },
        {
            "id": "sahel",
            "name": "The Sahel Transition Belt",
            "lat": 14.0, "lon": 2.0,
            "spheres": ["Atmospheric", "Lithological", "Human"],
            "atmosphere": "Rising tropical heat (+1.2 to +1.8 °C) increases potential evaporation (Ep) alongside erratic monsoon droughts and flash floods.",
            "hydrology": "Intensified P < Ep moisture deficits shrink seasonal ponds and exacerbate Lake Chad basin water stress.",
            "lithology": "Drier topsoils suffer wind erosion, crusting, and accelerated desertification along grazing frontiers.",
            "biology": "Savanna grasses and native tree cover thin during multi-year droughts, cutting pastoral biomass.",
            "human": "Rain-fed millet/sorghum failures, acute food insecurity, and farmer–herder resource conflict despite <0.5 t/capita CO2 emissions.",
            "discovery": "Find the African semi-arid frontier where warming raises Ep (not cold winters!), worsens soil crusting/desertification, and deepens food insecurity.",
            "trap": "Exam trap: Cross-link CP5 & CP7 — Sahel emits <0.5 t/capita CO2 (minimal historical responsibility) yet bears acute agricultural losses!",
        },
        {
            "id": "amazon",
            "name": "Amazon Rainforest Basin",
            "lat": -4.0, "lon": -62.0,
            "spheres": ["Atmospheric", "Biological", "Human"],
            "atmosphere": "Warming temperatures and intensified El Niño droughts lengthen dry seasons across southern/eastern Amazonia.",
            "hydrology": "Reduced forest evapotranspiration weakens 'flying rivers' rainfall recycling across South America.",
            "lithology": "Exposed soils after drought-linked fires suffer rapid nutrient leaching and gully erosion during intense rainstorms.",
            "biology": "Moisture-sensitive rainforest trees suffer higher mortality and wildfire intrusion, shifting a vital carbon sink toward a carbon source.",
            "human": "Threatens indigenous forest livelihoods, regional hydropower & soybean rainfall, and undermines REDD+ climate mitigation.",
            "discovery": "Find the tropical forest carbon sink where warming + drought weakens evapotranspiration recycling and shifts ecosystems toward a carbon source.",
            "trap": "Exam trap: Deforestation + drought feedback turns a CO2 SINK into a net CO2 SOURCE, amplifying global warming!",
        },
        {
            "id": "med_california",
            "name": "California & Mediterranean Wildfire Belt",
            "lat": 37.0, "lon": -119.5,
            "spheres": ["Atmospheric", "Hydrological", "Lithological"],
            "atmosphere": "Hotter, drier summers raise vapor-pressure deficit (VPD), creating extreme megafire weather and heatwaves.",
            "hydrology": "Warmer winters turn mountain snowpack into rain, triggering winter floods while shrinking vital summer irrigation meltwater.",
            "lithology": "Wildfires strip slope vegetation and bake hydrophobic soil layers -> severe debris flows and mudslides when winter storms hit.",
            "biology": "Frequent megafires outpace conifer regeneration and stress Mediterranean chaparral & oak habitats.",
            "human": "Water rationing for Southern California agribusiness, toxic smoke, power shutoffs, and rising municipal water costs.",
            "discovery": "Find the Mediterranean-climate farming region where reduced mountain snowpack and post-wildfire debris flows strain irrigation & slopes.",
            "trap": "Exam trap: Link CP5 & CP7 — shrinking Sierra snowpack reduces summer canal supply for S. California agribusiness!",
        },
        {
            "id": "canada_prairies",
            "name": "Northern Canadian Prairies (Temperate Winner?)",
            "lat": 54.0, "lon": -106.0,
            "spheres": ["Atmospheric", "Biological", "Human"],
            "atmosphere": "High-latitude continental warming (+2.0 to +2.8 °C) lengthens frost-free growing days and pushes growing degree-days northward.",
            "hydrology": "Earlier spring thaw increases early moisture, though hotter mid-summers still trigger severe prairie drought risk.",
            "lithology": "Podzol/boreal soils remain thin and acidic further north — limiting automatic northward farm expansion despite warmer air.",
            "biology": "Wheat/canola suitability shifts poleward, alongside northward spread of agricultural pests and boreal wildfires.",
            "human": "Potential short-term crop yield gains in cool temperate MDCs (e.g. Canada/Russia), offset by soil limits, heat extremes, and high per-capita CO2 (>14 t/cap).",
            "discovery": "Find the cool-temperate high-latitude farming region often cited as a short-term 'climate winner' — yet constrained by thin boreal soils and heatwaves.",
            "trap": "Exam trap: Warmer air does NOT guarantee unlimited northern farming — thin acidic podzols, drought spikes & pests still limit yields!",
        },
        {
            "id": "hk_prd",
            "name": "Hong Kong & Pearl River Delta",
            "lat": 22.32, "lon": 114.17,
            "spheres": ["Atmospheric", "Hydrological", "Human"],
            "atmosphere": "Regional warming (+0.14 to +0.18 °C/decade in urban TST) combines with UHI -> surging Very Hot Days (≥33 °C) & Hot Nights (≥28 °C).",
            "hydrology": "Warmer South China Sea fuels stronger super-typhoons (e.g. Mangkhut), storm surges on <5 m coasts, and record hourly Black Rainstorms.",
            "lithology": "Intense rainstorms saturate deeply weathered slopes (>30°), triggering severe landslides and debris flows.",
            "biology": "Marine heatwaves & heavy freshwater runoff stress local coral communities (Hoi Ha Wan / Tung Ping Chau).",
            "human": "Dense high-rise coast adapts via eco-shorelines (TKO), wave walls (Tai O/Heng Fa Chuen) & underground tanks (Happy Valley); HK targets carbon neutrality by 2050.",
            "discovery": "Find the dense subtropical coastal megacity experiencing UHI-amplified Hot Nights, <5 m typhoon storm surges, and extreme-rain landslides.",
            "trap": "Exam trap: Always separate global warming (+0.10 °C/decade rural) from local Urban Heat Island (+0.18 °C/decade urban)!",
        },
    ]

    hs_feats = [
        {
            "geometry": {"type": "Point", "coordinates": [h["lon"], h["lat"]]},
            "properties": {k: v for k, v in h.items() if k not in ("lat", "lon")},
        }
        for h in hotspots
    ]
    write_geojson(GLOB_OUT / "cp7_hotspots.geojson", hs_feats, ndigits=2)

    # 7. Global Probe JSON (2x2 deg GISTEMP grid covering -62..+82 + Lat Profile + Sea Ice stats + Global TS)
    lat_mask = (lats_nc >= -62.0) & (lats_nc <= 82.0)
    sub_lats = lats_nc[lat_mask]
    sub_grid = mean_10yr[lat_mask, :]
    # Flip top-to-bottom so row 0 is +81N -> -61S
    sub_grid_tb = sub_grid[::-1, :]
    anom_flat = [round(float(v), 2) if np.isfinite(v) else None for v in sub_grid_tb.ravel()]

    probe_obj = {
        "bounds": [-180.0, float(sub_lats[0]) - 1.0, 180.0, float(sub_lats[-1]) + 1.0],
        "step": 2.0,
        "cols": 180,
        "rows": int(sub_grid_tb.shape[0]),
        "anom": anom_flat,
        "lat_profile": lat_profile,
        "annual_ts": annual_ts,
        "sea_ice": {
            "area_1979_mkm2": round(area_1979, 2),
            "area_2025_mkm2": round(area_2025, 2),
            "pct_loss": pct_loss,
        },
    }
    (GLOB_OUT / "cp7_global_probe.json").write_text(json.dumps(probe_obj, separators=(",", ":")), encoding="utf-8")
    print(f"  wrote cp7_global_probe.json ({(GLOB_OUT / 'cp7_global_probe.json').stat().st_size // 1024} KB)")


# ===========================================================================
# PART 2: CP7 HONG KONG 5-SPHERE DATASET
# ===========================================================================
def build_cp7_hk():
    print("\n=== Building CP7 Hong Kong 5-Sphere Dataset ===")
    WEST, SOUTH, EAST, NORTH = 113.825288, 22.138033, 114.442613, 22.571658
    WIDTH = 1100
    HEIGHT, lon2d, lat2d, merc_bounds = build_mercator_grid(WEST, SOUTH, EAST, NORTH, WIDTH)
    mx0, my0, mx1, my1 = merc_bounds
    dst_transform = from_bounds(mx0, my0, mx1, my1, WIDTH, HEIGHT)
    print(f"  HK Mercator grid: {WIDTH} x {HEIGHT}")

    # 1. HYDROLOGICAL: < 5m Lowland Raster from NPLGIS (EPSG:2326 -> EPSG:3857)
    tif_path = download_cached(
        "https://raw.githubusercontent.com/davidtwmak-maker/NPLGIS/main/assets/data/lowland/hk_lowland_under5m.tif",
        "hk_lowland_under5m.tif",
    )
    low_merc = np.zeros((HEIGHT, WIDTH), dtype=np.uint8)
    with rasterio.open(tif_path) as src:
        reproject(
            source=rasterio.band(src, 1),
            destination=low_merc,
            src_transform=src.transform,
            src_crs=src.crs,
            dst_transform=dst_transform,
            dst_crs="EPSG:3857",
            dst_nodata=0,
            resampling=Resampling.max,
        )
    low_rgba = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    sel_low = low_merc > 0
    low_rgba[sel_low] = [2, 132, 199, 205]
    Image.fromarray(low_rgba, mode="RGBA").save(HK_OUT / "hk_lowland_under5m.png", optimize=True)
    print(f"  wrote hk_lowland_under5m.png ({(HK_OUT / 'hk_lowland_under5m.png').stat().st_size // 1024} KB, {int(sel_low.sum())} px)")

    # 1b. HYDROLOGICAL: 267 DSD Flood Hazard Locations from NPLGIS
    flood_gz = download_cached(
        "https://raw.githubusercontent.com/davidtwmak-maker/NPLGIS/main/assets/data/flood-causes/flood_hazard_factors.geojson.gz",
        "flood_hazard_factors.geojson.gz",
    )
    with gzip.open(flood_gz, "rt", encoding="utf-8") as f:
        flood_raw = json.load(f)
    flood_feats = []
    n_ss, n_ff = 0, 0
    for ft in flood_raw["features"]:
        pr = ft["properties"]
        dom = pr.get("dominant_hazard") or "flash_flood"
        if dom == "storm_surge": n_ss += 1
        else: n_ff += 1
        flood_feats.append({
            "geometry": ft["geometry"],
            "properties": {
                "title": pr.get("title") or "DSD Flood-Prone Location",
                "dominant_hazard": dom,
                "mechanism": (pr.get("mechanism") or "").replace("_", " "),
                "elevation_m": round(float(pr["elevation_m"]), 1) if pr.get("elevation_m") is not None else None,
                "d_coast_km": round(float(pr["d_coast_km"]), 2) if pr.get("d_coast_km") is not None else None,
                "max_daily_mm": round(float(pr["ff_gauge_max_daily_mm"]), 0) if pr.get("ff_gauge_max_daily_mm") is not None else None,
                "max_wave_m": round(float(pr["ss_wave_max_hmax_m"]), 1) if pr.get("ss_wave_max_hmax_m") is not None else None,
                "cedd_coastal": pr.get("ss_cedd_designated"),
            },
        })
    write_geojson(HK_OUT / "hk_flood_sites.geojson", flood_feats, ndigits=4)
    print(f"  [HK Flood Assert] total={len(flood_feats)}, storm_surge={n_ss}, flash_flood={n_ff}")
    assert len(flood_feats) == 267 and n_ss == 37 and n_ff == 230

    # 2. LITHOLOGICAL: Landslide Susceptibility Surface from NPLGIS (EPSG:2326 -> EPSG:3857)
    ls_json_path = download_cached(
        "https://raw.githubusercontent.com/davidtwmak-maker/NPLGIS/main/apps/landslide-susceptibility/data/susceptibility_grid.json",
        "susceptibility_grid.json",
    )
    ls_grid = json.loads(ls_json_path.read_text(encoding="utf-8"))
    rows_ls, cols_ls, cell_m = ls_grid["rows"], ls_grid["cols"], ls_grid["cell_m"]
    x0_edge = ls_grid["x0"] - cell_m / 2.0
    y0_edge = ls_grid["y0"] + cell_m / 2.0
    src_tr_ls = from_bounds(
        x0_edge,
        y0_edge - rows_ls * cell_m,
        x0_edge + cols_ls * cell_m,
        y0_edge,
        cols_ls,
        rows_ls,
    )
    scores_arr = np.array([v if v is not None else -1.0 for v in ls_grid["scores"]], dtype=np.float32).reshape(rows_ls, cols_ls)
    scores_merc = np.full((HEIGHT, WIDTH), -1.0, dtype=np.float32)
    reproject(
        source=scores_arr,
        destination=scores_merc,
        src_transform=src_tr_ls,
        src_crs=ls_grid["crs"],
        dst_transform=dst_transform,
        dst_crs="EPSG:3857",
        src_nodata=-1.0,
        dst_nodata=-1.0,
        resampling=Resampling.bilinear,
    )
    cuts = ls_grid["cut_points"]  # [0.1312, 0.6198, 0.8268, 0.9252]
    ls_rgba = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    valid_ls = scores_merc >= 0.0
    # Show Moderate (warm amber subtle), High (terracotta), Very High (deep crimson-brown)
    mod = valid_ls & (scores_merc >= cuts[1]) & (scores_merc < cuts[2])
    high = valid_ls & (scores_merc >= cuts[2]) & (scores_merc < cuts[3])
    vhigh = valid_ls & (scores_merc >= cuts[3])
    ls_rgba[mod] = [245, 158, 11, 105]
    ls_rgba[high] = [217, 119, 6, 175]
    ls_rgba[vhigh] = [127, 29, 29, 210]
    Image.fromarray(ls_rgba, mode="RGBA").save(HK_OUT / "hk_landslide_surface.png", optimize=True)
    print(f"  wrote hk_landslide_surface.png ({(HK_OUT / 'hk_landslide_surface.png').stat().st_size // 1024} KB)")

    # 3. ATMOSPHERIC: 8 HKO Urban vs Rural Climate Stations
    stations = [
        {
            "name": "HKO Headquarters (Tsim Sha Tsui)",
            "lat": 22.3019, "lon": 114.1742,
            "kind": "Urban Core Reference",
            "rate_decade": "+0.18 °C / decade (1989–2023)",
            "summary": "Dense high-rise Kowloon core; experiences both global warming AND strong Urban Heat Island (trapped long-wave heat, low sky view factor, AC waste heat) driving surging Hot Nights (≥28 °C) & Very Hot Days (≥33 °C).",
            "discovery": "Find the urban HKO benchmark station warming ~+0.18 °C/decade — nearly double the rural rate due to the Urban Heat Island.",
        },
        {
            "name": "Ta Kwu Ling (Rural NT North)",
            "lat": 22.5286, "lon": 114.1567,
            "kind": "Rural Baseline",
            "rate_decade": "+0.10 °C / decade (1989–2023)",
            "summary": "Open rural valley with minimal concrete/high-rise density; isolates background global warming (+0.10 °C/decade) from local Urban Heat Island amplification.",
            "discovery": "Find the rural northern New Territories station (+0.10 °C/decade) used in Drill #16 to separate global warming from local UHI.",
        },
        {
            "name": "Sha Tin (New Town Valley)",
            "lat": 22.4025, "lon": 114.2100,
            "kind": "Urban New Town",
            "rate_decade": "Elevated Hot Days (≥33 °C)",
            "summary": "High-rise valley new town flanking Shing Mun River; steep surrounding hills trap stagnant summer air and amplify daytime heat extremes.",
        },
        {
            "name": "Tseung Kwan O (Reclaimed Coast)",
            "lat": 22.3158, "lon": 114.2556,
            "kind": "Coastal High-Rise",
            "rate_decade": "Rising Hot Nights & Surge Exposure",
            "summary": "High-rise reclaimed bay; combines elevated nocturnal urban heat with direct SE typhoon wave & storm-surge exposure.",
        },
        {
            "name": "Lau Fau Shan (NW Deep Bay)",
            "lat": 22.4689, "lon": 113.9836,
            "kind": "Rural Coastal Lowland",
            "rate_decade": "Coastal Wind & <5 m Surge Zone",
            "summary": "Open Deep Bay coast overlooking Yuen Long/Tin Shui Wai <5 m lowlands; vulnerable to typhoon storm surges piled up in Deep Bay.",
        },
        {
            "name": "Cheung Chau (Outlying Island)",
            "lat": 22.2011, "lon": 114.0267,
            "kind": "Maritime Island",
            "rate_decade": "Maritime Moderation + Typhoon Exposure",
            "summary": "Surrounded by sea (smaller diurnal range, lower UHI), but directly exposed to tropical cyclone winds and rising sea levels.",
        },
        {
            "name": "Waglan Island (Offshore Marine)",
            "lat": 22.1822, "lon": 114.3033,
            "kind": "Offshore Reference",
            "rate_decade": "Zero UHI · Offshore Warming",
            "summary": "Isolated rocky island SE of HK Island; monitors background regional sea-surface warming and typhoon wind gusts with zero urban heat.",
        },
        {
            "name": "Tai Mo Shan (957 m Upland Peak)",
            "lat": 22.4106, "lon": 114.1244,
            "kind": "Mountain Weather & Rain",
            "rate_decade": "Orographic Storm Trigger",
            "summary": "Highest peak in HK; intense convective uplift during monsoon troughs triggers extreme storm rainfall that destabilizes surrounding steep >30° slopes.",
        },
    ]
    st_feats = [
        {
            "geometry": {"type": "Point", "coordinates": [s["lon"], s["lat"]]},
            "properties": {k: v for k, v in s.items() if k not in ("lat", "lon")},
        }
        for s in stations
    ]
    write_geojson(HK_OUT / "hk_climate_stations.geojson", st_feats, ndigits=4)

    # 4. LITHOLOGICAL, BIOLOGICAL & HUMAN HK 5-SPHERE SITES
    sphere_sites = [
        # Lithological
        ("Yiu Hing Road (Shau Kei Wan)", 22.2755, 114.2255, "Lithological", "Black Rainstorm Landslide (2023)",
         "Extreme 158.1 mm/hr Black Rainstorm (Sep 2023) saturated deeply weathered volcanic/granite slope, triggering severe boulder & debris failure onto urban road.",
         "Find an eastern HK Island urban hillside hit by extreme 158 mm/hr rainstorm-triggered slope failure."),
        ("Po Shan Road (Mid-Levels)", 22.2800, 114.1450, "Lithological", "Weathered Slope & LPMitP",
         "Steep deeply weathered terrain above dense high-rises; heavier climate-driven rainstorms increase pore-water pressure -> requires soil nailing & flexible barriers."),
        # Biological
        ("Hoi Ha Wan Marine Park", 22.4670, 114.3310, "Biological", "Coral Bleaching & Runoff Stress",
         "Protected coral community facing summer marine heatwave bleaching, ocean acidification, and turbid freshwater surges from extreme rainstorms.",
         "Find the Sai Kung marine park where marine heatwaves and storm runoff threaten coral reefs."),
        ("Tung Ping Chau Marine Park", 22.5480, 114.4320, "Biological", "Coral Bleaching & Super-Typhoon Wave Damage",
         "Easternmost rocky island reefs damaged by stronger super-typhoon waves (e.g. Mangkhut 2018) plus summer thermal bleaching events."),
        ("Mai Po & Inner Deep Bay Ramsar", 22.4880, 114.0360, "Biological", "Mangrove Coastal Squeeze",
         "Internationally vital intertidal mangroves & bird habitat; rising sea levels squeeze wetlands against concrete fishpond/urban bunds unless managed retreat leaves room.",
         "Find HK's NW Ramsar wetland where rising sea level threatens mangroves with coastal squeeze against urban/pond embankments."),
        ("Ting Kok Mangrove & Mudflat (Tolo)", 22.4700, 114.2180, "Biological", "Intertidal Heat & Surge Stress",
         "Shallow Tolo Harbour intertidal ecosystem exposed to extreme daytime heat on mudflats and sheltered-bay storm surges."),
        # Human (Adaptation & Mitigation 2050)
        ("Tai O Stilt Village (Lantau)", 22.2540, 113.8630, "Human", "Coastal Adaptation (Hard + Soft)",
         "Low-lying <5 m village severely flooded by Typhoons Hato (2017) & Mangkhut (2018); protected by riverwalls, demountable flood barriers, raised walkways & early-warning evacuation.",
         "Find the <5 m Lantau coastal village using riverwalls, demountable flood barriers, and early-warning evacuation to adapt to typhoon storm surges."),
        ("Tseung Kwan O South Eco-Shoreline", 22.3030, 114.2620, "Human", "Eco-Shoreline & Wave Wall Adaptation",
         "Severely battered by Super Typhoon Mangkhut (2018); upgraded with reinforced concrete wave walls, offshore breakwaters & stepped eco-shoreline planters."),
        ("Heng Fa Chuen (Chai Wan)", 22.2768, 114.2400, "Human", "Coastal Storm-Surge Infrastructure",
         "Low-lying reclaimed housing estate facing eastern typhoon swells; protected via seawall reinforcement, wave-deflecting parapets & flood-warning sirens."),
        ("Happy Valley Underground Storage Tank", 22.2735, 114.1815, "Human", "Sponge City Adaptation (60,000 m³)",
         "60,000 m³ underground stormwater storage tank captures extreme Black Rainstorm peak discharge, cutting flood risk in dense urban Wan Chai/Happy Valley."),
        ("Black Point Power Station (Tuen Mun)", 22.4110, 113.9080, "Human", "Mitigation: Coal-to-Gas & Hydrogen-Ready",
         "Major power-generation hub shifting HK from coal to natural gas (cuts CO2 ~50% vs coal) under HK Climate Action Plan 2050; limited flat land restricts local utility solar.",
         "Find a HK Climate Action Plan 2050 mitigation hub illustrating coal-to-gas transition & local land constraints on utility solar/wind."),
        ("Shek Kwu Chau I·PARK1 (WtE)", 22.1945, 113.9885, "Human", "Mitigation: Waste-to-Energy & Methane Cut",
         "Offshore integrated waste management facility turning residual MSW into electricity while cutting landfill CH4 (28x warming potential of CO2)."),
        ("Proposed SE Waters Offshore Wind Zone", 22.2150, 114.3350, "Human", "Mitigation Limit: Offshore Wind Constraints",
         "High-density hilly HK lacks flat onshore land for solar/wind farms; offshore wind faces typhoon engineering costs, shipping lanes & marine ecology trade-offs."),
    ]
    sp_feats = [
        {
            "geometry": {"type": "Point", "coordinates": [lon, lat]},
            "properties": {
                "name": nm,
                "sphere": sph,
                "kind": kind,
                "summary": summ,
                "discovery": disc[0] if disc else "",
            },
        }
        for nm, lat, lon, sph, kind, summ, *disc in sphere_sites
    ]
    write_geojson(HK_OUT / "hk_sphere_sites.geojson", sp_feats, ndigits=4)

    # 5. HK Probe Grid (160 x 120 regular lon/lat) + HKO Urban vs Rural chart data
    p_cols, p_rows = 160, 120
    p_lons = np.linspace(WEST, EAST, p_cols, endpoint=False) + (EAST - WEST) / (2.0 * p_cols)
    p_lats = np.linspace(NORTH, SOUTH, p_rows, endpoint=False) - (NORTH - SOUTH) / (2.0 * p_rows)
    plon2d, plat2d = np.meshgrid(p_lons, p_lats)
    px_col = np.clip(np.floor((merc_x(plon2d) - mx0) / (mx1 - mx0) * WIDTH).astype(int), 0, WIDTH - 1)
    px_row = np.clip(np.floor((my1 - merc_y(plat2d)) / (my1 - my0) * HEIGHT).astype(int), 0, HEIGHT - 1)

    p_low = (low_merc[px_row, px_col] > 0).astype(np.uint8)
    p_sc = scores_merc[px_row, px_col]
    p_lsc = np.full((p_rows, p_cols), -1, dtype=np.int8)
    valid_p = p_sc >= 0.0
    p_lsc[valid_p] = 0
    for idx_c, cp in enumerate(cuts, start=1):
        p_lsc[valid_p & (p_sc >= cp)] = idx_c

    # Sanity checks on HK grid
    def hk_probe_pt(la, lo):
        r = int(np.clip(math.floor((NORTH - la) / (NORTH - SOUTH) * p_rows), 0, p_rows - 1))
        c = int(np.clip(math.floor((lo - WEST) / (EAST - WEST) * p_cols), 0, p_cols - 1))
        return int(p_low[r, c]), int(p_lsc[r, c])

    yl_low, _ = hk_probe_pt(22.465, 114.015)  # Yuen Long / Nam Sang Wai <5m
    tms_low, tms_ls = hk_probe_pt(22.398, 114.125)  # Tai Mo Shan steep south flank
    ps_low, ps_ls = hk_probe_pt(22.280, 114.145)    # Po Shan Road Mid-Levels
    print(f"  [HK Assert] YuenLong<5m={yl_low}, TaiMoShanFlank(low={tms_low}, ls_class={tms_ls}), PoShan(low={ps_low}, ls_class={ps_ls})")
    assert yl_low == 1, "Expected Yuen Long / Nam Sang Wai <5m lowland"
    assert tms_ls >= 3 and ps_ls >= 3, f"Expected High/Very High landslide class >= 3, got {(tms_ls, ps_ls)}"

    hk_probe = {
        "bounds": [WEST, SOUTH, EAST, NORTH],
        "cols": p_cols,
        "rows": p_rows,
        "low": [int(v) for v in p_low.ravel()],
        "ls": [int(v) for v in p_lsc.ravel()],
        "uhi_comparison": [
            {"label": "HKO Tsim Sha Tsui (Urban Core)", "rate": 0.18, "color": "#dc2626", "note": "Global warming + dense UHI"},
            {"label": "HK Observatory Long-Term Mean", "rate": 0.14, "color": "#f97316", "note": "1885–2023 overall warming"},
            {"label": "Ta Kwu Ling (Rural North NT)", "rate": 0.10, "color": "#0284c7", "note": "Background warming (minimal UHI)"},
        ],
        "flood_counts": {"storm_surge": n_ss, "flash_flood": n_ff},
    }
    (HK_OUT / "hk_probe.json").write_text(json.dumps(hk_probe, separators=(",", ":")), encoding="utf-8")
    print(f"  wrote hk_probe.json ({(HK_OUT / 'hk_probe.json').stat().st_size // 1024} KB)")


def main():
    build_cp7_global()
    build_cp7_hk()
    print("\nALL CP7 GLOBAL & HONG KONG GIS ASSETS BUILT & VERIFIED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
