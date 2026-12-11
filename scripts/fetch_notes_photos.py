#!/usr/bin/env python3
"""Fetch verified CC-licensed / Public Domain geographical photographs from Wikimedia Commons API."""

import json
import subprocess
import time
import urllib.parse
import urllib.request
from pathlib import Path

ASSETS = Path("/Users/maktakwaidavidschool/.gemini/antigravity/brain/d830f643-3fb6-4f39-93cc-b04dc4aa4245/scratch/hkdse-geo-cp1-7-revision/notes/assets")
UA = "HKDSE-Geo-Revision-Hub/1.0 (https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/; educational non-profit)"

# Curated list: (mod_dir, output_filename, search_queries_in_priority, caption, fallback_queries)
PHOTO_TARGETS = [
    ("cp1", "photo-mount-fuji-stratovolcano.jpg", ["Mount Fuji crater snow cone Japan", "Kilauea Halemaumau crater lava"], "Composite stratovolcano (Mount Fuji, Japan) showing symmetrical steep cone built from alternating felsic/intermediate lava and tephra layers."),
    ("cp1", "photo-san-andreas-fault.jpg", ["San Andreas Fault Carrizo Plain aerial", "San Andreas Fault Wallace Creek"], "San Andreas Fault (California, USA) — a classic conservative (transform) plate boundary fault scar visible at the surface."),
    ("cp1", "photo-tsunami-seawall-japan.jpg", ["Taro seawall Miyako Iwate tsunami", "Kamaishi breakwater tsunami Japan"], "Coastal tsunami defence seawall in Japan designed to attenuate wave height and delay inundation."),

    ("cp2", "photo-kai-tak-river-hk.jpg", ["Kai Tak River Hong Kong", "Kai Tak Nullah Wong Tai Sin"], "Kai Tak River (Hong Kong) after Drainage Services Department (DSD) blue-green river revitalisation."),

    ("cp3", "photo-steelworks-blast-furnace.jpg", ["Baosteel blast furnace Shanghai", "Steelworks blast furnace port"], "Integrated coastal steelworks situated beside deep-water shipping berths for imported iron ore."),
    ("cp3", "photo-silicon-valley-campus.jpg", ["Stanford University Hoover Tower campus", "Silicon Valley tech campus aerial"], "Silicon Valley innovation cluster anchored by Stanford University research and venture capital."),
    ("cp3", "photo-hk-kwai-tsing-port.jpg", ["Kwai Tsing Container Terminals Hong Kong"], "Kwai Tsing Container Terminals (Hong Kong) — containerised port logistics driving global multi-point production."),

    ("cp4", "photo-mong-kok-high-density.jpg", ["Mong Kok street high density buildings Hong Kong"], "High-density inner-city mixed land use in Mong Kok, Hong Kong (commercial ground floors beneath ageing residential blocks)."),
    ("cp4", "photo-shatin-new-town-hk.jpg", ["Sha Tin New Town Shing Mun River Hong Kong"], "Sha Tin New Town (Hong Kong) — planned high-rise decentralisation along the Shing Mun River and MTR East Rail corridor."),
    ("cp4", "photo-hk-urban-park-greening.jpg", ["Kowloon Park Hong Kong skyline trees", "West Kowloon Art Park Hong Kong"], "Urban green corridor and park space cooling Hong Kong's built-up core against the Urban Heat Island effect."),

    ("cp5", "photo-sahel-zai-bunds.jpg", ["Sahel landscape Niger agriculture", "Burkina Faso agriculture field", "Sahel desert greening"], "Semi-arid Sahelian farming landscape where low-cost water harvesting and agroforestry help restore degraded soils."),
    ("cp5", "photo-california-irrigated-valley.jpg", ["Imperial Valley California agriculture canal", "San Joaquin Valley irrigated farmland California"], "Large-scale irrigated commercial farmland in California fed by long-distance aqueducts."),
    ("cp5", "photo-drip-irrigation-field.jpg", ["Drip irrigation agriculture field", "Trickle drip irrigation rows"], "Precision drip irrigation delivering water directly to crop roots to reduce evaporation and salinisation."),

    ("cp6", "photo-tropical-rainforest-canopy.jpg", ["Amazon rainforest canopy aerial Brazil", "Borneo rainforest canopy mist"], "Dense multi-layered tropical rainforest canopy intercepting intense equatorial sunlight and convectional rain."),
    ("cp6", "photo-rainforest-buttress-roots.jpg", ["Buttress roots tropical rainforest tree"], "Buttress roots supporting tall emergent rainforest trees anchored in thin, heavily leached tropical soils."),
    ("cp6", "photo-deforestation-oil-palm.jpg", ["Oil palm plantation Borneo deforestation", "Amazon deforestation cattle clearing"], "Tropical rainforest cleared for commercial plantations and ranching, converting a closed nutrient cycle into an open leaky system."),

    ("cp7", "photo-glacier-retreat-melt.jpg", ["Athabasca Glacier retreat", "Glacier meltwater ice retreat climate change"], "Mountain glacier retreat providing physical evidence of long-term global warming and land-ice contribution to sea-level rise."),
    ("cp7", "photo-coral-bleaching.jpg", ["Bleached coral Acropora reef", "Coral bleaching Keppel"], "Coral bleaching triggered by marine heatwaves when warming oceans expel symbiotic algae."),
    ("cp7", "photo-solar-wind-renewables.jpg", ["Offshore wind farm solar power", "Solar photovoltaic farm renewable energy"], "Renewable energy deployment replacing fossil-fuel power generation to reduce carbon dioxide emissions."),

    ("ep1", "photo-hk-hexagonal-columns.jpg", ["High Island Reservoir hexagonal columns Hong Kong"], "Tuff hexagonal columnar joints at High Island Reservoir, Hong Kong UNESCO Global Geopark (Sai Kung Volcanic Rock Region)."),
    ("ep1", "photo-hk-lion-rock-granite.jpg", ["Amah Rock Sha Tin Hong Kong", "Lion Rock Kowloon Peak Hong Kong", "Lion Rock Country Park"], "Weathered Mesozoic granite peak and tor landform in Hong Kong (Lion Rock / Amah Rock) shaped by spheroidal weathering."),
    ("ep1", "photo-hk-tung-ping-chau.jpg", ["Tung Ping Chau siltstone layers Hong Kong"], "Gently dipping sedimentary siltstone beds and wave-cut platform at Tung Ping Chau, Hong Kong."),
    ("ep1", "photo-hk-slope-soil-nails.jpg", ["Slope stabilization Hong Kong", "Man-made slope Hong Kong"], "Engineered hillside slope stabilisation in Hong Kong with drainage channels and weep holes to cut pore water pressure."),

    ("maps_gis", "photo-hk-prd-satellite-nasa.jpg", ["Hong Kong Pearl River Delta satellite NASA", "Hong Kong Landsat astronaut photograph"], "Satellite / orbital view of Hong Kong and the Zhujiang (Pearl) River Delta showing rugged relief, coastal reclamation, and urban concentration."),
]


def api_get(params):
    qs = urllib.parse.urlencode(params)
    url = f"https://commons.wikimedia.org/w/api.php?{qs}"
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def find_best_image(queries):
    for q in queries:
        data = api_get({
            "action": "query",
            "format": "json",
            "generator": "search",
            "gsrnamespace": "6",
            "gsrsearch": f"{q} filetype:bitmap",
            "gsrlimit": "6",
            "prop": "imageinfo",
            "iiprop": "url|size|mime|extmetadata",
            "iiurlwidth": "1100",
        })
        pages = list((data.get("query") or {}).get("pages", {}).values())
        # Sort by index order
        pages.sort(key=lambda p: p.get("index", 999))
        for p in pages:
            infos = p.get("imageinfo") or []
            if not infos:
                continue
            ii = infos[0]
            mime = ii.get("mime", "")
            w = ii.get("width", 0)
            h = ii.get("height", 0)
            if mime not in ("image/jpeg", "image/png"):
                continue
            if w < 700 or h < 400:
                continue
            meta = ii.get("extmetadata") or {}
            lic = (meta.get("LicenseShortName") or {}).get("value", "")
            # Prefer CC / Public Domain
            if not any(k in lic.upper() for k in ("CC", "PUBLIC DOMAIN", "PD", "NASA", "USGOV")):
                continue
            thumb_url = ii.get("thumburl") or ii.get("url")
            author_raw = (meta.get("Artist") or {}).get("value", "Wikimedia Commons contributor")
            # Strip simple HTML tags from author
            import re
            author = re.sub(r"<[^>]+>", "", author_raw).strip()
            author = " ".join(author.split())[:90]
            return {
                "title": p.get("title", ""),
                "thumb_url": thumb_url,
                "source_url": ii.get("descriptionurl") or f"https://commons.wikimedia.org/wiki/{urllib.parse.quote(p.get('title', ''))}",
                "license": lic,
                "author": author or "Wikimedia Commons contributor",
            }
    return None


def main():
    credits_path = ASSETS / "photo_credits.json"
    credits = json.loads(credits_path.read_text(encoding="utf-8")) if credits_path.exists() else {}
    ok = 0
    failed = []
    for mod, fname, queries, caption in PHOTO_TARGETS:
        dst = ASSETS / mod / fname
        key = f"{mod}/{fname}"
        if dst.exists() and key in credits and fname not in ("photo-hk-lion-rock-granite.jpg", "photo-sahel-zai-bunds.jpg"):
            ok += 1
            continue
        dst.parent.mkdir(parents=True, exist_ok=True)
        try:
            info = find_best_image(queries)
            if not info:
                failed.append((fname, "No suitable CC image found"))
                continue
            req = urllib.request.Request(info["thumb_url"], headers={"User-Agent": UA})
            with urllib.request.urlopen(req, timeout=25) as resp:
                raw = resp.read()
            if len(raw) < 15000:
                failed.append((fname, f"Too small ({len(raw)} bytes)"))
                continue
            dst.write_bytes(raw)
            subprocess.run(["/usr/bin/sips", "-Z", "1100", "-s", "formatOptions", "80", str(dst)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=False)
            credits[f"{mod}/{fname}"] = {
                "path": f"notes/assets/{mod}/{fname}",
                "caption": caption,
                "author": info["author"],
                "license": info["license"],
                "source_url": info["source_url"],
                "commons_title": info["title"],
            }
            ok += 1
            print(f"OK [{mod}/{fname}] ({info['license']}) <- {info['title']}")
            time.sleep(0.35)
        except Exception as e:
            failed.append((fname, str(e)))
            print(f"ERR [{mod}/{fname}]: {e}")

    (ASSETS / "photo_credits.json").write_text(json.dumps(credits, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"\nSummary: {ok}/{len(PHOTO_TARGETS)} photos downloaded. Failed: {len(failed)}")
    for f, err in failed:
        print(f"  - {f}: {err}")


if __name__ == "__main__":
    main()
