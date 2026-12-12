#!/usr/bin/env python3
"""
Build real-data GIS layers and publication-grade static GIS map for the
Tai Chung Hau River Fieldwork (Sites A-C, Sai Kung, 12 Dec 2026).

Pure Python 3 stdlib + Pillow (no numpy/matplotlib required).
Data sources:
  - OpenStreetMap 0.6 API (stream channels, confluence, culverts, roads)
  - AWS Terrain Tiles / Mapzen Terrarium z15 DEM (elevation, hillshade, slope, 20 m contours)
  - Esri World Imagery tiles (z16 overview & z18 confluence inset for static GIS map)
"""

from __future__ import annotations

import io
import json
import math
import pathlib
import urllib.request
import xml.etree.ElementTree as ET
from collections import defaultdict
from PIL import Image, ImageDraw, ImageFont

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT_DATA = ROOT / "maps" / "cp2-tai-chung-hau" / "data"
OUT_STATIC_REPO = ROOT / "notes" / "assets" / "cp2" / "map-tai-chung-hau-gis-sites.png"
OUT_STATIC_DRIVE = pathlib.Path("/tmp/fieldtrip_upload/GIS Map - Tai Chung Hau River Sites (WGS84).png")
CACHE = pathlib.Path("/tmp/cp2_tch_cache")

OUT_DATA.mkdir(parents=True, exist_ok=True)
OUT_STATIC_REPO.parent.mkdir(parents=True, exist_ok=True)
OUT_STATIC_DRIVE.parent.mkdir(parents=True, exist_ok=True)
CACHE.mkdir(parents=True, exist_ok=True)

WEST, SOUTH, EAST, NORTH = 114.2495, 22.3655, 114.2655, 22.3810
MAX_MERC = 20037508.342789244
CONFLUENCE_NODE = (22.3728503, 114.2596852)

SITES = [
    {
        "id": "A",
        "name": "Site A — Upper/Middle Pool",
        "short": "Site A",
        "lat": 22.37363,
        "lon": 114.25660,
        "map_elev_m": 25.1,
        "time_hkt": "11:07–11:33",
        "course": "Western tributary · Upper/middle course (below weir & pumping station)",
        "width_m": 4.67,
        "depth_m": 0.3818,
        "area_m2": 1.783006,
        "velocity_ms": 0.134,
        "discharge_m3s": 0.238923,
        "temp_c": 20.0,
        "turbidity": "1*",
        "floating_matter": 3,
        "phosphorous_mgl": 0.05,
        "ammonia_nitrate_mgl": 0.005,
        "ph": 9.18,
        "do_pct": 159.7,
        "salinity_ppt": 0,
        "ec": 0.07,
        "bedload_samples": "1–3",
        "bedload_max_cm": 4.73,
        "bedload_min_cm": 2.43,
        "roundness": 3.67,
        "bedload_clasts": [
            {"sample": 1, "max_cm": 2.5, "min_cm": 1.6, "roundness": 5.0, "label": "Rounded"},
            {"sample": 2, "max_cm": 8.2, "min_cm": 3.4, "roundness": 2.0, "label": "Angular"},
            {"sample": 3, "max_cm": 3.5, "min_cm": 2.3, "roundness": 4.0, "label": "Sub-rounded"},
        ],
        "photo": "../../notes/assets/cp2/photo-tai-chung-hau-site-a-steps.jpg",
        "photo_alt": "../../notes/assets/cp2/photo-tai-chung-hau-site-a-channel.jpg",
        "takeaway": "Woodland step-pool with large immobile boulders: high roughness slows flow (0.134 m/s), while cascading chutes supersaturate DO (159.7%).",
    },
    {
        "id": "B",
        "name": "Site B — Shallow Riffle",
        "short": "Site B",
        "lat": 22.37298,
        "lon": 114.25952,
        "map_elev_m": 6.4,
        "time_hkt": "12:08",
        "course": "Western tributary · Pre-confluence (below Tai Chung Hau Rd bridge)",
        "width_m": 2.60,
        "depth_m": 0.10614,
        "area_m2": 0.275964,
        "velocity_ms": 0.291,
        "discharge_m3s": 0.080306,
        "temp_c": 20.6,
        "turbidity": "1*",
        "floating_matter": 2,
        "phosphorous_mgl": 0.05,
        "ammonia_nitrate_mgl": 0.005,
        "ph": 8.84,
        "do_pct": 94.1,
        "salinity_ppt": 0,
        "ec": 0.08,
        "bedload_samples": "7–9",
        "bedload_max_cm": 9.23,
        "bedload_min_cm": 2.07,
        "roundness": 4.17,
        "bedload_clasts": [
            {"sample": 7, "max_cm": 8.2, "min_cm": 2.8, "roundness": 5.0, "label": "Rounded"},
            {"sample": 8, "max_cm": 11.8, "min_cm": 2.1, "roundness": 3.0, "label": "Sub-angular"},
            {"sample": 9, "max_cm": 7.7, "min_cm": 1.3, "roundness": 4.5, "label": "Sub-rounded/Rounded"},
        ],
        "photo": "../../notes/assets/cp2/photo-tai-chung-hau-site-b-riffle.jpg",
        "photo_alt": None,
        "takeaway": "Narrow, shallow cobble riffle (0.276 m² corrected area) funnels flow to the fastest velocity (0.291 m/s) with the highest pebble roundness (4.17).",
    },
    {
        "id": "C",
        "name": "Site C — Lower Post-Confluence",
        "short": "Site C",
        "lat": 22.37286,
        "lon": 114.25970,
        "map_elev_m": 5.0,
        "time_hkt": "12:19",
        "course": "Main stem · Lower course (immediately below Pak Kong confluence, beside Sai Kung Hwy viaduct)",
        "width_m": 4.90,
        "depth_m": 0.496,
        "area_m2": 2.4304,
        "velocity_ms": 0.271,
        "discharge_m3s": 0.658638,
        "temp_c": 20.8,
        "turbidity": "1*",
        "floating_matter": 2,
        "phosphorous_mgl": 0.05,
        "ammonia_nitrate_mgl": 0.005,
        "ph": 8.60,
        "do_pct": 93.8,
        "salinity_ppt": 0,
        "ec": 0.08,
        "bedload_samples": "4–6",
        "bedload_max_cm": 7.73,
        "bedload_min_cm": 4.87,
        "roundness": 3.33,
        "bedload_clasts": [
            {"sample": 4, "max_cm": 9.2, "min_cm": 4.5, "roundness": 3.0, "label": "Sub-angular"},
            {"sample": 5, "max_cm": 6.6, "min_cm": 6.1, "roundness": 4.0, "label": "Sub-rounded"},
            {"sample": 6, "max_cm": 7.4, "min_cm": 4.0, "roundness": 3.0, "label": "Sub-angular"},
        ],
        "photo": "../../notes/assets/cp2/photo-tai-chung-hau-site-c-viaduct.jpg",
        "photo_alt": None,
        "takeaway": "Pak Kong tributary inflow multiplies discharge 8.2x (to 0.659 m³/s); smoother bed & deep cross-section sustain brisk flow (0.271 m/s).",
    },
]


def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    r = 6371000.0
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = math.radians(lat2 - lat1)
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2.0) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2.0) ** 2
    return 2.0 * r * math.atan2(math.sqrt(a), math.sqrt(1.0 - a))


def merc_x(lon: float) -> float:
    return lon * MAX_MERC / 180.0


def merc_y(lat: float) -> float:
    return math.log(math.tan(math.pi / 4.0 + math.radians(lat) / 2.0)) * MAX_MERC / math.pi


def inv_lon(mx: float) -> float:
    return mx * 180.0 / MAX_MERC


def inv_lat(my: float) -> float:
    return math.degrees(2.0 * math.atan(math.exp(my * math.pi / MAX_MERC)) - math.pi / 2.0)


def fetch_cached(url: str, cache_name: str) -> bytes:
    fp = CACHE / cache_name
    if fp.exists() and fp.stat().st_size > 0:
        return fp.read_bytes()
    req = urllib.request.Request(url, headers={"User-Agent": "NPLGIS-CP2-Builder/1.0"})
    with urllib.request.urlopen(req, timeout=20) as resp:
        data = resp.read()
    fp.write_bytes(data)
    return data


def stitch_xyz_mercator(
    url_tpl: str,
    cache_prefix: str,
    z: int,
    west: float,
    south: float,
    east: float,
    north: float,
    out_w: int,
    out_h: int,
    resample=Image.Resampling.BICUBIC,
) -> Image.Image:
    n = 2 ** z
    xf0 = (west + 180.0) / 360.0 * n
    xf1 = (east + 180.0) / 360.0 * n
    yf0 = (1.0 - math.asinh(math.tan(math.radians(north))) / math.pi) / 2.0 * n
    yf1 = (1.0 - math.asinh(math.tan(math.radians(south))) / math.pi) / 2.0 * n

    tx0, tx1 = int(math.floor(xf0)), int(math.floor(xf1))
    ty0, ty1 = int(math.floor(yf0)), int(math.floor(yf1))

    stitched = Image.new("RGB", ((tx1 - tx0 + 1) * 256, (ty1 - ty0 + 1) * 256))
    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            url = url_tpl.format(z=z, x=tx, y=ty)
            raw = fetch_cached(url, f"{cache_prefix}_{z}_{tx}_{ty}.png")
            tile = Image.open(io.BytesIO(raw)).convert("RGB")
            stitched.paste(tile, ((tx - tx0) * 256, (ty - ty0) * 256))

    px0 = (xf0 - tx0) * 256.0
    px1 = (xf1 - tx0) * 256.0
    py0 = (yf0 - ty0) * 256.0
    py1 = (yf1 - ty0) * 256.0
    return stitched.transform((out_w, out_h), Image.Transform.EXTENT, (px0, py0, px1, py1), resample=resample)


def fetch_osm_vectors():
    osm_url = "https://api.openstreetmap.org/api/0.6/map?bbox=114.248,22.364,114.266,22.382"
    raw = fetch_cached(osm_url, "osm_tai_chung_hau.xml")
    root = ET.fromstring(raw)
    nodes = {n.attrib["id"]: (float(n.attrib["lat"]), float(n.attrib["lon"])) for n in root.findall("node")}

    western_ids = {"302529335", "428472922", "1191257140"}
    northern_ids = {"313398273", "313398264", "301874802", "1202589734", "1202589735", "1202589737"}
    culvert_lower_ids = {"998046601", "998046602"}

    stream_features = []
    road_features = []
    ways_by_id = {}

    for w in root.findall("way"):
        wid = w.attrib["id"]
        tags = {t.attrib["k"]: t.attrib["v"] for t in w.findall("tag")}
        coords_latlon = [nodes[nd.attrib["ref"]] for nd in w.findall("nd") if nd.attrib["ref"] in nodes]
        if len(coords_latlon) < 2:
            continue
        ways_by_id[wid] = (tags, coords_latlon)

        if "waterway" in tags:
            if wid == "313398274":
                # Split exactly at confluence node
                split_idx = min(
                    range(len(coords_latlon)),
                    key=lambda i: haversine_m(coords_latlon[i][0], coords_latlon[i][1], CONFLUENCE_NODE[0], CONFLUENCE_NODE[1]),
                )
                up_coords = coords_latlon[: split_idx + 1]
                dn_coords = coords_latlon[split_idx:]
                stream_features.append({
                    "type": "Feature",
                    "properties": {"id": f"{wid}_upper", "role": "western_tributary", "name": "Tai Chung Hau Stream (Western Tributary)", "tunnel": ""},
                    "geometry": {"type": "LineString", "coordinates": [[lon, lat] for lat, lon in up_coords]},
                })
                stream_features.append({
                    "type": "Feature",
                    "properties": {"id": f"{wid}_lower", "role": "lower_main_stem", "name": "Tai Chung Hau Main Stem (Post-Confluence)", "tunnel": ""},
                    "geometry": {"type": "LineString", "coordinates": [[lon, lat] for lat, lon in dn_coords]},
                })
            else:
                if wid in western_ids:
                    role = "western_tributary"
                    default_name = "Pik Shan Stream (企壁石澗 / 壁山溪)"
                elif wid in northern_ids:
                    role = "northern_tributary"
                    default_name = tags.get("name", "Pak Kong Tributary (北港 / 狐狸頭坑)")
                elif wid in culvert_lower_ids:
                    role = "lower_main_stem"
                    default_name = "Tai Chung Hau Outlet Culvert"
                else:
                    role = "other_stream"
                    default_name = tags.get("name", "Tributary")
                stream_features.append({
                    "type": "Feature",
                    "properties": {
                        "id": wid,
                        "role": role,
                        "name": tags.get("name") or default_name,
                        "tunnel": tags.get("tunnel", ""),
                    },
                    "geometry": {"type": "LineString", "coordinates": [[lon, lat] for lat, lon in coords_latlon]},
                })

        elif tags.get("highway") in {"primary", "secondary", "tertiary", "unclassified", "residential"}:
            road_name = tags.get("name:en") or tags.get("name") or ""
            hw_type = tags.get("highway")
            if hw_type in {"primary", "secondary"} or any(
                k in (tags.get("name", "") + " " + tags.get("name:en", ""))
                for k in ["Sai Kung", "Hiram", "西貢", "大涌口", "Tai Chung Hau", "北港", "Pak Kong"]
            ):
                road_features.append({
                    "type": "Feature",
                    "properties": {"id": wid, "highway": hw_type, "name": road_name or hw_type.title()},
                    "geometry": {"type": "LineString", "coordinates": [[lon, lat] for lat, lon in coords_latlon]},
                })

    # Continuous main flow path: Way 302529335 -> Way 313398274 -> Way 998046602 -> Way 998046601
    path_coords = (
        ways_by_id["302529335"][1][:-1]
        + ways_by_id["313398274"][1]
        + ways_by_id["998046602"][1][1:]
        + ways_by_id["998046601"][1][1:]
    )
    # Build cumulative chainage along path_coords
    chainage = [0.0]
    for i in range(1, len(path_coords)):
        chainage.append(chainage[-1] + haversine_m(path_coords[i - 1][0], path_coords[i - 1][1], path_coords[i][0], path_coords[i][1]))

    def project_point_to_path(lat: float, lon: float):
        best_dist = 1e18
        best_chain = 0.0
        cos_lat = math.cos(math.radians(lat))
        for i in range(len(path_coords) - 1):
            la1, lo1 = path_coords[i]
            la2, lo2 = path_coords[i + 1]
            # Local planar meters relative to (lat, lon)
            x1, y1 = (lo1 - lon) * 111320.0 * cos_lat, (la1 - lat) * 110574.0
            x2, y2 = (lo2 - lon) * 111320.0 * cos_lat, (la2 - lat) * 110574.0
            dx, dy = x2 - x1, y2 - y1
            seg2 = dx * dx + dy * dy
            t = 0.0 if seg2 == 0 else max(0.0, min(1.0, -(x1 * dx + y1 * dy) / seg2))
            px, py = x1 + t * dx, y1 + t * dy
            d = math.hypot(px, py)
            if d < best_dist:
                best_dist = d
                seg_len = chainage[i + 1] - chainage[i]
                best_chain = chainage[i] + t * seg_len
        return best_chain, best_dist

    return (
        {"type": "FeatureCollection", "features": stream_features},
        {"type": "FeatureCollection", "features": road_features},
        path_coords,
        chainage,
        project_point_to_path,
    )


def decode_terrarium_grid(w: int, h: int):
    # Fetch z15 Terrarium tiles across WEST..EAST, SOUTH..NORTH
    n = 2 ** 15
    xf0 = (WEST + 180.0) / 360.0 * n
    xf1 = (EAST + 180.0) / 360.0 * n
    yf0 = (1.0 - math.asinh(math.tan(math.radians(NORTH))) / math.pi) / 2.0 * n
    yf1 = (1.0 - math.asinh(math.tan(math.radians(SOUTH))) / math.pi) / 2.0 * n
    tx0, tx1 = int(math.floor(xf0)), int(math.floor(xf1))
    ty0, ty1 = int(math.floor(yf0)), int(math.floor(yf1))

    raw_w = (tx1 - tx0 + 1) * 256
    raw_h = (ty1 - ty0 + 1) * 256
    raw_grid = [[0.0] * raw_w for _ in range(raw_h)]

    for tx in range(tx0, tx1 + 1):
        for ty in range(ty0, ty1 + 1):
            url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/15/{tx}/{ty}.png"
            data = fetch_cached(url, f"terrarium_15_{tx}_{ty}.png")
            im = Image.open(io.BytesIO(data)).convert("RGB")
            px = im.load()
            ox, oy = (tx - tx0) * 256, (ty - ty0) * 256
            for j in range(256):
                row = raw_grid[oy + j]
                for i in range(256):
                    r, g, b = px[i, j]
                    row[ox + i] = (r * 256.0 + g + b / 256.0) - 32768.0

    # Bilinearly resample onto (w, h) in exact Web Mercator crop [xf0..xf1] x [yf0..yf1]
    grid = [[0.0] * w for _ in range(h)]
    for y in range(h):
        fy = (yf0 + (y + 0.5) / h * (yf1 - yf0) - ty0) * 256.0 - 0.5
        y0 = max(0, min(raw_h - 2, int(math.floor(fy))))
        wy = max(0.0, min(1.0, fy - y0))
        r0, r1 = raw_grid[y0], raw_grid[y0 + 1]
        out_row = grid[y]
        for x in range(w):
            fx = (xf0 + (x + 0.5) / w * (xf1 - xf0) - tx0) * 256.0 - 0.5
            x0 = max(0, min(raw_w - 2, int(math.floor(fx))))
            wx = max(0.0, min(1.0, fx - x0))
            v = (
                r0[x0] * (1 - wx) * (1 - wy)
                + r0[x0 + 1] * wx * (1 - wy)
                + r1[x0] * (1 - wx) * wy
                + r1[x0 + 1] * wx * wy
            )
            out_row[x] = v
    return grid


def hypsometric_color(elev: float):
    stops = [
        (0.0, (186, 230, 253)),   # coastal <1m pale cyan
        (10.0, (167, 243, 208)),  # valley floor mint
        (35.0, (217, 249, 157)),  # gentle footslope sage-lime
        (75.0, (253, 230, 138)),  # mid-slope warm buff
        (125.0, (253, 186, 116)), # ridge amber-ochre
        (190.0, (214, 158, 126)), # summit brown
    ]
    if elev <= stops[0][0]:
        return stops[0][1]
    if elev >= stops[-1][0]:
        return stops[-1][1]
    for i in range(len(stops) - 1):
        e0, c0 = stops[i]
        e1, c1 = stops[i + 1]
        if e0 <= elev <= e1:
            t = (elev - e0) / (e1 - e0)
            return tuple(int(round(c0[k] + t * (c1[k] - c0[k]))) for k in range(3))
    return stops[-1][1]


def clip_segment(p0, p1, xmin, ymin, xmax, ymax):
    x0, y0 = p0
    x1, y1 = p1
    dx, dy = x1 - x0, y1 - y0
    t0, t1 = 0.0, 1.0
    for p, q in [(-dx, x0 - xmin), (dx, xmax - x0), (-dy, y0 - ymin), (dy, ymax - y0)]:
        if p == 0:
            if q < 0:
                return None
        else:
            r = q / p
            if p < 0:
                if r > t1:
                    return None
                if r > t0:
                    t0 = r
            else:
                if r < t0:
                    return None
                if r < t1:
                    t1 = r
    return ((x0 + t0 * dx, y0 + t0 * dy), (x0 + t1 * dx, y0 + t1 * dy))


def draw_clipped_polyline(draw_obj, pts, rect, fill, width):
    xmin, ymin, xmax, ymax = rect
    run = []
    for i in range(len(pts) - 1):
        seg = clip_segment(pts[i], pts[i + 1], xmin, ymin, xmax, ymax)
        if seg is None:
            if len(run) >= 2:
                draw_obj.line(run, fill=fill, width=width)
            run = []
        else:
            a, b = seg
            if not run:
                run = [a, b]
            elif abs(run[-1][0] - a[0]) < 0.5 and abs(run[-1][1] - a[1]) < 0.5:
                run.append(b)
            else:
                if len(run) >= 2:
                    draw_obj.line(run, fill=fill, width=width)
                run = [a, b]
    if len(run) >= 2:
        draw_obj.line(run, fill=fill, width=width)


def build_relief_and_slope(elev_grid):
    elev_s = smooth_grid(elev_grid, passes=1)
    h = len(elev_s)
    w = len(elev_s[0])
    mx0, mx1 = merc_x(WEST), merc_x(EAST)
    my0, my1 = merc_y(SOUTH), merc_y(NORTH)
    # Approximate true ground cell spacing in meters
    mid_lat = 0.5 * (SOUTH + NORTH)
    scale_cos = math.cos(math.radians(mid_lat))
    dx_m = (mx1 - mx0) / w * scale_cos
    dy_m = (my1 - my0) / h * scale_cos

    az = math.radians(315.0)
    alt = math.radians(45.0)
    zenith = math.pi / 2.0 - alt

    img = Image.new("RGBA", (w, h))
    px = img.load()
    slope_grid = [[0.0] * w for _ in range(h)]

    for y in range(h):
        ym = max(0, y - 1)
        yp = min(h - 1, y + 1)
        for x in range(w):
            xm = max(0, x - 1)
            xp = min(w - 1, x + 1)
            e = elev_s[y][x]
            dzdx = (elev_s[y][xp] - elev_s[y][xm]) / (2.0 * dx_m)
            dzdy = (elev_s[ym][x] - elev_s[yp][x]) / (2.0 * dy_m)
            slope_rad = math.atan(math.hypot(dzdx, dzdy))
            slope_grid[y][x] = math.degrees(slope_rad)

            if elev_grid[y][x] <= 0.45:
                px[x, y] = (0, 0, 0, 0)
                continue

            aspect = math.atan2(dzdy, -dzdx) if (dzdx != 0 or dzdy != 0) else 0.0
            hs = math.cos(zenith) * math.cos(slope_rad) + math.sin(zenith) * math.sin(slope_rad) * math.cos(az - aspect)
            hs = max(0.0, min(1.0, hs))
            shade = 0.58 + 0.55 * hs  # crisp terrain modulation
            r, g, b = hypsometric_color(e)
            px[x, y] = (
                max(0, min(255, int(r * shade))),
                max(0, min(255, int(g * shade))),
                max(0, min(255, int(b * shade))),
                205,
            )
    return img, slope_grid


def smooth_grid(grid, passes=1):
    h, w = len(grid), len(grid[0])
    cur = [row[:] for row in grid]
    for _ in range(passes):
        nxt = [row[:] for row in cur]
        for y in range(1, h - 1):
            for x in range(1, w - 1):
                nxt[y][x] = (
                    cur[y - 1][x - 1] + 2 * cur[y - 1][x] + cur[y - 1][x + 1]
                    + 2 * cur[y][x - 1] + 4 * cur[y][x] + 2 * cur[y][x + 1]
                    + cur[y + 1][x - 1] + 2 * cur[y + 1][x] + cur[y + 1][x + 1]
                ) / 16.0
        cur = nxt
    return cur


def marching_squares_contours(elev_grid, levels):
    # Downsample to ~128x134 & smooth gently for clean continuous contours
    sh, sw = 134, 128
    h, w = len(elev_grid), len(elev_grid[0])
    small = [[0.0] * sw for _ in range(sh)]
    for y in range(sh):
        sy = int(round(y / (sh - 1) * (h - 1)))
        for x in range(sw):
            sx = int(round(x / (sw - 1) * (w - 1)))
            small[y][x] = elev_grid[sy][sx]
    small = smooth_grid(small, passes=2)

    mx0, mx1 = merc_x(WEST), merc_x(EAST)
    my0, my1 = merc_y(SOUTH), merc_y(NORTH)

    def grid_to_lonlat(gx: float, gy: float):
        mx = mx0 + (gx + 0.5) / sw * (mx1 - mx0)
        my = my1 - (gy + 0.5) / sh * (my1 - my0)
        return (round(inv_lon(mx), 6), round(inv_lat(my), 6))

    # Edge table: 0=top(tl-tr), 1=right(tr-br), 2=bottom(br-bl), 3=left(bl-tl)
    CASE_EDGES = {
        1: [(3, 2)],
        2: [(2, 1)],
        3: [(3, 1)],
        4: [(0, 1)],
        5: [(3, 0), (2, 1)],
        6: [(0, 2)],
        7: [(3, 0)],
        8: [(3, 0)],
        9: [(0, 2)],
        10: [(0, 1), (3, 2)],
        11: [(0, 1)],
        12: [(3, 1)],
        13: [(2, 1)],
        14: [(3, 2)],
    }

    features = []
    for lvl in levels:
        raw_segs = []
        for y in range(sh - 1):
            for x in range(sw - 1):
                tl = small[y][x]
                tr = small[y][x + 1]
                br = small[y + 1][x + 1]
                bl = small[y + 1][x]
                mask = ((1 if tl >= lvl else 0) << 3) | ((1 if tr >= lvl else 0) << 2) | ((1 if br >= lvl else 0) << 1) | (1 if bl >= lvl else 0)
                if mask == 0 or mask == 15:
                    continue

                def interp(edge_id: int):
                    if edge_id == 0:
                        t = 0.5 if tr == tl else (lvl - tl) / (tr - tl)
                        return grid_to_lonlat(x + t, y)
                    if edge_id == 1:
                        t = 0.5 if br == tr else (lvl - tr) / (br - tr)
                        return grid_to_lonlat(x + 1, y + t)
                    if edge_id == 2:
                        t = 0.5 if br == bl else (lvl - bl) / (br - bl)
                        return grid_to_lonlat(x + t, y + 1)
                    t = 0.5 if bl == tl else (lvl - tl) / (bl - tl)
                    return grid_to_lonlat(x, y + t)

                for ea, eb in CASE_EDGES[mask]:
                    pa, pb = interp(ea), interp(eb)
                    if pa != pb:
                        raw_segs.append((pa, pb))

        # Chain adjacent segments into clean LineStrings
        adj = defaultdict(list)
        for idx, (pa, pb) in enumerate(raw_segs):
            adj[pa].append((idx, pb))
            adj[pb].append((idx, pa))
        used = [False] * len(raw_segs)
        for idx, (pa, pb) in enumerate(raw_segs):
            if used[idx]:
                continue
            used[idx] = True
            line = [pa, pb]
            # Extend forward
            while True:
                cur = line[-1]
                nxt = None
                for s_idx, other in adj[cur]:
                    if not used[s_idx]:
                        used[s_idx] = True
                        nxt = other
                        break
                if nxt is None:
                    break
                line.append(nxt)
            # Extend backward
            while True:
                cur = line[0]
                prv = None
                for s_idx, other in adj[cur]:
                    if not used[s_idx]:
                        used[s_idx] = True
                        prv = other
                        break
                if prv is None:
                    break
                line.insert(0, prv)
            if len(line) >= 3:
                features.append({
                    "type": "Feature",
                    "properties": {"elevation_m": lvl, "is_index": lvl in (40, 80, 100, 120, 160) or (lvl % 40 == 0)},
                    "geometry": {"type": "LineString", "coordinates": [[p[0], p[1]] for p in line]},
                })
    return {"type": "FeatureCollection", "features": features}


def sample_elev_at(elev_grid, lat: float, lon: float) -> float:
    h, w = len(elev_grid), len(elev_grid[0])
    mx0, mx1 = merc_x(WEST), merc_x(EAST)
    my0, my1 = merc_y(SOUTH), merc_y(NORTH)
    fx = (merc_x(lon) - mx0) / (mx1 - mx0) * w - 0.5
    fy = (my1 - merc_y(lat)) / (my1 - my0) * h - 0.5
    x0 = max(0, min(w - 2, int(math.floor(fx))))
    y0 = max(0, min(h - 2, int(math.floor(fy))))
    wx = max(0.0, min(1.0, fx - x0))
    wy = max(0.0, min(1.0, fy - y0))
    return (
        elev_grid[y0][x0] * (1 - wx) * (1 - wy)
        + elev_grid[y0][x0 + 1] * wx * (1 - wy)
        + elev_grid[y0 + 1][x0] * (1 - wx) * wy
        + elev_grid[y0 + 1][x0 + 1] * wx * wy
    )


def render_static_gis_map(streams_gj, contours_gj, path_distances):
    W, H = 1440, 980
    card = Image.new("RGB", (W, H), (255, 255, 255))
    draw = ImageDraw.Draw(card)

    f_title = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    f_sub = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)
    f_h2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 14)
    f_b = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 12)
    f_r = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 11)
    f_sm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 10)
    f_mono = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf", 10)

    # Top bar
    draw.rectangle([0, 0, W, 7], fill=(29, 78, 216))
    draw.text((28, 18), "Tai Chung Hau River Fieldwork — GIS Site Map (WGS84)", font=f_title, fill=(27, 54, 93))
    draw.text(
        (28, 47),
        "Sai Kung, Hong Kong (12 Dec 2026) · CRS: WGS84 (EPSG:4326) · Basemap: Esri World Imagery · Vectors: OpenStreetMap · Relief: AWS Terrarium z15 DEM",
        font=f_sub,
        fill=(71, 85, 105),
    )
    draw.line([28, 72, W - 28, 72], fill=(203, 213, 225), width=2)

    # Main Map Panel (left): slightly tighter bounds focused around the fieldwork catchment
    MW, MH = 910, 845
    MX, MY = 28, 88
    M_WEST, M_SOUTH, M_EAST, M_NORTH = 114.2508, 22.3668, 114.2638, 22.3792
    # Keep Web Mercator aspect exact by adjusting M_NORTH slightly
    mx0, mx1 = merc_x(M_WEST), merc_x(M_EAST)
    my0 = merc_y(M_SOUTH)
    my1 = my0 + (mx1 - mx0) * (MH / MW)
    M_NORTH = inv_lat(my1)

    sat_main = stitch_xyz_mercator(
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        "esri_sat",
        16,
        M_WEST,
        M_SOUTH,
        M_EAST,
        M_NORTH,
        MW,
        MH,
    )
    # Subtle contrast darken so cyan/blue streams & white labels pop crisply
    sat_main = Image.blend(sat_main, Image.new("RGB", (MW, MH), (10, 18, 30)), 0.14)
    card.paste(sat_main, (MX, MY))

    def to_main_px(lat: float, lon: float):
        x = MX + (merc_x(lon) - mx0) / (mx1 - mx0) * MW
        y = MY + (my1 - merc_y(lat)) / (my1 - my0) * MH
        return (x, y)

    # Clip helper for vector drawing inside main panel
    overlay = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    od = ImageDraw.Draw(overlay)
    main_rect = (MX, MY, MX + MW, MY + MH)

    # 20 m DEM contours
    for ft in contours_gj["features"]:
        is_idx = ft["properties"]["is_index"]
        pts = [to_main_px(c[1], c[0]) for c in ft["geometry"]["coordinates"]]
        col = (254, 240, 138, 135) if is_idx else (255, 255, 255, 70)
        draw_clipped_polyline(od, pts, main_rect, fill=col, width=2 if is_idx else 1)

    # OSM Stream Polylines (casing + inner fill)
    role_colors = {
        "western_tributary": (56, 189, 248, 245),
        "northern_tributary": (45, 212, 191, 240),
        "lower_main_stem": (37, 99, 235, 250),
        "other_stream": (147, 197, 253, 180),
    }
    for ft in streams_gj["features"]:
        role = ft["properties"]["role"]
        col = role_colors.get(role, (147, 197, 253, 180))
        pts = [to_main_px(c[1], c[0]) for c in ft["geometry"]["coordinates"]]
        w_line = 6 if role == "lower_main_stem" else 4
        draw_clipped_polyline(od, pts, main_rect, fill=(15, 23, 42, 210), width=w_line + 3)
        draw_clipped_polyline(od, pts, main_rect, fill=col, width=w_line)

    card_rgba = Image.alpha_composite(card.convert("RGBA"), overlay).convert("RGB")
    draw = ImageDraw.Draw(card_rgba)

    # Tributary flow annotations on main map
    p_west_lbl = to_main_px(22.3724, 114.2535)
    p_north_lbl = to_main_px(22.3766, 114.2584)
    p_south_lbl = to_main_px(22.3702, 114.2602)

    def draw_pill(x, y, txt, bg=(15, 23, 42), fg=(255, 255, 255), border=(148, 163, 184)):
        tw = draw.textlength(txt, font=f_sm)
        pad_x, pad_y = 6, 4
        box = [x - tw / 2 - pad_x, y - 6 - pad_y, x + tw / 2 + pad_x, y + 6 + pad_y]
        draw.rounded_rectangle(box, radius=4, fill=bg, outline=border, width=1)
        draw.text((x - tw / 2, y - 6), txt, font=f_sm, fill=fg)

    draw_pill(p_west_lbl[0], p_west_lbl[1] - 18, "Western Tributary (I Pik Shan)", bg=(12, 74, 110), border=(56, 189, 248))
    draw_pill(p_north_lbl[0] + 45, p_north_lbl[1], "Pak Kong Tributary", bg=(17, 94, 89), border=(45, 212, 191))
    draw_pill(p_south_lbl[0] + 68, p_south_lbl[1], "Lower Main Stem", bg=(30, 58, 138), border=(96, 165, 250))

    # Plot Site D (Outlet / Not Sampled)
    sd_x, sd_y = to_main_px(22.36808, 114.25994)
    draw.ellipse([sd_x - 7, sd_y - 7, sd_x + 7, sd_y + 7], fill=(100, 116, 139), outline=(255, 255, 255), width=2)
    draw.text((sd_x + 11, sd_y - 7), "D (Estuary / not sampled)", font=f_b, fill=(241, 245, 249))

    # Plot Sites A, B, C on main map with non-overlapping callout cards
    site_styles = {
        "A": ((220, 38, 38), (MX + 160, MY + 175)),     # Red pin, card upper-left
        "B": ((2, 132, 199), (MX + 530, MY + 225)),     # Sky-blue pin, card upper-center-right
        "C": ((29, 78, 216), (MX + 715, MY + 515)),     # Royal-blue pin, card right-below
    }
    for s in SITES:
        sx, sy = to_main_px(s["lat"], s["lon"])
        col, (cx, cy) = site_styles[s["id"]]
        # Leader line
        draw.line([sx, sy, cx, cy], fill=(255, 255, 255), width=3)
        draw.line([sx, sy, cx, cy], fill=col, width=2)
        # Pin marker
        draw.ellipse([sx - 9, sy - 9, sx + 9, sy + 9], fill=col, outline=(255, 255, 255), width=3)
        draw.text((sx - 4, sy - 7), s["id"], font=f_sm, fill=(255, 255, 255))

        # Callout card
        title = f"Site {s['id']} · {s['lat']:.5f}°N, {s['lon']:.5f}°E"
        sub = f"Q = {s['discharge_m3s']:.3f} m³/s · v = {s['velocity_ms']:.3f} m/s · DO {s['do_pct']}%"
        cw = max(draw.textlength(title, font=f_b), draw.textlength(sub, font=f_sm)) + 16
        ch = 38
        bx0, by0 = cx - cw / 2, cy - ch / 2
        draw.rounded_rectangle([bx0, by0, bx0 + cw, by0 + ch], radius=6, fill=(255, 255, 255), outline=col, width=2)
        draw.text((bx0 + 8, by0 + 6), title, font=f_b, fill=(15, 23, 42))
        draw.text((bx0 + 8, by0 + 21), sub, font=f_sm, fill=(51, 65, 85))

    # Neatline border + Graticule ticks + Scale bar + North Arrow
    draw.rectangle([MX, MY, MX + MW, MY + MH], outline=(30, 41, 59), width=2)
    for lon_tick in [114.252, 114.256, 114.260]:
        tx, _ = to_main_px(M_SOUTH, lon_tick)
        if MX + 30 <= tx <= MX + MW - 30:
            draw.line([tx, MY + MH, tx, MY + MH + 6], fill=(30, 41, 59), width=2)
            lbl = f"{lon_tick:.3f}°E"
            tw = draw.textlength(lbl, font=f_mono)
            draw.text((tx - tw / 2, MY + MH + 8), lbl, font=f_mono, fill=(71, 85, 105))
    for lat_tick in [22.368, 22.372, 22.376]:
        _, ty = to_main_px(lat_tick, M_WEST)
        if MY + 20 <= ty <= MY + MH - 20:
            draw.line([MX - 5, ty, MX, ty], fill=(30, 41, 59), width=2)
            draw.text((MX + 4, ty - 13), f"{lat_tick:.3f}°N", font=f_mono, fill=(241, 245, 249))

    # Metric scale bar (bottom-left of main map)
    m_per_px = haversine_m(M_SOUTH, M_WEST, M_SOUTH, M_EAST) / MW
    bar_500_px = 500.0 / m_per_px
    sbx, sby = MX + 20, MY + MH - 38
    draw.rounded_rectangle([sbx - 10, sby - 18, sbx + bar_500_px + 34, sby + 20], radius=6, fill=(255, 255, 255), outline=(148, 163, 184))
    draw.rectangle([sbx, sby, sbx + bar_500_px / 2, sby + 7], fill=(15, 23, 42))
    draw.rectangle([sbx + bar_500_px / 2, sby, sbx + bar_500_px, sby + 7], fill=(255, 255, 255), outline=(15, 23, 42))
    draw.text((sbx - 2, sby - 14), "0", font=f_sm, fill=(15, 23, 42))
    draw.text((sbx + bar_500_px / 2 - 10, sby - 14), "250", font=f_sm, fill=(15, 23, 42))
    draw.text((sbx + bar_500_px - 12, sby - 14), "500 m", font=f_sm, fill=(15, 23, 42))

    # North Arrow (top-right of main map)
    nax, nay = MX + MW - 34, MY + 40
    draw.ellipse([nax - 22, nay - 22, nax + 22, nay + 22], fill=(255, 255, 255), outline=(30, 41, 59), width=2)
    draw.polygon([(nax, nay - 15), (nax - 7, nay + 6), (nax, nay + 1), (nax + 7, nay + 6)], fill=(220, 38, 38))
    draw.text((nax - 4, nay + 6), "N", font=f_b, fill=(15, 23, 42))

    # ================= RIGHT SIDEBAR =================
    SX, SW = 960, 452
    # 1. Zoomed Confluence Inset (Sites B & C, z18)
    IY, IW, IH = 88, SW, 370
    draw.rounded_rectangle([SX, IY, SX + SW, IY + IH + 38], radius=8, fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    draw.text((SX + 12, IY + 10), "Zoomed Inset: Sites B & C Confluence (22.8 m apart)", font=f_h2, fill=(27, 54, 93))

    I_WEST, I_SOUTH, I_EAST, I_NORTH = 114.25875, 22.37215, 114.26045, 22.37360
    imx0, imx1 = merc_x(I_WEST), merc_x(I_EAST)
    imy0 = merc_y(I_SOUTH)
    imy1 = imy0 + (imx1 - imx0) * ((IH - 14) / (IW - 20))
    I_NORTH = inv_lat(imy1)

    sat_inset = stitch_xyz_mercator(
        "https://server.arcgisonline.com/ArcGIS/rest/services/World_Imagery/MapServer/tile/{z}/{y}/{x}",
        "esri_sat",
        18,
        I_WEST,
        I_SOUTH,
        I_EAST,
        I_NORTH,
        IW - 20,
        IH - 14,
    )
    sat_inset = Image.blend(sat_inset, Image.new("RGB", sat_inset.size, (10, 18, 30)), 0.12)
    IX, IY_IMG = SX + 10, IY + 34
    card_rgba.paste(sat_inset, (IX, IY_IMG))
    draw = ImageDraw.Draw(card_rgba)

    def to_ins_px(lat: float, lon: float):
        return (
            IX + (merc_x(lon) - imx0) / (imx1 - imx0) * (IW - 20),
            IY_IMG + (imy1 - merc_y(lat)) / (imy1 - imy0) * (IH - 14),
        )

    # Draw clipped streams in inset
    ins_ov = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    idraw = ImageDraw.Draw(ins_ov)
    ins_rect = (IX, IY_IMG, IX + IW - 20, IY_IMG + IH - 14)
    for ft in streams_gj["features"]:
        role = ft["properties"]["role"]
        col = role_colors.get(role, (147, 197, 253, 180))
        pts = [to_ins_px(c[1], c[0]) for c in ft["geometry"]["coordinates"]]
        draw_clipped_polyline(idraw, pts, ins_rect, fill=(15, 23, 42, 210), width=7)
        draw_clipped_polyline(idraw, pts, ins_rect, fill=col, width=4)
    card_rgba = Image.alpha_composite(card_rgba.convert("RGBA"), ins_ov).convert("RGB")
    draw = ImageDraw.Draw(card_rgba)

    # Confluence star + B & C markers in inset
    cfx, cfy = to_ins_px(CONFLUENCE_NODE[0], CONFLUENCE_NODE[1])
    draw.ellipse([cfx - 5, cfy - 5, cfx + 5, cfy + 5], fill=(250, 204, 21), outline=(15, 23, 42), width=2)
    bx, by = to_ins_px(22.37298, 114.25952)
    cx_p, cy_p = to_ins_px(22.37286, 114.25970)
    draw.line([bx, by, cx_p, cy_p], fill=(250, 204, 21), width=2)
    draw.ellipse([bx - 10, by - 10, bx + 10, by + 10], fill=(2, 132, 199), outline=(255, 255, 255), width=2)
    draw.text((bx - 4, by - 7), "B", font=f_sm, fill=(255, 255, 255))
    draw.ellipse([cx_p - 10, cy_p - 10, cx_p + 10, cy_p + 10], fill=(29, 78, 216), outline=(255, 255, 255), width=2)
    draw.text((cx_p - 4, cy_p - 7), "C", font=f_sm, fill=(255, 255, 255))

    draw_pill(bx - 64, by - 36, "Site B (pre-conf., Q=0.080)", bg=(255, 255, 255), fg=(15, 23, 42), border=(2, 132, 199))
    draw.line([bx, by - 10, bx - 40, by - 26], fill=(2, 132, 199), width=2)
    draw_pill(cx_p + 48, cy_p + 36, "Site C (post-conf., Q=0.659)", bg=(255, 255, 255), fg=(15, 23, 42), border=(29, 78, 216))
    draw.line([cx_p, cy_p + 10, cx_p + 34, cy_p + 26], fill=(29, 78, 216), width=2)
    draw_pill(cfx + 56, cfy - 52, "Pak Kong Confluence", bg=(254, 249, 195), fg=(113, 63, 18), border=(202, 138, 4))
    draw.line([cfx, cfy - 5, cfx + 35, cfy - 42], fill=(202, 138, 4), width=2)
    draw_pill(IX + 74, IY_IMG + IH - 34, "Sai Kung Hwy Viaduct", bg=(15, 23, 42), fg=(241, 245, 249), border=(148, 163, 184))
    draw.rectangle([IX, IY_IMG, IX + IW - 20, IY_IMG + IH - 14], outline=(100, 116, 139), width=2)

    # 2. Coordinate & Spatial Distance Summary Card (bottom right)
    CY = IY + IH + 50
    CH = (MY + MH) - CY
    draw.rounded_rectangle([SX, CY, SX + SW, CY + CH], radius=8, fill=(248, 250, 252), outline=(203, 213, 225), width=2)
    draw.text((SX + 14, CY + 12), "WGS84 Site Coordinates & Spatial Summary", font=f_h2, fill=(27, 54, 93))
    draw.line([SX + 14, CY + 34, SX + SW - 14, CY + 34], fill=(203, 213, 225), width=1)

    rows = [
        ("Site A", "22.37363°N, 114.25660°E", "25.1 m", "Q = 0.239 m³/s", (220, 38, 38)),
        ("Site B", "22.37298°N, 114.25952°E", "6.4 m", "Q = 0.080 m³/s", (2, 132, 199)),
        ("Site C", "22.37286°N, 114.25970°E", "~5.0 m", "Q = 0.659 m³/s", (29, 78, 216)),
        ("Site D*", "22.36808°N, 114.25994°E", "0 m", "Estuary (map only)", (100, 116, 139)),
    ]
    ry = CY + 44
    for label, coords, elev, q_txt, col in rows:
        draw.ellipse([SX + 16, ry + 2, SX + 28, ry + 14], fill=col, outline=(255, 255, 255), width=1)
        draw.text((SX + 35, ry + 1), label, font=f_b, fill=(15, 23, 42))
        draw.text((SX + 96, ry + 2), coords, font=f_mono, fill=(30, 41, 59))
        draw.text((SX + 278, ry + 1), elev, font=f_r, fill=(71, 85, 105))
        draw.text((SX + 332, ry + 1), q_txt, font=f_r, fill=(15, 23, 42))
        ry += 28

    draw.line([SX + 14, ry + 4, SX + SW - 14, ry + 4], fill=(226, 232, 240), width=1)
    ry += 14
    draw.text((SX + 14, ry), "Inter-Site Distances (Straight-Line vs. Stream Channel)", font=f_b, fill=(27, 54, 93))
    ry += 20
    dist_lines = [
        f"• Site A → Site B:  {path_distances['ab_straight']:.1f} m straight  |  {path_distances['ab_stream']:.1f} m along stream",
        f"• Site B → Site C:  {path_distances['bc_straight']:.1f} m straight  |  {path_distances['bc_stream']:.1f} m past confluence",
        f"• Site A → Site C:  {path_distances['ac_straight']:.1f} m straight  |  {path_distances['ac_stream']:.1f} m along stream",
        f"• Site C → Site D:  {path_distances['cd_straight']:.1f} m straight  |  {path_distances['cd_stream']:.1f} m to estuary",
    ]
    for dl in dist_lines:
        draw.text((SX + 16, ry), dl, font=f_r, fill=(51, 65, 85))
        ry += 19

    ry += 6
    draw.line([SX + 14, ry, SX + SW - 14, ry], fill=(226, 232, 240), width=1)
    ry += 10
    # Mini legend
    draw.line([SX + 16, ry + 6, SX + 44, ry + 6], fill=(56, 189, 248), width=4)
    draw.text((SX + 50, ry), "Western Trib.", font=f_sm, fill=(51, 65, 85))
    draw.line([SX + 145, ry + 6, SX + 173, ry + 6], fill=(45, 212, 191), width=4)
    draw.text((SX + 179, ry), "Pak Kong Trib.", font=f_sm, fill=(51, 65, 85))
    draw.line([SX + 280, ry + 6, SX + 308, ry + 6], fill=(37, 99, 235), width=4)
    draw.text((SX + 314, ry), "Main Stem", font=f_sm, fill=(51, 65, 85))

    ry += 20
    draw.line([SX + 16, ry + 6, SX + 44, ry + 6], fill=(202, 138, 4), width=2)
    draw.text((SX + 50, ry), "20 m DEM Contours (Terrarium z15)", font=f_sm, fill=(51, 65, 85))
    draw.ellipse([SX + 286, ry + 1, SX + 296, ry + 11], fill=(250, 204, 21), outline=(15, 23, 42), width=1)
    draw.text((SX + 302, ry), "OSM Confluence", font=f_sm, fill=(51, 65, 85))

    # Footer
    draw.text(
        (28, H - 28),
        "HKDSE Geography CP2 Fieldwork · Tai Chung Hau, Sai Kung · Interactive GIS map available at davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/maps/cp2-tai-chung-hau/",
        font=f_sm,
        fill=(100, 116, 139),
    )

    card_rgba.save(OUT_STATIC_REPO, "PNG", optimize=True)
    card_rgba.save(OUT_STATIC_DRIVE, "PNG", optimize=True)
    print(f"Saved static GIS map: {OUT_STATIC_REPO} ({OUT_STATIC_REPO.stat().st_size} bytes)")


def main():
    print("1. Fetching OpenStreetMap streams & roads...")
    streams_gj, roads_gj, path_coords, chainage, project_pt = fetch_osm_vectors()
    (OUT_DATA / "streams.geojson").write_text(json.dumps(streams_gj, ensure_ascii=False), encoding="utf-8")
    (OUT_DATA / "roads.geojson").write_text(json.dumps(roads_gj, ensure_ascii=False), encoding="utf-8")
    print(f"   streams: {len(streams_gj['features'])}, roads: {len(roads_gj['features'])}")

    print("2. Decoding AWS Terrarium z15 DEM tiles...")
    mx0, mx1 = merc_x(WEST), merc_x(EAST)
    my0, my1 = merc_y(SOUTH), merc_y(NORTH)
    rw = 512
    rh = int(round(rw * (my1 - my0) / (mx1 - mx0)))
    elev_grid = decode_terrarium_grid(rw, rh)

    print("3. Generating shaded relief overlay & slope grid...")
    relief_img, slope_grid = build_relief_and_slope(elev_grid)
    relief_img.save(OUT_DATA / "terrain_relief.png", "PNG", optimize=True)
    print(f"   terrain_relief.png: {relief_img.size}, {(OUT_DATA / 'terrain_relief.png').stat().st_size} bytes")

    print("4. Extracting 20 m marching-squares contours...")
    contours_gj = marching_squares_contours(elev_grid, [20, 40, 60, 80, 100, 120, 140, 160])
    (OUT_DATA / "contours.geojson").write_text(json.dumps(contours_gj, ensure_ascii=False), encoding="utf-8")
    print(f"   contours: {len(contours_gj['features'])} polylines")

    # Compute exact site projections, DEM elevations & inter-site distances
    ch_a, off_a = project_pt(SITES[0]["lat"], SITES[0]["lon"])
    ch_b, off_b = project_pt(SITES[1]["lat"], SITES[1]["lon"])
    ch_c, off_c = project_pt(SITES[2]["lat"], SITES[2]["lon"])
    ch_d, _ = project_pt(22.36808, 114.25994)

    path_distances = {
        "ab_straight": round(haversine_m(SITES[0]["lat"], SITES[0]["lon"], SITES[1]["lat"], SITES[1]["lon"]), 1),
        "bc_straight": round(haversine_m(SITES[1]["lat"], SITES[1]["lon"], SITES[2]["lat"], SITES[2]["lon"]), 1),
        "ac_straight": round(haversine_m(SITES[0]["lat"], SITES[0]["lon"], SITES[2]["lat"], SITES[2]["lon"]), 1),
        "cd_straight": round(haversine_m(SITES[2]["lat"], SITES[2]["lon"], 22.36808, 114.25994), 1),
        "ab_stream": round(ch_b - ch_a, 1),
        "bc_stream": round(ch_c - ch_b, 1),
        "ac_stream": round(ch_c - ch_a, 1),
        "cd_stream": round(ch_d - ch_c, 1),
    }
    print("   Site stream offsets (m from OSM line):", round(off_a, 1), round(off_b, 1), round(off_c, 1))
    print("   Distances:", path_distances)

    # Enrich sites & export GeoJSON
    site_features = []
    for s, ch in zip(SITES, [ch_a, ch_b, ch_c]):
        dem_e = round(sample_elev_at(elev_grid, s["lat"], s["lon"]), 1)
        props = dict(s)
        props["dem_elev_m"] = dem_e
        props["stream_chainage_m"] = round(ch, 1)
        props["dist_from_a_stream_m"] = round(ch - ch_a, 1)
        site_features.append({
            "type": "Feature",
            "properties": props,
            "geometry": {"type": "Point", "coordinates": [s["lon"], s["lat"]]},
        })
    (OUT_DATA / "field_sites.geojson").write_text(
        json.dumps({"type": "FeatureCollection", "features": site_features}, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    # Reference anchors
    # Find upstream weir point (~200 m upstream of Site A on western tributary)
    weir_target_ch = max(0.0, ch_a - 210.0)
    weir_idx = min(range(len(chainage)), key=lambda i: abs(chainage[i] - weir_target_ch))
    anchors = {
        "type": "FeatureCollection",
        "features": [
            {
                "type": "Feature",
                "properties": {
                    "id": "confluence",
                    "name": "Pak Kong Tributary Confluence",
                    "kind": "Hydrological Junction",
                    "summary": "Exact OSM junction where the northern Pak Kong tributary (北港 / 狐狸頭坑) merges with the western tributary just 1.9 m upstream of Site C, driving the 8.2x discharge jump.",
                },
                "geometry": {"type": "Point", "coordinates": [CONFLUENCE_NODE[1], CONFLUENCE_NODE[0]]},
            },
            {
                "type": "Feature",
                "properties": {
                    "id": "site_d",
                    "name": "Site D — Tai Chung Hau Estuary (Not Sampled)",
                    "kind": "Estuarine Outlet",
                    "summary": f"Marked in red on the field map near Habitat (立德台) where the channel passes through a box culvert under Sai Kung Highway into Hebe Haven (~{path_distances['cd_stream']} m downstream of Site C).",
                },
                "geometry": {"type": "Point", "coordinates": [114.25994, 22.36808]},
            },
            {
                "type": "Feature",
                "properties": {
                    "id": "weir",
                    "name": "Weir & Pumping Station (Upstream of Site A)",
                    "kind": "Water Abstraction Structure",
                    "summary": "Marked on the 1:5,000 base map upstream of Site A along the western tributary (~37–50 m contour band).",
                },
                "geometry": {"type": "Point", "coordinates": [round(path_coords[weir_idx][1], 6), round(path_coords[weir_idx][0], 6)]},
            },
            {
                "type": "Feature",
                "properties": {
                    "id": "pak_kong",
                    "name": "Pak Kong / Golf & Tennis Academy Catchment",
                    "kind": "Northern Tributary Source",
                    "summary": "Northern tributary drains south past Pak Kong (北港), Wu Lei Tau (狐狸頭) and the Hong Kong Golf & Tennis Academy before joining above Site C.",
                },
                "geometry": {"type": "Point", "coordinates": [114.2577, 22.3765]},
            },
        ],
    }
    (OUT_DATA / "reference_anchors.geojson").write_text(json.dumps(anchors, ensure_ascii=False, indent=2), encoding="utf-8")

    # Probe grid (96x100) + Longitudinal profile along path_coords
    pw = 96
    ph = int(round(pw * rh / rw))
    probe_elev = []
    probe_slope = []
    for y in range(ph):
        sy = int(round(y / (ph - 1) * (rh - 1)))
        for x in range(pw):
            sx = int(round(x / (pw - 1) * (rw - 1)))
            probe_elev.append(round(elev_grid[sy][sx], 1))
            probe_slope.append(round(slope_grid[sy][sx], 1))

    long_profile = []
    for (la, lo), ch in zip(path_coords, chainage):
        if WEST <= lo <= EAST and SOUTH <= la <= NORTH:
            long_profile.append({
                "dist_m": round(ch, 1),
                "elev_m": round(sample_elev_at(elev_grid, la, lo), 1),
                "lat": round(la, 6),
                "lon": round(lo, 6),
            })

    probe_payload = {
        "bounds": [WEST, SOUTH, EAST, NORTH],
        "cols": pw,
        "rows": ph,
        "elev": probe_elev,
        "slope": probe_slope,
        "site_distances": path_distances,
        "site_chainage": {
            "A": round(ch_a, 1),
            "B": round(ch_b, 1),
            "C": round(ch_c, 1),
            "D": round(ch_d, 1),
        },
        "long_profile": long_profile,
    }
    (OUT_DATA / "probe_grid.json").write_text(json.dumps(probe_payload, ensure_ascii=False), encoding="utf-8")
    print(f"5. Saved probe_grid.json ({(OUT_DATA / 'probe_grid.json').stat().st_size} bytes)")

    print("6. Rendering publication static GIS map PNG...")
    render_static_gis_map(streams_gj, contours_gj, path_distances)
    print("DONE!")


if __name__ == "__main__":
    main()
