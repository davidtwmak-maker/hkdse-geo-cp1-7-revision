#!/usr/bin/env python3
"""
Build real-data geospatial layers, Web Mercator PNG overlays, vector GeoJSONs,
cursor probe grids, and real topographic/climatic cross-section profiles for the
HKDSE Geography CP5 Interactive GIS Maps:
  1. Sahel (maps/sahel/data/)
  2. Southern California (maps/southern-california/data/)

Data sources:
  - WorldClim v2.1 (bio_12 annual precipitation: 5 arc-min Sahel, 2.5 arc-min S. Cal)
  - NASA GIBS MODIS MCD12Q1 IGBP Annual Land Cover (2022, EPSG:3857 WMTS)
  - AWS Mapzen Terrarium Elevation Tiles (z8, EPSG:3857)
  - USDA NASS Cropland Data Layer 2025 (cdl_2025 via CropScape WMS)
  - Natural Earth 1:10m Rivers & Lakes, 1:10m Land, 1:50m Countries
  - California Water Projects: CA SWP Aqueduct, USBR Federal Canals, Local/IID
    Canals & Aqueducts, and USGS NHD Flowline (Coachella Canal)
"""

from __future__ import annotations

import concurrent.futures
import io
import json
import math
import pathlib
import sys
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from typing import Iterable

ROOT = pathlib.Path(__file__).resolve().parent.parent
SAHEL_OUT = ROOT / "maps" / "sahel" / "data"
SOCAL_OUT = ROOT / "maps" / "southern-california" / "data"
SAHEL_OUT.mkdir(parents=True, exist_ok=True)
SOCAL_OUT.mkdir(parents=True, exist_ok=True)


def build_sahel_herder_routes() -> None:
    """Write 6 seasonal transhumance corridors (ordered South Dry Refuge -> North Wet Rangeland)."""
    corridors = [
        {
            "name": "Mauritania–Senegal (Ferlo & Senegal Valley)",
            "groups": "Fulani (Peul) & Moor herders · Cattle, sheep, goats & camels",
            "wet_north": "Jun–Sep (Brakna & northern Ferlo, 150–300 mm): Follow summer ITCZ rains north for fresh annual grasses.",
            "dry_south": "Nov–May (Senegal River valley & Peanut Basin): Retreat south to river floodplains and graze post-harvest groundnut/millet stubble.",
            "pressure": "Irrigated rice schemes along the Senegal River and expanding peanut fields block traditional dry-season river access corridors.",
            "coords": [[-15.2, 13.6], [-15.1, 14.4], [-14.8, 15.3], [-14.3, 16.1], [-13.6, 17.0]],
        },
        {
            "name": "Mali Inland Niger Delta – Gourma / Méma",
            "groups": "Fulani & Tuareg herders · Cattle, sheep & goats",
            "wet_north": "Jul–Sep (Méma & Gourma steppe, 150–350 mm): Disperse north to seasonal rain pools and avoid flooded delta insects.",
            "dry_south": "Dec–May (Inland Niger Delta & S. Mali): Return as floodwaters recede to graze nutrient-rich bourgou floodplain pastures.",
            "pressure": "Expanding upstream irrigation (Office du Niger) reduces peak floodplain inundation, shrinking dry-season bourgou grazing.",
            "coords": [[-5.6, 12.1], [-5.2, 13.2], [-4.5, 14.4], [-3.8, 15.5], [-3.1, 16.6]],
        },
        {
            "name": "Burkina Faso (Oudalan) – Niger River – Benin",
            "groups": "Fulani cross-border pastoralists · Zebu cattle & sheep",
            "wet_north": "Jun–Sep (Oudalan / northern Sahel, 250–400 mm): Move north during brief monsoon flush.",
            "dry_south": "Nov–May (Niger River valley & northern Benin): Cross borders south along ECOWAS transhumance tracks for perennial water & crop residue.",
            "pressure": "Population growth & rain-fed sorghum expansion encroach on demarcated livestock corridors, sparking crop-damage disputes.",
            "coords": [[1.4, 10.6], [1.0, 11.9], [0.6, 13.1], [0.2, 14.1], [-0.3, 15.1]],
        },
        {
            "name": "Niger Azawagh (Cure Salée) – N. Nigeria",
            "groups": "Wodaabe Fulani & Tuareg · Cattle, camels & smallstock",
            "wet_north": "Jul–Sep (In-Gall / Azawagh Basin, 100–250 mm): Gather north for mineral-rich salt pastures (Cure Salée) fed by summer rains.",
            "dry_south": "Nov–May (Kano–Sokoto & Middle Belt, Nigeria): Drive herds south to trade milk/livestock and graze harvested millet & cowpea fields.",
            "pressure": "Deep boreholes concentrated sedentary herds in the north (overgrazing halos), while dry-season farmland expansion fuels farmer–herder conflict.",
            "coords": [[8.0, 10.1], [8.1, 11.4], [7.8, 12.7], [7.4, 14.1], [7.0, 15.5], [6.7, 16.9]],
        },
        {
            "name": "Chad Kanem / Batha – Lake Chad & Chari–Logone",
            "groups": "Arab, Daza & Fulani herders · Cattle & camels",
            "wet_north": "Jul–Sep (Kanem & Batha steppe, 150–350 mm): Move north away from muddy Chari–Logone plains to rain-fed desert-margin pastures.",
            "dry_south": "Dec–May (Lake Chad shores & Chari–Logone floodplains): Retreat south to receding lake-bed grass and riverine waterholes.",
            "pressure": "Long-term shrinkage of Lake Chad & erratic rains force earlier southward movement before farmers finish harvesting.",
            "coords": [[15.9, 10.2], [15.4, 11.5], [15.0, 12.8], [15.5, 14.2], [16.4, 15.7]],
        },
        {
            "name": "Sudan Kordofan – Bahr el Arab & White Nile",
            "groups": "Baggara (cattle) & Kababish (camel) nomads",
            "wet_north": "Jul–Sep (N. Kordofan & gizu margin, 100–300 mm): Follow monsoon rains north onto sandy qoz dunes free of biting flies.",
            "dry_south": "Nov–May (Bahr el Arab & White Nile plains): Migrate hundreds of km south to permanent river floodplains during dry winter/spring.",
            "pressure": "Mechanised rain-fed sorghum belts & conflict disrupt historic north–south stock routes (murahil).",
            "coords": [[29.6, 10.2], [29.4, 11.6], [29.1, 13.0], [28.7, 14.5], [28.3, 16.2]],
        },
    ]
    features = [
        {
            "type": "Feature",
            "properties": {
                "name": c["name"],
                "groups": c["groups"],
                "wet_north": c["wet_north"],
                "dry_south": c["dry_south"],
                "pressure": c["pressure"],
            },
            "geometry": {
                "type": "LineString",
                "coordinates": [[round(lon, 3), round(lat, 3)] for lon, lat in c["coords"]],
            },
        }
        for c in corridors
    ]
    out_path = SAHEL_OUT / "sahel_herder_routes.geojson"
    out_path.write_text(
        json.dumps({"type": "FeatureCollection", "features": features}, separators=(",", ":"), ensure_ascii=False),
        encoding="utf-8",
    )
    print(f"  wrote {out_path.relative_to(ROOT)} ({len(features)} features, {out_path.stat().st_size // 1024} KB)")


if "--herders-only" in sys.argv:
    build_sahel_herder_routes()
    sys.exit(0)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import rasterio
import requests
from PIL import Image
from rasterio.features import rasterize
from rasterio.transform import from_bounds
from scipy.ndimage import gaussian_filter, map_coordinates
from shapely.geometry import LineString, MultiLineString, Polygon, box, mapping, shape
from shapely.ops import unary_union

CACHE = pathlib.Path("/tmp/cp5_raw_cache")
CACHE.mkdir(parents=True, exist_ok=True)

MAX_MERC = 20037508.342789244

SESSION = requests.Session()
SESSION.headers.update({"User-Agent": "NPLGIS-CP5-Builder/1.0 (+https://github.com/davidtwmak-maker/hkdse-geo-cp1-7-revision)"})


# ---------------------------------------------------------------------------
# Projection helpers (Web Mercator EPSG:3857 <-> WGS84 EPSG:4326)
# ---------------------------------------------------------------------------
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
    """Return (height, lon_grid_2d, lat_grid_2d, mx_edges, my_edges) on uniform EPSG:3857."""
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


def round_coords(coords, ndigits: int):
    if isinstance(coords, (int, float)):
        return round(coords, ndigits)
    return [round_coords(c, ndigits) for c in coords]


def geom_to_geojson_rounded(geom, ndigits: int = 3):
    d = mapping(geom)
    d["coordinates"] = round_coords(d["coordinates"], ndigits)
    return d


def write_geojson(path: pathlib.Path, features: list[dict], ndigits: int = 3):
    cleaned = []
    for f in features:
        g = f["geometry"]
        if hasattr(g, "geom_type"):
            g = geom_to_geojson_rounded(g, ndigits)
        else:
            g = {"type": g["type"], "coordinates": round_coords(g["coordinates"], ndigits)}
        cleaned.append({"type": "Feature", "properties": f["properties"], "geometry": g})
    fc = {"type": "FeatureCollection", "features": cleaned}
    path.write_text(json.dumps(fc, separators=(",", ":"), ensure_ascii=False), encoding="utf-8")
    print(f"  wrote {path.relative_to(ROOT)} ({len(cleaned)} features, {path.stat().st_size // 1024} KB)")


def download_cached(url: str, filename: str, timeout: int = 60) -> pathlib.Path:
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


def ensure_worldclim(member: str, zip_url: str, zip_name: str) -> pathlib.Path:
    out = CACHE / member
    if out.exists() and out.stat().st_size > 0:
        return out
    zpath = download_cached(zip_url, zip_name, timeout=180)
    with zipfile.ZipFile(zpath) as zf:
        zf.extract(member, CACHE)
    return out


def ensure_natural_earth():
    base = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
    files = {}
    for name in [
        "ne_10m_rivers_lake_centerlines.geojson",
        "ne_10m_lakes.geojson",
        "ne_50m_admin_0_countries.geojson",
        "ne_10m_land.geojson",
    ]:
        files[name] = download_cached(base + name, name, timeout=60)
    return files


def sample_geotiff_on_latlon(tif_path: pathlib.Path, lon2d: np.ndarray, lat2d: np.ndarray, order: int = 1) -> np.ndarray:
    """Sample a global EPSG:4326 GeoTIFF window onto arbitrary (lat2d, lon2d) arrays."""
    min_lon, max_lon = float(lon2d.min()) - 0.5, float(lon2d.max()) + 0.5
    min_lat, max_lat = float(lat2d.min()) - 0.5, float(lat2d.max()) + 0.5
    with rasterio.open(tif_path) as src:
        win = rasterio.windows.from_bounds(min_lon, min_lat, max_lon, max_lat, src.transform)
        win = win.round_offsets().round_lengths()
        arr = src.read(1, window=win).astype(np.float32)
        nodata = src.nodata
        if nodata is not None:
            arr[arr == nodata] = np.nan
        arr[arr < -1e10] = np.nan
        win_tr = src.window_transform(win)
        # Pixel center coordinates in window
        rows, cols = rasterio.transform.rowcol(win_tr, lon2d, lat2d, op=lambda x: x)
        # rasterio.transform.rowcol returns float or int depending on op; compute affine explicitly for subpixel interp
        inv_tr = ~win_tr
        col_f = inv_tr.a * lon2d + inv_tr.b * lat2d + inv_tr.c - 0.5
        row_f = inv_tr.d * lon2d + inv_tr.e * lat2d + inv_tr.f - 0.5
        # Handle NaN mask carefully for bilinear interpolation
        valid = np.isfinite(arr)
        if order == 0 or valid.all():
            filled = np.where(valid, arr, 0.0)
            sampled = map_coordinates(filled, [row_f, col_f], order=order, mode="nearest")
            if not valid.all():
                v_mask = map_coordinates(valid.astype(np.float32), [row_f, col_f], order=0, mode="nearest") > 0.5
                sampled = np.where(v_mask, sampled, np.nan)
            return sampled
        # Nearest-neighbor validity + bilinear on filled grid (prevents coastline artifacts)
        filled = np.where(valid, arr, np.nanmedian(arr[valid]) if valid.any() else 0.0)
        sampled = map_coordinates(filled, [row_f, col_f], order=order, mode="nearest")
        v_mask = map_coordinates(valid.astype(np.float32), [row_f, col_f], order=0, mode="nearest") > 0.5
        return np.where(v_mask, sampled, np.nan)


def land_mask_on_mercator(land_gj_path: pathlib.Path, bbox: tuple[float, float, float, float], width: int, height: int) -> np.ndarray:
    """Rasterize Natural Earth 1:10m land polygons directly in EPSG:3857 onto our output PNG grid."""
    west, south, east, north = bbox
    clip_box = box(west - 1.0, south - 1.0, east + 1.0, north + 1.0)
    with open(land_gj_path, encoding="utf-8") as f:
        gj = json.load(f)
    geoms_3857 = []
    for feat in gj["features"]:
        g = shape(feat["geometry"])
        if not g.intersects(clip_box):
            continue
        inter = g.intersection(clip_box)
        if inter.is_empty:
            continue
        # Transform polygon coordinates to EPSG:3857
        from shapely.ops import transform as shp_transform
        inter_3857 = shp_transform(lambda x, y, z=None: (merc_x(np.asarray(x)), merc_y(np.asarray(y))), inter)
        geoms_3857.append((inter_3857, 1))
    mx0, my0, mx1, my1 = merc_x(west), merc_y(south), merc_x(east), merc_y(north)
    tr = from_bounds(mx0, my0, mx1, my1, width, height)
    mask = rasterize(geoms_3857, out_shape=(height, width), transform=tr, fill=0, dtype=np.uint8)
    return mask > 0


def extract_isohyets(
    tif_path: pathlib.Path,
    bbox: tuple[float, float, float, float],
    levels: list[int],
    land_union,
    sigma: float = 1.2,
    simplify_tol: float = 0.05,
    sahel_boundaries: set[int] | None = None,
) -> list[dict]:
    west, south, east, north = bbox
    with rasterio.open(tif_path) as src:
        win = rasterio.windows.from_bounds(west - 0.5, south - 0.5, east + 0.5, north + 0.5, src.transform)
        win = win.round_offsets().round_lengths()
        arr = src.read(1, window=win).astype(np.float32)
        if src.nodata is not None:
            arr[arr == src.nodata] = np.nan
        arr[arr < -1e10] = np.nan
        tr = src.window_transform(win)
        h, w = arr.shape
        xs = tr.c + (np.arange(w) + 0.5) * tr.a
        ys = tr.f + (np.arange(h) + 0.5) * tr.e

    # Fill ocean NaNs smoothly before Gaussian contour extraction, then clip lines to land!
    valid = np.isfinite(arr)
    # Simple nearest/mean fill for ocean edges so contours cross coastlines cleanly before clipping
    from scipy.ndimage import distance_transform_edt
    if not valid.all():
        idx = distance_transform_edt(~valid, return_distances=False, return_indices=True)
        arr_filled = arr[tuple(idx)]
    else:
        arr_filled = arr
    smoothed = gaussian_filter(arr_filled, sigma=sigma)

    fig, ax = plt.subplots()
    cs = ax.contour(xs, ys, smoothed, levels=levels)
    clip_rect = box(west, south, east, north)
    land_clip = land_union.intersection(clip_rect)

    features = []
    for level, segs in zip(cs.levels, cs.allsegs):
        lv = int(round(level))
        lines = []
        for seg in segs:
            if len(seg) < 4:
                continue
            ls = LineString(seg)
            clipped = ls.intersection(land_clip)
            if clipped.is_empty:
                continue
            if clipped.geom_type == "LineString":
                if clipped.length > simplify_tol * 3:
                    lines.append(clipped.simplify(simplify_tol, preserve_topology=True))
            elif clipped.geom_type == "MultiLineString":
                for part in clipped.geoms:
                    if part.length > simplify_tol * 3:
                        lines.append(part.simplify(simplify_tol, preserve_topology=True))
        if lines:
            geom = lines[0] if len(lines) == 1 else MultiLineString(lines)
            props = {"mm": lv, "label": f"{lv} mm"}
            if sahel_boundaries is not None:
                props["sahel_boundary"] = lv in sahel_boundaries
            features.append({"geometry": geom, "properties": props})
    plt.close(fig)
    return features


def colorize_bins(values: np.ndarray, valid_mask: np.ndarray, bins: list[tuple[float, tuple[int, int, int]]], alpha: int = 215) -> Image.Image:
    h, w = values.shape
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    for idx, (thresh, rgb) in enumerate(bins):
        if idx == 0:
            sel = valid_mask & (values < thresh)
        else:
            prev = bins[idx - 1][0]
            sel = valid_mask & (values >= prev) & (values < thresh)
        rgba[sel, 0] = rgb[0]
        rgba[sel, 1] = rgb[1]
        rgba[sel, 2] = rgb[2]
        rgba[sel, 3] = alpha
    # Anything >= last threshold
    last_thresh, last_rgb = bins[-1]
    sel = valid_mask & (values >= last_thresh)
    rgba[sel, 0] = last_rgb[0]
    rgba[sel, 1] = last_rgb[1]
    rgba[sel, 2] = last_rgb[2]
    rgba[sel, 3] = alpha
    return Image.fromarray(rgba, mode="RGBA")


def hex_rgb(h: str) -> tuple[int, int, int]:
    h = h.lstrip("#")
    return (int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16))


# ===========================================================================
# PART 1: SAHEL DATASET
# ===========================================================================
def fetch_modis_colormap() -> dict[tuple[int, int, int], int]:
    xml_path = download_cached(
        "https://gibs.earthdata.nasa.gov/colormaps/v1.3/MODIS_IGBP_Land_Cover_Type.xml",
        "modis_igbp_colormap.xml",
    )
    root = ET.parse(xml_path).getroot()
    rgb_to_igbp: dict[tuple[int, int, int], int] = {}
    for entry in root.findall(".//ColorMapEntry"):
        rgb_str = entry.attrib.get("rgb", "")
        src_val = entry.attrib.get("sourceValue", "")
        if not rgb_str or not src_val:
            continue
        rgb = tuple(int(v) for v in rgb_str.split(","))
        # "0,17" -> 0
        igbp_id = int(src_val.split(",")[0])
        rgb_to_igbp[rgb] = igbp_id
    return rgb_to_igbp


def fetch_modis_sahel_mercator(bbox: tuple[float, float, float, float], width: int, height: int) -> np.ndarray:
    """Download zoom-6 NASA GIBS MODIS IGBP tiles (EPSG:3857) and resample nearest-neighbor to Sahel grid."""
    west, south, east, north = bbox
    z = 6
    n = 1 << z
    tile_span = 2.0 * MAX_MERC / n

    def lon_tx(lon): return int(math.floor((lon + 180.0) / 360.0 * n))
    def lat_ty(lat):
        lr = math.radians(lat)
        return int(math.floor((1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n))

    tx0, tx1 = lon_tx(west), lon_tx(east)
    ty0, ty1 = lat_ty(north), lat_ty(south)
    tiles_x = tx1 - tx0 + 1
    tiles_y = ty1 - ty0 + 1
    print(f"  fetching MODIS IGBP z={z} tiles ({tiles_x}x{tiles_y} = {tiles_x * tiles_y} tiles)...")

    tile_dir = CACHE / f"modis_z{z}"
    tile_dir.mkdir(exist_ok=True)

    def get_tile(tx: int, ty: int):
        p = tile_dir / f"{ty}_{tx}.png"
        if not p.exists() or p.stat().st_size == 0:
            u = f"https://gibs.earthdata.nasa.gov/wmts/epsg3857/best/MODIS_Combined_L3_IGBP_Land_Cover_Type_Annual/default/2022-01-01/GoogleMapsCompatible_Level8/{z}/{ty}/{tx}.png"
            r = SESSION.get(u, timeout=20)
            r.raise_for_status()
            p.write_bytes(r.content)
        return tx, ty, Image.open(p).convert("RGB")

    mosaic = Image.new("RGB", (tiles_x * 256, tiles_y * 256))
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(get_tile, tx, ty) for ty in range(ty0, ty1 + 1) for tx in range(tx0, tx1 + 1)]
        for fut in concurrent.futures.as_completed(futs):
            tx, ty, im = fut.result()
            mosaic.paste(im, ((tx - tx0) * 256, (ty - ty0) * 256))

    # Mosaic bounds in EPSG:3857
    m_west = -MAX_MERC + tx0 * tile_span
    m_east = -MAX_MERC + (tx1 + 1) * tile_span
    m_north = MAX_MERC - ty0 * tile_span
    m_south = MAX_MERC - (ty1 + 1) * tile_span

    # Map each output pixel center to mosaic pixel coordinate (nearest neighbor!)
    mx0, my0, mx1, my1 = merc_x(west), merc_y(south), merc_x(east), merc_y(north)
    xs = np.linspace(mx0, mx1, width, endpoint=False) + (mx1 - mx0) / (2.0 * width)
    ys = np.linspace(my1, my0, height, endpoint=False) - (my1 - my0) / (2.0 * height)
    m_cols = np.clip(np.floor((xs - m_west) / (m_east - m_west) * mosaic.width).astype(int), 0, mosaic.width - 1)
    m_rows = np.clip(np.floor((m_north - ys) / (m_north - m_south) * mosaic.height).astype(int), 0, mosaic.height - 1)

    m_arr = np.asarray(mosaic)
    sub = m_arr[m_rows[:, None], m_cols[None, :], :]  # (height, width, 3)

    rgb_to_igbp = fetch_modis_colormap()
    # Map RGB -> IGBP ID using vectorized uint32 key
    key_arr = (sub[:, :, 0].astype(np.uint32) << 16) | (sub[:, :, 1].astype(np.uint32) << 8) | sub[:, :, 2].astype(np.uint32)
    igbp = np.full((height, width), 255, dtype=np.uint8)
    for (r, g, b), val in rgb_to_igbp.items():
        k = (r << 16) | (g << 8) | b
        igbp[key_arr == k] = val

    # Reclassify to HKDSE 0..6:
    #   1: Barren / Desert (IGBP 16)
    #   2: Sparse Steppe & Shrubland (IGBP 6, 7)
    #   3: Dry Savanna & Sahel Grassland (IGBP 9, 10)
    #   4: Woody Savanna & Tropical Woodland (IGBP 1..5, 8)
    #   5: Cropland (IGBP 12)
    #   6: Cropland / Natural Vegetation Mosaic (IGBP 14)
    #   0: Water / Wetlands / Urban / Unclassified (IGBP 0, 11, 13, 15, 17, 255)
    lc = np.zeros((height, width), dtype=np.uint8)
    lc[igbp == 16] = 1
    lc[np.isin(igbp, [6, 7])] = 2
    lc[np.isin(igbp, [9, 10])] = 3
    lc[np.isin(igbp, [1, 2, 3, 4, 5, 8])] = 4
    lc[igbp == 12] = 5
    lc[igbp == 14] = 6
    return lc


def build_sahel(ne_files: dict[str, pathlib.Path]):
    print("\n=== Building Sahel Dataset ===")
    WEST, SOUTH, EAST, NORTH = -18.5, 4.5, 43.5, 24.5
    BBOX = (WEST, SOUTH, EAST, NORTH)
    WIDTH = 1400
    HEIGHT, lon2d, lat2d, _ = build_mercator_grid(WEST, SOUTH, EAST, NORTH, WIDTH)
    print(f"  Mercator grid: {WIDTH} x {HEIGHT}")

    # Land polygon
    with open(ne_files["ne_10m_land.geojson"], encoding="utf-8") as f:
        land_gj = json.load(f)
    clip_box = box(WEST - 1, SOUTH - 1, EAST + 1, NORTH + 1)
    land_union = unary_union([shape(ft["geometry"]).intersection(clip_box) for ft in land_gj["features"] if shape(ft["geometry"]).intersects(clip_box)])
    land_mask = land_mask_on_mercator(ne_files["ne_10m_land.geojson"], BBOX, WIDTH, HEIGHT)

    # 1. WorldClim 5m annual rainfall
    wc5 = ensure_worldclim(
        "wc2.1_5m_bio_12.tif",
        "https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_5m_bio.zip",
        "wc2.1_5m_bio.zip",
    )
    rain_merc = sample_geotiff_on_latlon(wc5, lon2d, lat2d, order=1)
    valid_rain = np.isfinite(rain_merc) & land_mask

    rain_bins = [
        (100, hex_rgb("#d9a05b")),
        (200, hex_rgb("#eed28d")),
        (400, hex_rgb("#b7e1ec")),
        (600, hex_rgb("#67bad6")),
        (800, hex_rgb("#2d86c2")),
        (1200, hex_rgb("#1c549a")),
    ]
    rain_img = colorize_bins(rain_merc, valid_rain, rain_bins, alpha=215)
    rain_img.save(SAHEL_OUT / "sahel_rainfall.png", optimize=True)
    print(f"  wrote sahel_rainfall.png ({(SAHEL_OUT / 'sahel_rainfall.png').stat().st_size // 1024} KB)")

    # Isohyets
    iso_feats = extract_isohyets(
        wc5, BBOX, [100, 200, 400, 600, 800, 1000], land_union, sigma=1.1, simplify_tol=0.06, sahel_boundaries={200, 600}
    )
    write_geojson(SAHEL_OUT / "sahel_isohyets.geojson", iso_feats, ndigits=3)

    # 2. MODIS IGBP Land Cover -> Vegetation & Cropland overlays
    lc_merc = fetch_modis_sahel_mercator(BBOX, WIDTH, HEIGHT)
    lc_merc = np.where(land_mask, lc_merc, 0)

    # Natural Vegetation overlay (classes 1..4; also fill underlying dry savanna/shrub faintly under 5..6? No, keep pure or fill?)
    # Keeping classes 1..4 on sahel_vegetation.png and classes 5..6 on sahel_cropland.png makes toggling Cropland crisp!
    # Under cropland (5, 6), show subtle savanna/steppe undertone on vegetation layer if cropland layer is turned off?
    # Better: show classes 1..4 cleanly, and show class 5/6 as pale semi-cultivated background ONLY on vegetation, OR keep separate!
    # Wait: if a user toggles Vegetation ON and Cropland OFF, gaps where cropland exists shouldn't look like holes;
    # filling 5..6 with class-3 savanna green on vegetation_only OR keeping 5..6 transparent is a choice.
    # Let's fill 5..6 on vegetation layer based on rainfall (<400mm -> class 2 steppe, >=400mm -> class 3 dry savanna) so Vegetation is a continuous natural biome backdrop!
    veg_lc = lc_merc.copy()
    crop_mask = (lc_merc == 5) | (lc_merc == 6)
    veg_lc[crop_mask & (rain_merc < 380)] = 2
    veg_lc[crop_mask & (rain_merc >= 380) & (rain_merc < 850)] = 3
    veg_lc[crop_mask & (rain_merc >= 850)] = 4

    veg_colors = {
        1: hex_rgb("#e5d3b3"),  # Barren / Sahara Desert
        2: hex_rgb("#d4a373"),  # Sparse Steppe & Shrubland
        3: hex_rgb("#9ab85d"),  # Dry Savanna & Sahel Grassland
        4: hex_rgb("#2f6f4e"),  # Woody Savanna & Tropical Woodland
    }
    veg_rgba = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    for k, rgb in veg_colors.items():
        sel = veg_lc == k
        veg_rgba[sel, :3] = rgb
        veg_rgba[sel, 3] = 205
    Image.fromarray(veg_rgba, mode="RGBA").save(SAHEL_OUT / "sahel_vegetation.png", optimize=True)
    print(f"  wrote sahel_vegetation.png ({(SAHEL_OUT / 'sahel_vegetation.png').stat().st_size // 1024} KB)")

    crop_rgba = np.zeros((HEIGHT, WIDTH, 4), dtype=np.uint8)
    sel_c5 = lc_merc == 5
    sel_c6 = lc_merc == 6
    crop_rgba[sel_c5, :3] = hex_rgb("#ea580c")
    crop_rgba[sel_c5, 3] = 230
    crop_rgba[sel_c6, :3] = hex_rgb("#f59e0b")
    crop_rgba[sel_c6, 3] = 210
    Image.fromarray(crop_rgba, mode="RGBA").save(SAHEL_OUT / "sahel_cropland.png", optimize=True)
    print(f"  wrote sahel_cropland.png ({(SAHEL_OUT / 'sahel_cropland.png').stat().st_size // 1024} KB)")

    # 3. Rivers, Lakes, Countries
    sahel_box = box(WEST, SOUTH, EAST, NORTH)
    primary_names = {
        "Niger": "Major exotic river crossing arid Mali & Niger; feeds the Inland Niger Delta (flood-recession rice/millet) and Office du Niger irrigation.",
        "Sénégal": "Exotic river fed by Fouta Djallon highlands; supports irrigated rice & recession cropping along Senegal–Mauritania border.",
        "Chari": "Supplies ~90% of Lake Chad inflow; supports lakeside recession farming & fishing.",
        "Logone": "Major tributary joining the Chari at N'Djamena to feed Lake Chad.",
        "White Nile": "Steady perennial flow from East African lakes; merges with Blue Nile at Khartoum.",
        "Blue Nile": "High seasonal summer flood from Ethiopian Highlands; feeds Sudan's Gezira gravity irrigation scheme.",
        "Nile": "Exotic lifeline through hyper-arid Sudan & Egypt (<100 mm rainfall).",
        "Volta": "Feeds Lake Volta; drains Burkina Faso & Ghana.",
        "Black Volta": "Western headstream of the Volta crossing Burkina Faso.",
        "White Volta": "Central Volta tributary draining northern Burkina Faso.",
        "Gambia": "Coastal river supporting rice & groundnut valleys in The Gambia & Senegal.",
        "Benue": "Main tributary of the lower Niger across Nigeria & Cameroon.",
        "Bani": "Joins the Niger at Mopti to form the fertile Inland Niger Delta.",
        "Atbara": "Seasonal tributary of the main Nile north of Khartoum.",
        "Sobat": "Eastern tributary of the White Nile draining Ethiopian foothills.",
    }
    keep_extra = {"Komadugu Yobe", "Sokoto", "Kaduna", "Bahr el  Zeraf", "Mountain Nile", "Abay", "El Bahr el Azraq", "El Bahr el Abyad", "Bamingui", "Ouham", "Oti", "Setit", "Tekeze"}

    with open(ne_files["ne_10m_rivers_lake_centerlines.geojson"], encoding="utf-8") as f:
        rivers_gj = json.load(f)
    river_feats = []
    for ft in rivers_gj["features"]:
        props = ft["properties"]
        name_en = (props.get("name_en") or props.get("name") or "").strip()
        sr = props.get("scalerank")
        sr_val = float(sr) if sr is not None else 99.0
        if not (sr_val <= 6.0 or name_en in primary_names or name_en in keep_extra):
            continue
        g = shape(ft["geometry"])
        if not g.intersects(sahel_box):
            continue
        clipped = g.intersection(sahel_box)
        if clipped.is_empty:
            continue
        if clipped.geom_type in ("LineString", "MultiLineString"):
            clipped = clipped.simplify(0.02, preserve_topology=True)
            is_primary = name_en in primary_names
            river_feats.append({
                "geometry": clipped,
                "properties": {
                    "name": name_en or (props.get("name") or "River"),
                    "scalerank": sr_val,
                    "primary": is_primary,
                    "note": primary_names.get(name_en, "Seasonal or tributary drainage channel."),
                },
            })
    write_geojson(SAHEL_OUT / "sahel_rivers.geojson", river_feats, ndigits=3)

    with open(ne_files["ne_10m_lakes.geojson"], encoding="utf-8") as f:
        lakes_gj = json.load(f)
    lake_feats = []
    for ft in lakes_gj["features"]:
        props = ft["properties"]
        name = (props.get("name_en") or props.get("name") or "").strip()
        sr = float(props.get("scalerank") or 99.0)
        if not (sr <= 6.0 or any(k in name for k in ("Chad", "Volta", "Nasser", "Tana", "Kainji", "Guiers", "Fitri"))):
            continue
        g = shape(ft["geometry"])
        if not g.intersects(sahel_box):
            continue
        clipped = g.intersection(sahel_box)
        if clipped.is_empty:
            continue
        lake_feats.append({
            "geometry": clipped.simplify(0.02, preserve_topology=True),
            "properties": {"name": name or "Lake"},
        })
    write_geojson(SAHEL_OUT / "sahel_lakes.geojson", lake_feats, ndigits=3)

    sahel_core_set = {
        "Senegal", "Mauritania", "Mali", "Burkina Faso", "Niger", "Nigeria",
        "Chad", "Sudan", "Eritrea", "Gambia", "The Gambia", "Cameroon", "South Sudan", "Ethiopia"
    }
    with open(ne_files["ne_50m_admin_0_countries.geojson"], encoding="utf-8") as f:
        cty_gj = json.load(f)
    cty_feats = []
    for ft in cty_gj["features"]:
        props = ft["properties"]
        name = (props.get("NAME_EN") or props.get("NAME") or props.get("ADMIN") or "").strip()
        g = shape(ft["geometry"])
        if not g.intersects(sahel_box):
            continue
        clipped = g.intersection(sahel_box)
        if clipped.is_empty:
            continue
        cty_feats.append({
            "geometry": clipped.simplify(0.03, preserve_topology=True),
            "properties": {"name": name, "sahel_core": name in sahel_core_set},
        })
    write_geojson(SAHEL_OUT / "sahel_countries.geojson", cty_feats, ndigits=3)

    # 4. Curated HKDSE CP5 Sahel Case Anchors
    anchors = [
        ("Senegal Peanut Basin (Kaolack)", 14.15, -16.07, "Commercial Cash-Crop Zone",
         "Rain-fed groundnut monoculture (450–650 mm); export pressure shortened fallow periods, causing severe soil exhaustion and wind erosion."),
        ("Office du Niger & Inland Delta (Mali)", 14.32, -5.05, "Exotic River Irrigation",
         "Diverts Niger River water into gravity canals for rice and dry-season vegetables inside the 300–450 mm semi-arid belt."),
        ("Yatenga Plateau (N. Burkina Faso)", 13.58, -2.42, "Appropriate Tech: Zaï & Stone Lines",
         "Farmers dig zaï planting pits with compost and lay contour stone bunds (diguettes) to trap storm sheet wash on crusted soils (+30–400% millet yield)."),
        ("Northern Niger Pastoral Belt (Tahoua/Agadez)", 16.50, 7.20, "Nomadic Herding (<200 mm)",
         "Hyper-arid to arid fringe; traditional transhumance adapts to patchy rains, but well drilling & rapid herd growth trigger overgrazing and desertification."),
        ("Maradi–Zinder Parkland (S. Niger)", 13.55, 7.60, "FMNR Agroforestry",
         "Farmer-Managed Natural Regeneration (FMNR) regrows native trees from rootstocks at near-zero cost, cutting wind speed and adding leaf-litter humus."),
        ("Kano Close-Settled Zone (N. Nigeria)", 12.00, 8.52, "Dense Sedentary Rain-Fed Farming",
         "~750–850 mm seasonal rainfall supports intensive rain-fed sorghum, millet, cowpea & integrated livestock-manure nutrient cycling."),
        ("Lake Chad Basin", 13.10, 14.15, "Shrinking Lake & Recession Cropping",
         "Fed ~90% by Chari–Logone rivers; climate variability + upstream irrigation shrank lake area dramatically, intensifying farmer–herder resource conflict."),
        ("Gezira Scheme (Sudan)", 14.40, 33.15, "Large-Scale Gravity Irrigation",
         "Located between Blue & White Nile (~250–350 mm arid belt); massive river diversion sustains cotton, sorghum & wheat despite huge Ep."),
    ]
    anchor_feats = [
        {
            "geometry": {"type": "Point", "coordinates": [round(lon, 3), round(lat, 3)]},
            "properties": {"name": name, "category": cat, "summary": summ},
        }
        for name, lat, lon, cat, summ in anchors
    ]
    write_geojson(SAHEL_OUT / "sahel_anchors.geojson", anchor_feats, ndigits=3)
    build_sahel_herder_routes()

    # 5. Probe JSON grid (0.25 deg) + Real North-South Sahel Transect Profile
    step = 0.25
    p_cols = int(round((EAST - WEST) / step))
    p_rows = int(round((NORTH - SOUTH) / step))
    p_lons = WEST + (np.arange(p_cols) + 0.5) * step
    p_lats = NORTH - (np.arange(p_rows) + 0.5) * step  # top-to-bottom
    plon2d, plat2d = np.meshgrid(p_lons, p_lats)

    prain = sample_geotiff_on_latlon(wc5, plon2d, plat2d, order=1)
    # Sample lc_merc at probe coordinates via Mercator grid indices
    mx0, my0, mx1, my1 = merc_x(WEST), merc_y(SOUTH), merc_x(EAST), merc_y(NORTH)
    px_col = np.clip(np.floor((merc_x(plon2d) - mx0) / (mx1 - mx0) * WIDTH).astype(int), 0, WIDTH - 1)
    px_row = np.clip(np.floor((my1 - merc_y(plat2d)) / (my1 - my0) * HEIGHT).astype(int), 0, HEIGHT - 1)
    plc = lc_merc[px_row, px_col]
    pmask = land_mask[px_row, px_col] & np.isfinite(prain)

    rain_flat = [int(round(v)) if ok else -1 for v, ok in zip(prain.ravel(), pmask.ravel())]
    lc_flat = [int(v) if ok else 0 for v, ok in zip(plc.ravel(), pmask.ravel())]

    # Compute N-S transect across West-Central Sahel (lon -8 to +16, lat 6.0 to 23.0 every 0.5 deg)
    transect = []
    lon_band = (p_lons >= -8.0) & (p_lons <= 16.0)
    for target_lat in np.arange(6.0, 23.25, 0.5):
        lat_band = np.abs(p_lats - target_lat) <= 0.35
        sub_mask = pmask[np.ix_(lat_band, lon_band)]
        sub_rain = prain[np.ix_(lat_band, lon_band)][sub_mask]
        sub_lc = plc[np.ix_(lat_band, lon_band)][sub_mask]
        n_tot = max(len(sub_lc), 1)
        transect.append({
            "lat": round(float(target_lat), 2),
            "rain": round(float(np.mean(sub_rain)), 0) if len(sub_rain) else 0,
            "desert": round(100.0 * float(np.sum(sub_lc == 1)) / n_tot, 1),
            "steppe": round(100.0 * float(np.sum(sub_lc == 2)) / n_tot, 1),
            "savanna": round(100.0 * float(np.sum(sub_lc == 3)) / n_tot, 1),
            "woodland": round(100.0 * float(np.sum(sub_lc == 4)) / n_tot, 1),
            "cropland": round(100.0 * float(np.sum((sub_lc == 5) | (sub_lc == 6))) / n_tot, 1),
        })

    probe_obj = {
        "bounds": [WEST, SOUTH, EAST, NORTH],
        "step": step,
        "cols": p_cols,
        "rows": p_rows,
        "rain": rain_flat,
        "lc": lc_flat,
        "profile": transect,
    }
    (SAHEL_OUT / "sahel_probe.json").write_text(json.dumps(probe_obj, separators=(",", ":")), encoding="utf-8")
    print(f"  wrote sahel_probe.json ({(SAHEL_OUT / 'sahel_probe.json').stat().st_size // 1024} KB)")

    # Sanity assertions
    def probe_pt(lat_q: float, lon_q: float):
        r = int(np.clip(math.floor((NORTH - lat_q) / step), 0, p_rows - 1))
        c = int(np.clip(math.floor((lon_q - WEST) / step), 0, p_cols - 1))
        return prain[r, c], int(plc[r, c])

    r_10n = next(x["rain"] for x in transect if x["lat"] == 10.0)
    r_15n = next(x["rain"] for x in transect if x["lat"] == 15.0)
    r_22n = next(x["rain"] for x in transect if x["lat"] == 22.0)
    n_crop_px = int(np.sum((lc_merc == 5) | (lc_merc == 6)))
    kano_r, kano_lc = probe_pt(12.0, 8.5)
    sahara_r, sahara_lc = probe_pt(21.0, 5.0)
    print(f"  [Sahel Assert] 10N={r_10n}mm, 15N={r_15n}mm, 22N={r_22n}mm, crop_px={n_crop_px}, Kano=(rain={kano_r:.0f}, lc={kano_lc}), Sahara=(rain={sahara_r:.0f}, lc={sahara_lc})")
    assert r_10n > 700, f"Expected 10N rainfall > 700, got {r_10n}"
    assert 150 <= r_15n <= 550, f"Expected 15N rainfall 150-550, got {r_15n}"
    assert r_22n < 80, f"Expected 22N rainfall < 80, got {r_22n}"
    assert n_crop_px > 5000, f"Expected > 5000 cropland pixels, got {n_crop_px}"
    assert sahara_lc == 1, f"Expected Sahara (21N, 5E) barren=1, got {sahara_lc}"


# ===========================================================================
# PART 2: SOUTHERN CALIFORNIA DATASET
# ===========================================================================
def fetch_terrarium_socal_mercator(bbox: tuple[float, float, float, float], width: int, height: int) -> np.ndarray:
    """Download AWS Mapzen Terrarium elevation tiles (z8) and sample onto SoCal EPSG:3857 grid."""
    west, south, east, north = bbox
    z = 8
    n = 1 << z
    tile_span = 2.0 * MAX_MERC / n

    def lon_tx(lon): return int(math.floor((lon + 180.0) / 360.0 * n))
    def lat_ty(lat):
        lr = math.radians(lat)
        return int(math.floor((1.0 - math.log(math.tan(lr) + 1.0 / math.cos(lr)) / math.pi) / 2.0 * n))

    tx0, tx1 = lon_tx(west), lon_tx(east)
    ty0, ty1 = lat_ty(north), lat_ty(south)
    tiles_x = tx1 - tx0 + 1
    tiles_y = ty1 - ty0 + 1
    print(f"  fetching Terrarium DEM z={z} tiles ({tiles_x}x{tiles_y} = {tiles_x * tiles_y} tiles)...")

    tile_dir = CACHE / f"terrarium_z{z}"
    tile_dir.mkdir(exist_ok=True)

    def get_tile(tx: int, ty: int):
        p = tile_dir / f"{ty}_{tx}.png"
        if not p.exists() or p.stat().st_size == 0:
            u = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{tx}/{ty}.png"
            r = SESSION.get(u, timeout=20)
            r.raise_for_status()
            p.write_bytes(r.content)
        return tx, ty, Image.open(p).convert("RGB")

    mosaic = np.zeros((tiles_y * 256, tiles_x * 256, 3), dtype=np.float32)
    with concurrent.futures.ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(get_tile, tx, ty) for ty in range(ty0, ty1 + 1) for tx in range(tx0, tx1 + 1)]
        for fut in concurrent.futures.as_completed(futs):
            tx, ty, im = fut.result()
            r0, c0 = (ty - ty0) * 256, (tx - tx0) * 256
            mosaic[r0:r0 + 256, c0:c0 + 256, :] = np.asarray(im, dtype=np.float32)

    elev_mosaic = (mosaic[:, :, 0] * 256.0 + mosaic[:, :, 1] + mosaic[:, :, 2] / 256.0) - 32768.0
    m_west = -MAX_MERC + tx0 * tile_span
    m_east = -MAX_MERC + (tx1 + 1) * tile_span
    m_north = MAX_MERC - ty0 * tile_span
    m_south = MAX_MERC - (ty1 + 1) * tile_span

    mx0, my0, mx1, my1 = merc_x(west), merc_y(south), merc_x(east), merc_y(north)
    xs = np.linspace(mx0, mx1, width, endpoint=False) + (mx1 - mx0) / (2.0 * width)
    ys = np.linspace(my1, my0, height, endpoint=False) - (my1 - my0) / (2.0 * height)
    col_f = (xs[None, :] - m_west) / (m_east - m_west) * mosaic.shape[1] - 0.5
    row_f = (m_north - ys[:, None]) / (m_north - m_south) * mosaic.shape[0] - 0.5
    row_f_2d, col_f_2d = np.broadcast_arrays(row_f, col_f)
    return map_coordinates(elev_mosaic, [row_f_2d, col_f_2d], order=1, mode="nearest")


def render_socal_relief(elev: np.ndarray, land_mask: np.ndarray, bbox: tuple[float, float, float, float]) -> Image.Image:
    """Multi-directional hillshade + hypsometric relief tint (highlighting <0m Salton Trough!)."""
    west, south, east, north = bbox
    h, w = elev.shape
    dx = (merc_x(east) - merc_x(west)) / w
    dy = (merc_y(north) - merc_y(south)) / h
    # Smooth elevation slightly to avoid tile-seam stair-stepping, compute gradient in meters
    e_s = gaussian_filter(elev, sigma=0.7)
    dz_dy, dz_dx = np.gradient(e_s, dy, dx)
    # Apply vertical exaggeration = 2.8 for crisp pedagogical relief
    exag = 2.8
    slope = np.arctan(exag * np.hypot(dz_dx, dz_dy))
    aspect = np.arctan2(-dz_dy, dz_dx)

    def hill(az_deg: float, alt_deg: float) -> np.ndarray:
        az = math.radians(az_deg)
        alt = math.radians(alt_deg)
        hs = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
        return np.clip(hs, 0.0, 1.0)

    hs = 0.65 * hill(315.0, 42.0) + 0.35 * hill(270.0, 38.0)
    shade = 0.52 + 0.58 * hs  # multiplier ~0.52..1.10

    # Smooth interpolated hypsometric ramp (keeps Salton Trough < 0 m visually distinct!)
    stops = [
        (-80.0, hex_rgb("#9ec5ab")),   # Below sea level Salton Trough (Imperial/Coachella)
        (-1.0,  hex_rgb("#bfd9c6")),
        (0.0,   hex_rgb("#ece6c8")),   # Alluvial valley floors & coastal plains
        (180.0, hex_rgb("#e0d2a8")),
        (550.0, hex_rgb("#cfa87a")),   # Foothills & Mojave basin floor
        (1200.0, hex_rgb("#a87b51")),  # Ranges (Coast, Transverse, Peninsular)
        (2100.0, hex_rgb("#7d5a44")),  # High mountain crests
        (3100.0, hex_rgb("#e2e8f0")),  # High Sierra peaks
    ]
    r = np.zeros_like(elev, dtype=np.float32)
    g = np.zeros_like(elev, dtype=np.float32)
    b = np.zeros_like(elev, dtype=np.float32)
    xp = [s[0] for s in stops]
    r[:] = np.interp(elev, xp, [s[1][0] for s in stops])
    g[:] = np.interp(elev, xp, [s[1][1] for s in stops])
    b[:] = np.interp(elev, xp, [s[1][2] for s in stops])

    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[:, :, 0] = np.clip(r * shade, 0, 255).astype(np.uint8)
    rgba[:, :, 1] = np.clip(g * shade, 0, 255).astype(np.uint8)
    rgba[:, :, 2] = np.clip(b * shade, 0, 255).astype(np.uint8)
    rgba[:, :, 3] = np.where(land_mask, 225, 0).astype(np.uint8)
    return Image.fromarray(rgba, mode="RGBA")


def fetch_socal_cropland_mercator(
    bbox: tuple[float, float, float, float],
    lon2d: np.ndarray,
    lat2d: np.ndarray,
    land_mask: np.ndarray,
) -> tuple[Image.Image, np.ndarray]:
    """Download USDA NASS CDL 2025 WMS in EPSG:4326, isolate cultivated cropland, warp to EPSG:3857."""
    west, south, east, north = bbox
    w_src, h_src = 1560, 1020
    cdl_path = CACHE / "socal_cdl_2025_4326.png"
    if not cdl_path.exists() or cdl_path.stat().st_size == 0:
        wms = (
            "https://nassgeodata.gmu.edu/CropScapeService/wms_cdlall?"
            + urllib.parse.urlencode({
                "SERVICE": "WMS",
                "VERSION": "1.1.1",
                "REQUEST": "GetMap",
                "LAYERS": "cdl_2025",
                "STYLES": "",
                "SRS": "EPSG:4326",
                "BBOX": f"{west},{south},{east},{north}",
                "WIDTH": str(w_src),
                "HEIGHT": str(h_src),
                "FORMAT": "image/png",
                "TRANSPARENT": "TRUE",
            })
        )
        download_cached(wms, "socal_cdl_2025_4326.png", timeout=60)

    img = Image.open(cdl_path).convert("RGBA")
    arr = np.asarray(img)

    # Exact non-crop USDA CDL 2025 RGBA tuples verified from Mojave, Sierra, LA, Ocean:
    non_crop_rgb = {
        (0, 0, 0),
        (255, 255, 255),
        (199, 215, 158),  # Shrubland (152)
        (233, 255, 190),  # Grassland / Pasture (176)
        (204, 191, 163),  # Barren (131)
        (156, 156, 156),  # Developed / Urban (121-124)
        (149, 206, 147),  # Evergreen / Mixed / Deciduous Forest (141-143)
        (77, 112, 163),   # Open Water (111)
        (128, 179, 179),  # Woody / Herbaceous Wetlands (190, 195)
        (212, 227, 252),  # Perennial Ice / Snow (112)
        (100, 100, 100),  # Background
    }
    alpha_ok = arr[:, :, 3] > 128
    rgb_key = (arr[:, :, 0].astype(np.uint32) << 16) | (arr[:, :, 1].astype(np.uint32) << 8) | arr[:, :, 2].astype(np.uint32)
    non_crop_keys = {(r << 16) | (g << 8) | b for (r, g, b) in non_crop_rgb}
    crop_4326 = alpha_ok & (~np.isin(rgb_key, list(non_crop_keys)))

    # Resample boolean crop mask to Mercator grid (nearest neighbor)
    col_f = np.clip(np.floor((lon2d - west) / (east - west) * w_src).astype(int), 0, w_src - 1)
    row_f = np.clip(np.floor((north - lat2d) / (north - south) * h_src).astype(int), 0, h_src - 1)
    crop_merc = crop_4326[row_f, col_f] & land_mask

    h, w = crop_merc.shape
    rgba = np.zeros((h, w, 4), dtype=np.uint8)
    rgba[crop_merc, :3] = hex_rgb("#16a34a")
    rgba[crop_merc, 3] = 225
    return Image.fromarray(rgba, mode="RGBA"), crop_merc


def query_arcgis_geojson(url: str, where: str = "1=1", bbox_str: str | None = None) -> dict:
    import hashlib, time
    params = {
        "where": where,
        "outFields": "*",
        "returnGeometry": "true",
        "outSR": "4326",
        "f": "geojson",
    }
    if bbox_str:
        params.update({
            "geometry": bbox_str,
            "geometryType": "esriGeometryEnvelope",
            "inSR": "4326",
            "spatialRel": "esriSpatialRelIntersects",
        })
    key = hashlib.md5((url + "|" + where + "|" + str(bbox_str)).encode()).hexdigest()[:16]
    cpath = CACHE / f"arcgis_{key}.json"
    if cpath.exists() and cpath.stat().st_size > 0:
        return json.loads(cpath.read_text(encoding="utf-8"))
    last_err = None
    for attempt in range(3):
        try:
            r = SESSION.get(url + "/query", params=params, timeout=60)
            r.raise_for_status()
            data = r.json()
            cpath.write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
            return data
        except Exception as exc:
            last_err = exc
            print(f"  [retry {attempt+1}/3] {url} -> {exc}")
            time.sleep(1.5 * (attempt + 1))
    raise last_err


def build_socal(ne_files: dict[str, pathlib.Path]):
    print("\n=== Building Southern California Dataset ===")
    WEST, SOUTH, EAST, NORTH = -121.6, 32.3, -113.8, 37.4
    BBOX = (WEST, SOUTH, EAST, NORTH)
    WIDTH = 1280
    HEIGHT, lon2d, lat2d, _ = build_mercator_grid(WEST, SOUTH, EAST, NORTH, WIDTH)
    print(f"  Mercator grid: {WIDTH} x {HEIGHT}")

    with open(ne_files["ne_10m_land.geojson"], encoding="utf-8") as f:
        land_gj = json.load(f)
    clip_box = box(WEST - 0.5, SOUTH - 0.5, EAST + 0.5, NORTH + 0.5)
    land_union = unary_union([shape(ft["geometry"]).intersection(clip_box) for ft in land_gj["features"] if shape(ft["geometry"]).intersects(clip_box)])
    land_mask = land_mask_on_mercator(ne_files["ne_10m_land.geojson"], BBOX, WIDTH, HEIGHT)

    # 1. Relief (AWS Terrarium z8)
    elev_merc = fetch_terrarium_socal_mercator(BBOX, WIDTH, HEIGHT)
    relief_img = render_socal_relief(elev_merc, land_mask, BBOX)
    relief_img.save(SOCAL_OUT / "socal_relief.png", optimize=True)
    print(f"  wrote socal_relief.png ({(SOCAL_OUT / 'socal_relief.png').stat().st_size // 1024} KB)")

    # 2. Rainfall (WorldClim 2.5m bio_12)
    wc25 = ensure_worldclim(
        "wc2.1_2.5m_bio_12.tif",
        "https://geodata.ucdavis.edu/climate/worldclim/2_1/base/wc2.1_2.5m_bio.zip",
        "wc2.1_2.5m_bio.zip",
    )
    rain_merc = sample_geotiff_on_latlon(wc25, lon2d, lat2d, order=1)
    valid_rain = np.isfinite(rain_merc) & land_mask
    rain_bins = [
        (100, hex_rgb("#d9a05b")),
        (200, hex_rgb("#eed28d")),
        (350, hex_rgb("#bae6fd")),
        (550, hex_rgb("#60a5fa")),
        (850, hex_rgb("#2563eb")),
    ]
    rain_img = colorize_bins(rain_merc, valid_rain, rain_bins, alpha=205)
    rain_img.save(SOCAL_OUT / "socal_rainfall.png", optimize=True)
    print(f"  wrote socal_rainfall.png ({(SOCAL_OUT / 'socal_rainfall.png').stat().st_size // 1024} KB)")

    iso_feats = extract_isohyets(wc25, BBOX, [100, 200, 350, 500, 750, 1000], land_union, sigma=1.1, simplify_tol=0.025)
    write_geojson(SOCAL_OUT / "socal_isohyets.geojson", iso_feats, ndigits=3)

    # 3. Real Cultivated Cropland (USDA CDL 2025)
    crop_img, crop_merc = fetch_socal_cropland_mercator(BBOX, lon2d, lat2d, land_mask)
    crop_img.save(SOCAL_OUT / "socal_cropland.png", optimize=True)
    print(f"  wrote socal_cropland.png ({(SOCAL_OUT / 'socal_cropland.png').stat().st_size // 1024} KB)")

    # 4. Human Modification: Authoritative Canals & Aqueducts
    socal_box = box(WEST, SOUTH, EAST, NORTH)
    water_features = []

    def add_lines(gj: dict, name_fn, meta_fn):
        for ft in gj.get("features", []):
            g_raw = ft.get("geometry")
            if not g_raw:
                continue
            g = shape(g_raw)
            if not g.intersects(socal_box):
                continue
            clipped = g.intersection(socal_box)
            if clipped.is_empty or clipped.geom_type not in ("LineString", "MultiLineString"):
                continue
            simp = clipped.simplify(0.004, preserve_topology=True)
            nm = name_fn(ft["properties"])
            meta = meta_fn(nm, ft["properties"])
            water_features.append({"geometry": simp, "properties": {"name": nm, **meta}})

    # SWP California Aqueduct + East Branch
    swp_gj = query_arcgis_geojson(
        "https://services7.arcgis.com/x74yAepfzbQsthyi/arcgis/rest/services/NHD_SWP_Aqueduct/FeatureServer/0",
        where="1=1",
        bbox_str=f"{WEST},{SOUTH},{EAST},{NORTH}",
    )
    add_lines(
        swp_gj,
        lambda p: p.get("GNIS_NAME") or "California Aqueduct (SWP)",
        lambda nm, p: {
            "system": "State Water Project (SWP)",
            "color": "#0284c7",
            "weight": 3.4,
            "role": "Transfers snowmelt from N. California (Sacramento–San Joaquin Delta) south through San Joaquin Valley and over the Tehachapi Mountains (587 m lift at Edmonston Pumping Plant) into Southern California.",
            "tradeoff": "High pumping electricity cost; delta ecological strain; supports large-scale Kern County commercial orchards & urban supply.",
        },
    )

    # CVP Federal Canals
    fed_gj = query_arcgis_geojson(
        "https://services6.arcgis.com/tm4zMFiu7sHSP7V1/arcgis/rest/services/Federal_Canals/FeatureServer/0",
        where="CANAL_MC IN ('Friant-Kern Canal','Delta Mendota Canal','California Aqueduct-San Luis','Madera Canal','Coalinga Canal')",
        bbox_str=f"{WEST},{SOUTH},{EAST},{NORTH}",
    )
    add_lines(
        fed_gj,
        lambda p: p.get("CANAL_MC") or "Federal Canal (CVP)",
        lambda nm, p: {
            "system": "Central Valley Project (CVP)",
            "color": "#4f46e5",
            "weight": 3.0,
            "role": "Federal Bureau of Reclamation canal distributing Sierra Nevada snowmelt (Friant Dam) and Delta water across the arid rain-shadow San Joaquin Valley.",
            "tradeoff": "Subsidised federal irrigation spurs intensive nut/fruit monoculture, soil salinisation on claypans, and severe groundwater overdraft during droughts.",
        },
    )

    # Local/Regional Aqueducts & Imperial Valley Canals
    local_names = (
        "'All American Canal'", "'Colorado River Aqueduct'", "'Los Angeles Aqueduct'",
        "'San Diego Aqueduct'", "'East Highline Canal'", "'Westside Main Canal'", "'Central Main Canal'"
    )
    loc_gj = query_arcgis_geojson(
        "https://services1.arcgis.com/afGgcgqM3caiSYv7/arcgis/rest/services/Canals_and_Aqueducts_Local/FeatureServer/0",
        where=f"Name IN ({','.join(local_names)})",
        bbox_str=f"{WEST},{SOUTH},{EAST},{NORTH}",
    )

    def loc_meta(nm: str, p: dict) -> dict:
        if "All American" in nm or "Highline" in nm or "Westside" in nm or "Central Main" in nm:
            return {
                "system": "All-American / Imperial Irrigation",
                "color": "#e11d48",
                "weight": 3.6 if "All American" in nm else 2.4,
                "role": "130-km gravity canal diverting Colorado River water at Imperial Dam into the below-sea-level Imperial Valley (<80 mm rain/yr).",
                "tradeoff": "Concrete lining cut desert sand seepage, but eliminated accidental seepage that once recharged cross-border Mexican aquifers; saline farm drainage feeds the Salton Sea.",
            }
        if "Colorado River Aqueduct" in nm:
            return {
                "system": "Colorado River Aqueduct (MWD)",
                "color": "#db2777",
                "weight": 3.2,
                "role": "390-km aqueduct pumping Colorado River water from Lake Havasu across the Mojave Desert to Coastal Southern California.",
                "tradeoff": "Sustains coastal urban/suburban growth & high-value horticulture, freeing local basins while sharpening interstate Colorado River allocation disputes.",
            }
        if "Los Angeles Aqueduct" in nm:
            return {
                "system": "Los Angeles Aqueduct (LADWP)",
                "color": "#9333ea",
                "weight": 3.0,
                "role": "Gravity pipeline/canal diverting Owens River snowmelt from the eastern Sierra Nevada rain shadow south to Los Angeles.",
                "tradeoff": "Desiccated Owens Lake into a major PM10 toxic dust hazard, forcing costly dust-mitigation flooding.",
            }
        return {
            "system": "San Diego Aqueduct",
            "color": "#be185d",
            "weight": 2.6,
            "role": "Delivers imported SWP and Colorado River water south through coastal San Diego valleys for avocados, nursery flowers, and citrus.",
            "tradeoff": "High imported water prices drive shift toward precision drip irrigation and ultra-high-value specialty horticulture.",
        }

    add_lines(loc_gj, lambda p: p.get("Name") or "Regional Canal", loc_meta)

    # Coachella Canal from USGS NHD Layer 6 across 3 tight tiles
    nhd_tiles = [
        (-115.45, 32.70, -115.10, 33.15),
        (-115.70, 33.15, -115.35, 33.45),
        (-116.18, 33.45, -115.70, 33.75),
    ]
    coachella_lines = []
    for w0, s0, e0, n0 in nhd_tiles:
        gj = query_arcgis_geojson(
            "https://hydro.nationalmap.gov/arcgis/rest/services/nhd/MapServer/6",
            where="ftype = 336 AND gnis_name LIKE '%Coachella%'",
            bbox_str=f"{w0},{s0},{e0},{n0}",
        )
        for ft in gj.get("features", []):
            if ft.get("geometry"):
                coachella_lines.append(shape(ft["geometry"]))
    if coachella_lines:
        merged_c = unary_union(coachella_lines).intersection(socal_box).simplify(0.004, preserve_topology=True)
        water_features.append({
            "geometry": merged_c,
            "properties": {
                "name": "Coachella Canal",
                "system": "All-American / Coachella Branch",
                "color": "#f43f5e",
                "weight": 3.2,
                "role": "198-km branch of the All-American Canal curving northwest along the Salton Sea into the hyper-arid Coachella Valley (dates, table grapes, winter vegetables).",
                "tradeoff": "Concrete-lined to conserve Colorado River water; high evaporation (>2,000 mm Ep) requires subsurface tile drains and drip emitters to prevent salinisation.",
            },
        })
    write_geojson(SOCAL_OUT / "socal_water_projects.geojson", water_features, ndigits=4)

    # Natural Rivers & Lakes in SoCal (Colorado River, San Joaquin River, Salinas River, Salton Sea, Lake Havasu)
    with open(ne_files["ne_10m_rivers_lake_centerlines.geojson"], encoding="utf-8") as f:
        rivers_gj = json.load(f)
    rl_feats = []
    for ft in rivers_gj["features"]:
        nm = (ft["properties"].get("name_en") or ft["properties"].get("name") or "").strip()
        g = shape(ft["geometry"])
        if not g.intersects(socal_box):
            continue
        clipped = g.intersection(socal_box)
        if not clipped.is_empty and clipped.geom_type in ("LineString", "MultiLineString"):
            rl_feats.append({
                "geometry": clipped.simplify(0.006, preserve_topology=True),
                "properties": {"kind": "river", "name": nm or "River"},
            })
    with open(ne_files["ne_10m_lakes.geojson"], encoding="utf-8") as f:
        lakes_gj = json.load(f)
    for ft in lakes_gj["features"]:
        nm = (ft["properties"].get("name_en") or ft["properties"].get("name") or "").strip()
        g = shape(ft["geometry"])
        if not g.intersects(socal_box):
            continue
        clipped = g.intersection(socal_box)
        if not clipped.is_empty:
            rl_feats.append({
                "geometry": clipped.simplify(0.006, preserve_topology=True),
                "properties": {"kind": "lake", "name": nm or "Lake"},
            })
    write_geojson(SOCAL_OUT / "socal_rivers_lakes.geojson", rl_feats, ndigits=4)

    # Infrastructure & Hazard Landmarks
    infra = [
        ("Edmonston Pumping Plant", 34.941, -118.826, "Pumping Station",
         "Lifts SWP California Aqueduct water 587 m in a single vertical step over the Tehachapi Mountains into Southern California."),
        ("San Luis Reservoir", 37.058, -121.110, "Storage Reservoir",
         "Shared off-stream reservoir for SWP & CVP, storing winter Sacramento–San Joaquin Delta water for dry summer irrigation."),
        ("Friant Dam (Millerton Lake)", 37.000, -119.705, "Diversion Dam",
         "Impounds Sierra Nevada snowmelt on the San Joaquin River to feed the 244-km Friant-Kern Canal."),
        ("Parker Dam / Lake Havasu", 34.296, -114.140, "River Intake",
         "Diversion intake for the Metropolitan Water District's 390-km Colorado River Aqueduct."),
        ("Imperial Dam", 32.883, -114.467, "River Diversion",
         "Diverts Colorado River water into the gravity-fed All-American and Coachella Canals."),
        ("Salton Sea (Drainage Sink)", 33.320, -115.830, "Negative Trade-off",
         "Closed below-sea-level basin receiving saline & fertiliser-rich Imperial Valley drain water; shrinking shoreline exposes toxic dust."),
        ("Owens Dry Lake", 36.440, -117.960, "Negative Trade-off",
         "Desiccated by LA Aqueduct diversions since 1913; became the largest source of PM10 dust storms in the US until costly mitigation."),
        ("Mendota / Westside Subsidence Zone", 36.620, -120.380, "Negative Trade-off",
         "Over-pumping of deep confined aquifers during droughts caused >8 m of land subsidence and permanent aquifer compaction."),
    ]
    infra_feats = [
        {
            "geometry": {"type": "Point", "coordinates": [round(lon, 4), round(lat, 4)]},
            "properties": {"name": nm, "kind": kind, "note": note},
        }
        for nm, lat, lon, kind, note in infra
    ]
    write_geojson(SOCAL_OUT / "socal_infrastructure.geojson", infra_feats, ndigits=4)

    # 5. Farming System Zones (HKDSE synthesis polygons)
    zones_spec = [
        (1, "Imperial & Coachella Irrigated Desert Oasis",
         Polygon([(-116.45, 33.85), (-115.90, 33.85), (-115.00, 33.15), (-114.65, 32.62), (-115.85, 32.62), (-116.15, 33.35)]),
         "#e11d48", "Intensive Year-Round Irrigated Cash & Forage Cropping",
         "< 100 mm/yr (hyper-arid rain shadow, Ep > 2,000 mm)",
         "Below sea level (−70 m to 0 m Salton Trough); flat alluvial floor",
         "All-American & Coachella Canals + concrete lining + subsurface tile drains + drip emitters",
         "Winter lettuce/vegetables, alfalfa, dates, table grapes, sugar beets",
         "Severe topsoil salinisation risk; drainage runoff pollutes Salton Sea; canal lining cut Mexican groundwater recharge"),
        (2, "Southern San Joaquin Valley Agribusiness",
         Polygon([(-120.75, 37.35), (-119.55, 37.35), (-118.65, 35.15), (-118.95, 34.90), (-119.65, 35.10), (-120.75, 36.45)]),
         "#16a34a", "Large-Scale Capital-Intensive Mechanized Commercial Farming",
         "150–260 mm/yr (Coast Ranges rain shadow; dry hot summer)",
         "Flat alluvial basin (40–150 m) ideal for heavy tractors & laser-leveled fields",
         "SWP California Aqueduct, CVP Friant-Kern & Delta-Mendota Canals, deep tube wells, GIS/GPS precision drip",
         "Almonds, pistachios, table/wine grapes, citrus, cotton, tomatoes, dairy feed",
         "Groundwater overdraft & >8 m land subsidence; nitrate leaching; heavy reliance on imported Sierra snowmelt"),
        (3, "Coastal Plains & Valleys Market Gardening",
         Polygon([(-121.55, 36.95), (-121.05, 36.55), (-120.45, 34.85), (-119.05, 34.35), (-117.10, 33.55), (-116.95, 32.55), (-117.35, 32.55), (-118.45, 33.70), (-120.65, 34.45), (-121.55, 36.25)]),
         "#0284c7", "High-Value Horticulture, Market Gardening & Orchards",
         "300–550 mm/yr winter rain + cool marine fog; frost-free coastal microclimate",
         "Narrow coastal terraces & alluvial valleys (Salinas, Santa Maria, Oxnard, N. San Diego)",
         "Local groundwater + State Water & San Diego Aqueduct imports + plastic greenhouses & drip fertigation",
         "Strawberries, avocados, lettuce, broccoli, cut flowers, citrus, vineyards",
         "Coastal saltwater intrusion from over-pumping; urban-sprawl land competition; fertiliser runoff"),
        (4, "Mountain Ranges & Orographic Catchments",
         Polygon([(-119.45, 37.35), (-118.00, 37.35), (-117.85, 35.25), (-116.55, 34.35), (-116.25, 32.58), (-116.85, 32.58), (-117.55, 34.05), (-118.95, 34.75), (-118.65, 35.25)]),
         "#7c3aed", "Watershed Forestry, Extensive Ranching & Snowpack Storage",
         "500–1,200+ mm/yr (orographic uplift of moist Pacific westerlies)",
         "Steep slopes 500–3,500+ m (Sierra Nevada, Transverse & Peninsular Ranges); thin stony soils",
         "Major dams & reservoirs (Friant/Millerton, Isabella, Pine Flat) capture snowmelt for lowland canals",
         "Timber watershed protection & limited extensive foothill grazing (too steep/cold for cropping)",
         "Wildfire risk; climate warming shrinks Sierra snowpack storage"),
        (5, "Mojave & Colorado Rain-Shadow Desert",
         Polygon([(-118.00, 37.35), (-113.85, 37.35), (-113.85, 33.65), (-115.25, 33.65), (-116.45, 34.35), (-117.85, 35.25)]),
         "#d97706", "Un-irrigated Arid Rangeland / Non-Agricultural Desert",
         "< 140 mm/yr (double rain shadow east of Coast & Sierra/Transverse Ranges)",
         "Basin-and-range desert (300–1,400 m) with salt flats & alluvial fans",
         "Lacks bulk agricultural irrigation canals (CRA passes across only to supply coastal cities)",
         "Virtually no cropping except isolated center-pivot alfalfa patches along Mojave River",
         "Proves physical climate constraint dominates wherever human water transfer is absent"),
    ]
    zone_feats = []
    for zid, name, poly, color, ftype, rsum, relsum, hmod, crops, tradeoffs in zones_spec:
        clipped = poly.intersection(land_union)
        if clipped.is_empty:
            continue
        zone_feats.append({
            "geometry": clipped.simplify(0.01, preserve_topology=True),
            "properties": {
                "zone_id": zid,
                "name": name,
                "color": color,
                "farming_type": ftype,
                "rainfall_summary": rsum,
                "relief_summary": relsum,
                "human_mod": hmod,
                "key_crops": crops,
                "tradeoffs": tradeoffs,
            },
        })
    write_geojson(SOCAL_OUT / "socal_farming_zones.geojson", zone_feats, ndigits=3)

    # Landform labels + Pacific Moisture Wind Arrows
    landforms = [
        ("Sierra Nevada (up to 4,400 m)", 36.45, -118.45, "Mountain Range"),
        ("Coast Ranges", 35.85, -120.85, "Mountain Range"),
        ("Transverse Ranges", 34.48, -118.70, "Mountain Range"),
        ("Tehachapi Mts (587 m pump lift)", 34.98, -118.62, "Mountain Barrier"),
        ("Peninsular Ranges (Laguna Mts)", 33.05, -116.52, "Mountain Barrier"),
        ("San Joaquin Valley", 36.25, -119.65, "Alluvial Basin"),
        ("Mojave Desert (Rain Shadow)", 35.05, -115.70, "Rain Shadow"),
        ("Imperial Valley (−70 m to 0 m)", 32.92, -115.52, "Irrigated Trough"),
        ("Coachella Valley", 33.66, -116.16, "Irrigated Trough"),
        ("Salinas Valley", 36.35, -121.30, "Coastal Valley"),
    ]
    lf_feats = [
        {
            "geometry": {"type": "Point", "coordinates": [round(lon, 3), round(lat, 3)]},
            "properties": {"name": nm, "kind": kind},
        }
        for nm, lat, lon, kind in landforms
    ]
    write_geojson(SOCAL_OUT / "socal_landforms.geojson", lf_feats, ndigits=3)

    winds = [
        ("Moist Pacific Westerlies (Winter)", [(-121.35, 35.20), (-120.45, 35.40)]),
        ("Moist Pacific Westerlies (Winter)", [(-119.90, 33.90), (-118.90, 34.25)]),
        ("Moist Onshore Flow -> Orographic Uplift", [(-117.95, 32.65), (-116.95, 32.85)]),
    ]
    wind_feats = [
        {"geometry": LineString(pts), "properties": {"label": lbl}}
        for lbl, pts in winds
    ]
    write_geojson(SOCAL_OUT / "socal_wind_arrows.geojson", wind_feats, ndigits=3)

    # 6. Probe grid (0.05 deg) + TWO real W-E Cross-Section Profiles
    step = 0.05
    p_cols = int(round((EAST - WEST) / step))
    p_rows = int(round((NORTH - SOUTH) / step))
    p_lons = WEST + (np.arange(p_cols) + 0.5) * step
    p_lats = NORTH - (np.arange(p_rows) + 0.5) * step
    plon2d, plat2d = np.meshgrid(p_lons, p_lats)

    prain = sample_geotiff_on_latlon(wc25, plon2d, plat2d, order=1)
    mx0, my0, mx1, my1 = merc_x(WEST), merc_y(SOUTH), merc_x(EAST), merc_y(NORTH)
    px_col = np.clip(np.floor((merc_x(plon2d) - mx0) / (mx1 - mx0) * WIDTH).astype(int), 0, WIDTH - 1)
    px_row = np.clip(np.floor((my1 - merc_y(plat2d)) / (my1 - my0) * HEIGHT).astype(int), 0, HEIGHT - 1)
    pelev = elev_merc[px_row, px_col]
    pcrop = crop_merc[px_row, px_col]
    pmask = land_mask[px_row, px_col] & np.isfinite(prain)

    # Rasterize zone_id onto probe grid
    zone_tr = from_bounds(WEST, SOUTH, EAST, NORTH, p_cols, p_rows)
    zone_shapes = [(shape(ft["geometry"]), ft["properties"]["zone_id"]) for ft in zone_feats]
    pzone = rasterize(zone_shapes, out_shape=(p_rows, p_cols), transform=zone_tr, fill=0, dtype=np.uint8)

    def sample_transect(lat_fixed: float, lon_start: float, lon_end: float, n_pts: int = 120):
        t_lons = np.linspace(lon_start, lon_end, n_pts)
        t_lats = np.full(n_pts, lat_fixed)
        t_rain = sample_geotiff_on_latlon(wc25, t_lons[None, :], t_lats[None, :], order=1)[0]
        tc = np.clip(np.floor((merc_x(t_lons) - mx0) / (mx1 - mx0) * WIDTH).astype(int), 0, WIDTH - 1)
        tr = np.clip(np.floor((my1 - merc_y(t_lats)) / (my1 - my0) * HEIGHT).astype(int), 0, HEIGHT - 1)
        t_elev = elev_merc[tr, tc]
        # Compute 3x3 px cropland fraction around each transect pixel for cleaner density bar
        t_crop = []
        for r_i, c_i in zip(tr, tc):
            r0, r1 = max(0, r_i - 2), min(HEIGHT, r_i + 3)
            c0, c1 = max(0, c_i - 2), min(WIDTH, c_i + 3)
            t_crop.append(round(100.0 * float(np.mean(crop_merc[r0:r1, c0:c1])), 1))
        pts = []
        for lo, la, el, rn, cr in zip(t_lons, t_lats, t_elev, t_rain, t_crop):
            pts.append({
                "lon": round(float(lo), 3),
                "lat": round(float(la), 3),
                "elev": int(round(float(el))),
                "rain": int(round(float(rn))) if np.isfinite(rn) else 0,
                "crop": cr,
            })
        return pts

    transects = {
        "imperial": {
            "title": "32.85°N Transect: Pacific Coast → Peninsular Ranges → Imperial Valley",
            "lat": 32.85,
            "lonStart": -117.28,
            "lonEnd": -114.55,
            "labels": [
                {"lon": -117.15, "text": "San Diego Coast"},
                {"lon": -116.45, "text": "Peninsular Ranges (Orographic Rain)"},
                {"lon": -115.55, "text": "Imperial Valley (<0 m, Rain Shadow + All-American Canal)"},
                {"lon": -114.65, "text": "Colorado R."},
            ],
            "points": sample_transect(32.85, -117.28, -114.55, 110),
        },
        "san_joaquin": {
            "title": "35.55°N Transect: Coast Ranges → San Joaquin Valley → Sierra Nevada → Mojave",
            "lat": 35.55,
            "lonStart": -121.10,
            "lonEnd": -115.25,
            "labels": [
                {"lon": -120.75, "text": "Coast Ranges"},
                {"lon": -119.35, "text": "S. San Joaquin (SWP + CVP Irrigated)"},
                {"lon": -118.45, "text": "Sierra Nevada (Orographic Barrier)"},
                {"lon": -116.20, "text": "Mojave Desert (Un-irrigated Rain Shadow)"},
            ],
            "points": sample_transect(35.55, -121.10, -115.25, 120),
        },
    }

    probe_obj = {
        "bounds": [WEST, SOUTH, EAST, NORTH],
        "step": step,
        "cols": p_cols,
        "rows": p_rows,
        "elev": [int(round(e)) if ok else -9999 for e, ok in zip(pelev.ravel(), pmask.ravel())],
        "rain": [int(round(r)) if ok else -1 for r, ok in zip(prain.ravel(), pmask.ravel())],
        "crop": [1 if (ok and c) else 0 for c, ok in zip(pcrop.ravel(), pmask.ravel())],
        "zone": [int(z) if ok else 0 for z, ok in zip(pzone.ravel(), pmask.ravel())],
        "transects": transects,
    }
    (SOCAL_OUT / "socal_probe.json").write_text(json.dumps(probe_obj, separators=(",", ":")), encoding="utf-8")
    print(f"  wrote socal_probe.json ({(SOCAL_OUT / 'socal_probe.json').stat().st_size // 1024} KB)")

    # Geographic Sanity Assertions
    def crop_density_window(lat_q: float, lon_q: float, half_deg: float = 0.15) -> float:
        w = (np.abs(lat2d - lat_q) <= half_deg) & (np.abs(lon2d - lon_q) <= half_deg)
        return float(np.mean(crop_merc[w]))

    def elev_rain_pt(lat_q: float, lon_q: float):
        r = int(np.clip(math.floor((NORTH - lat_q) / step), 0, p_rows - 1))
        c = int(np.clip(math.floor((lon_q - WEST) / step), 0, p_cols - 1))
        return float(pelev[r, c]), float(prain[r, c])

    imp_e, imp_r = elev_rain_pt(32.85, -115.55)
    imp_c = crop_density_window(32.85, -115.55)
    sj_e, sj_r = elev_rain_pt(36.35, -119.65)
    sj_c = crop_density_window(36.35, -119.65)
    moj_e, moj_r = elev_rain_pt(35.0, -116.1)
    moj_c = crop_density_window(35.0, -116.1)
    pen_e, pen_r = elev_rain_pt(32.85, -116.45)

    print(f"  [SoCal Assert] Imperial=(elev={imp_e:.0f}m, rain={imp_r:.0f}mm, crop={imp_c:.1%}), "
          f"SanJoaquin=(elev={sj_e:.0f}m, rain={sj_r:.0f}mm, crop={sj_c:.1%}), "
          f"Mojave=(elev={moj_e:.0f}m, rain={moj_r:.0f}mm, crop={moj_c:.1%}), "
          f"Peninsular=(elev={pen_e:.0f}m, rain={pen_r:.0f}mm)")

    assert imp_e < 0, f"Imperial Valley should be below sea level, got {imp_e}"
    assert imp_r < 110, f"Imperial Valley rainfall should be <110mm, got {imp_r}"
    assert imp_c > 0.35, f"Imperial Valley cropland density expected >35%, got {imp_c:.1%}"
    assert 40 <= sj_e <= 180 and sj_r < 280 and sj_c > 0.35, f"San Joaquin check failed: {(sj_e, sj_r, sj_c)}"
    assert moj_r < 160 and moj_c < 0.02, f"Mojave check failed: {(moj_r, moj_c)}"
    assert pen_e > 1000 and pen_r > 400, f"Peninsular Ranges orographic check failed: {(pen_e, pen_r)}"


def main():
    ne_files = ensure_natural_earth()
    build_sahel(ne_files)
    build_socal(ne_files)
    print("\nALL CP5 GIS DATA ASSETS BUILT & VERIFIED SUCCESSFULLY.")


if __name__ == "__main__":
    main()
