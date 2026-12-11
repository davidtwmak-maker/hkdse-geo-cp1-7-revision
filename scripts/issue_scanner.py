#!/usr/bin/env python3
"""
HKDSE Geography CP1–CP7 Automated Daily Issue Scanner
Runs daily via GitHub Actions (07:30 HKT) at $0 cost using Python stdlib only.
- Scouts official HK Government (info.gov.hk / CEDD / DSD / PlanD / URA / HKO / EPD / DEVB)
  and Global Geography / Sustainability / Hazards feeds (USGS, Smithsonian GVP,
  Mongabay, Carbon Brief, targeted HK & Global News RSS).
- Uses word-boundary syllabus matching + balanced per-CP capping (max 12 per CP) so
  every Compulsory Part CP1–CP7 has high-signal, zero-fluff DBQ & Essay cases.
- Optionally enriches top daily issues with Gemini AI 3-part DBQ hooks & 6-lens
  evaluation snapshots when GEMINI_API_KEY is set in GitHub Actions Secrets.
"""

import datetime
import email.utils
import hashlib
import html
import json
import os
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISSUES_JSON = os.path.join(ROOT, "issues.json")
DIGEST_DIR = os.path.join(ROOT, "digests")
os.makedirs(DIGEST_DIR, exist_ok=True)

HKT = datetime.timezone(datetime.timedelta(hours=8))
NOW_HKT = datetime.datetime.now(HKT)
USER_AGENT = "HKDSE-Geography-IssueScanner/1.1 (+https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/)"


def gnews(query, hk=False):
    q = urllib.parse.quote(query)
    if hk:
        return f"https://news.google.com/rss/search?q={q}&hl=en-HK&gl=HK&ceid=HK:en"
    return f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"


# =============================================================================
# 1. OFFICIAL & HIGH-SIGNAL FEEDS (ALL VERIFIED XML/JSON)
# =============================================================================
FEEDS = [
    # --- HONG KONG GOVERNMENT & TECHNICAL DEPARTMENTS (CP2, CP4, CP7, EP1/EP2) ---
    {
        "name": "HKSAR Gov Press Releases",
        "url": "https://www.info.gov.hk/gia/rss/general_en.xml",
        "kind": "rss",
        "region": "hk_gov",
        "max_keep": 10,
        "require_geo_match": True,
    },
    {
        "name": "HKSAR Gov (info.gov.hk) Technical Archive",
        "url": gnews(
            'site:info.gov.hk ("Drainage Services" OR "CEDD" OR "Planning Department" OR "Urban Renewal" OR "Northern Metropolis" OR "Observatory" OR "slope safety" OR "brownfield" OR "reclamation" OR "Climate Action")',
            hk=True,
        ),
        "kind": "rss",
        "region": "hk_gov",
        "max_keep": 10,
        "require_geo_match": True,
    },
    {
        "name": "HK DSD / CEDD — Floods, Coasts & Slopes",
        "url": gnews(
            '"Hong Kong" ("Drainage Services Department" OR "CEDD" OR "stormwater" OR "sponge city" OR "river revitalisation" OR "coastal hazard" OR "storm surge" OR "landslide" OR "slope safety" OR "black rainstorm")',
            hk=True,
        ),
        "kind": "rss",
        "region": "hk_gov",
        "default_cp": "CP2",
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "HK PlanD / URA / DEVB — Urban & Sustainability",
        "url": gnews(
            '"Hong Kong" ("Urban Renewal Authority" OR "Planning Department" OR "Northern Metropolis" OR "brownfield" OR "Kau Yi Chau" OR "San Tin Technopole" OR "urban heat island" OR "district cooling")',
            hk=True,
        ),
        "kind": "rss",
        "region": "hk_gov",
        "default_cp": "CP4",
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "Hong Kong Observatory & Climate Policy",
        "url": gnews(
            '"Hong Kong" ("Hong Kong Observatory" OR "Climate Action Plan 2050" OR "extreme heat" OR "very hot" OR "sea level" OR "carbon neutrality" OR "tropical cyclone")',
            hk=True,
        ),
        "kind": "rss",
        "region": "hk_gov",
        "default_cp": "CP7",
        "max_keep": 6,
        "require_geo_match": True,
    },
    # --- GLOBAL ISSUES & NEW SOLUTIONS (CP1, CP3, CP5, CP6, CP7) ---
    {
        "name": "USGS Significant Earthquakes",
        "url": "https://earthquake.usgs.gov/earthquakes/feed/v1.0/summary/significant_month.geojson",
        "kind": "usgs_json",
        "region": "global",
        "default_cp": "CP1",
        "max_keep": 5,
        "require_geo_match": False,
    },
    {
        "name": "Smithsonian GVP Volcanoes",
        "url": "https://volcano.si.edu/news/WeeklyVolcanoRSS.xml",
        "kind": "rss",
        "region": "global",
        "default_cp": "CP1",
        "max_keep": 5,
        "require_geo_match": False,
    },
    {
        "name": "Global Solutions — CP3 Industry & Green Steel",
        "url": gnews(
            '("green steel" OR "electric arc furnace" OR "semiconductor cluster" OR "industrial relocation" OR "San Tin Technopole" OR "re-industrialisation") '
            '(China OR Asia OR manufacturing OR steel)',
            hk=False,
        ),
        "kind": "rss",
        "region": "global",
        "default_cp": "CP3",
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "Global Solutions — CP5 Sustainable Farming & Drought",
        "url": gnews(
            '("sand dam" OR "drip irrigation" OR "soil salinisation" OR "drought-tolerant crops" OR "regenerative agriculture" OR "Sahel drought" OR "California drought") '
            '(farming OR agriculture OR water)',
            hk=False,
        ),
        "kind": "rss",
        "region": "global",
        "default_cp": "CP5",
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "Mongabay — Tropical Forests & Solutions",
        "url": "https://news.mongabay.com/feed/",
        "kind": "rss",
        "region": "global",
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "Carbon Brief — Climate Science & Policy",
        "url": "https://www.carbonbrief.org/feed/",
        "kind": "rss",
        "region": "global",
        "default_cp": "CP7",
        "max_keep": 8,
        "require_geo_match": True,
    },
]

# =============================================================================
# 2. WORD-BOUNDED HKDSE SYLLABUS TAXONOMY & NOISE FILTER
# =============================================================================
NOISE_RE = re.compile(
    r"\b(swimming pool|hongkong post|aquatic products|customs|vaccination|lottery|"
    r"concert|film festival|horse racing|football|basketball|murder|arrested|court|"
    r"sleighing|postage|stamp|celebrity|fashion|stock price|quarterly earnings|calendar)\b",
    re.IGNORECASE,
)

HK_DEPT_RE = re.compile(
    r"\b(cedd|civil engineering and development department|dsd|drainage services department|"
    r"pland|planning department|ura|urban renewal authority|hko|hong kong observatory|"
    r"epd|environmental protection department|wsd|water supplies department|afcd|"
    r"development bureau|devb|northern metropolis|town planning board|geotechnical engineering office|"
    r"hong kong|kowloon|new territories|tsuen wan|sha tin|kai tak|san tin|yuen long|tai po|sai kung)\b",
    re.IGNORECASE,
)

CP_RULES = {
    "CP1": {
        "label": "Opportunities & Risks (Tectonics & Hazards)",
        "keywords": [
            "earthquake", "tsunami", "volcano", "volcanic", "eruption", "seismic",
            "tectonic", "subduction", "pyroclastic", "lahar", "fault line", "ring of fire",
            "quake", "magma", "ash plume", "seismic retrofitting", "early warning",
        ],
        "cards": ["c-1", "c-5", "c-6", "e-1", "e-2", "e-4"],
        "hook_template": (
            "Part (a)–(b): Account for the tectonic process/hazard mechanism behind this event. "
            "Part (c): Evaluate whether hard engineering (seismic retrofitting / barriers) or "
            "non-structural preparedness (early warning / zoning / drills) is more feasible here."
        ),
    },
    "CP2": {
        "label": "River & Coastal Environments (Flooding & Coasts)",
        "keywords": [
            "drainage services", "dsd", "stormwater", "storage tank", "sponge city",
            "river revitalisation", "river revitalization", "flooding", "flash flood",
            "coastal hazard", "coastal erosion", "storm surge", "seawall", "breakwater",
            "mangrove", "beach nourishment", "channelisation", "channelization", "barrage",
            "black rainstorm", "catchment", "surface runoff", "landslip", "landslide",
            "slope safety", "lpmitp", "floodwall", "drainage",
        ],
        "cards": ["c-9", "c-10", "c-15", "e-9", "e-11", "e-14"],
        "hook_template": (
            "Part (a)–(b): Explain how urban runoff or coastal wave/surge processes elevate flood or erosion risk. "
            "Part (c): Weigh hard engineering (storage tanks, seawalls, channelisation) against soft/ecological "
            "measures (sponge city, river revitalisation, mangroves) using cost, side-effects & extreme-event limits."
        ),
    },
    "CP3": {
        "label": "Changing Industrial Location (Industry & Tech Shift)",
        "keywords": [
            "iron and steel", "green steel", "electric arc furnace", "industrial location",
            "re-industrialisation", "reindustrialisation", "microelectronics", "semiconductor",
            "san tin technopole", "agglomeration", "deindustrialisation", "deindustrialization",
            "supply chain shift", "industrial relocation", "high-tech cluster", "innopark",
            "manufacturing hub", "steel plant", "steelmaking", "reshoring", "nearshoring",
        ],
        "cards": ["c-19", "c-21", "c-23", "e-17", "e-19", "e-21"],
        "hook_template": (
            "Part (a)–(b): Explain the locational pull factors (agglomeration, R&D, port/market, policy) driving this shift. "
            "Part (c): Evaluate whether green upgrading / high-tech transition balances industrial competitiveness "
            "with jobs, capital cost, and environmental regulation."
        ),
    },
    "CP4": {
        "label": "Building a Sustainable City (HK Urban Planning)",
        "keywords": [
            "planning department", "urban renewal authority", "northern metropolis",
            "brownfield", "reclamation", "kau yi chau", "cavern", "new development area",
            "urban decay", "urban renewal", "urban redevelopment", "gentrification",
            "urban heat island", "district cooling", "green belt", "country park",
            "town planning board", "transit-oriented", "walkability", "waste-to-energy",
            "subdivided unit", "transitional housing", "light public housing", "land supply",
            "housing estate", "new town",
        ],
        "cards": ["c-27", "c-29", "c-31", "e-25", "e-28", "e-31"],
        "hook_template": (
            "Part (a)–(b): Identify the urban land-use conflict, decay symptom or UHI process evidenced here. "
            "Part (c): Evaluate the planning trade-offs (land supply vs ecological/fiscal cost, redevelopment vs "
            "rehabilitation & gentrification, compact density vs liveability)."
        ),
    },
    "CP5": {
        "label": "Combating Famine (Sustainable Farming & Food Security)",
        "keywords": [
            "famine", "food security", "drought", "desertification", "sahel", "salinisation",
            "salinization", "drip irrigation", "irrigation", "sand dam", "agroforestry",
            "regenerative agriculture", "organic farming", "precision farming", "drought-tolerant",
            "soil degradation", "over-cultivation", "eutrophication", "agrochemical", "pesticide",
            "fertiliser", "fertilizer", "california water", "california drought", "colorado river",
            "aquifer depletion", "crop failure", "agrivoltaics", "soil moisture", "sustainable farming",
        ],
        "cards": ["c-34", "c-36", "c-38", "e-34", "e-37", "e-39"],
        "hook_template": (
            "Part (a)–(b): Explain how physical water constraints interact with human farming pressures here. "
            "Part (c): Assess whether this agricultural measure is economically feasible, ecologically sustainable, "
            "and suited to local farmers' capital & tech level (LDC vs MDC)."
        ),
    },
    "CP6": {
        "label": "Disappearing Green Canopy (Rainforests & Deforestation)",
        "keywords": [
            "rainforest", "deforestation", "amazon", "borneo", "congo basin", "palm oil",
            "peatland", "peat fire", "haze", "redd+", "reforestation", "afforestation",
            "forest loss", "indigenous land", "illegal logging", "cattle ranching",
            "biodiversity loss", "carbon sink", "forest conservation", "ecotourism",
            "deforestation-free", "eudr", "tropical forest", "fsc", "tropical rainforest",
        ],
        "cards": ["c-42", "c-44", "c-46", "e-41", "e-43", "e-46"],
        "hook_template": (
            "Part (a)–(b): Trace how clearing disrupts the closed Gersmehl nutrient cycle, hydrology, or carbon sink. "
            "Part (c): Evaluate the conservation measure's effectiveness against enforcement gaps, leakage, "
            "local livelihoods, and sovereign development pressures."
        ),
    },
    "CP7": {
        "label": "Climate Change (Global Warming, Energy & Adaptation)",
        "keywords": [
            "climate change", "global warming", "greenhouse gas", "carbon neutral", "carbon neutrality",
            "net zero", "sea level rise", "sea-level rise", "permafrost", "albedo", "arctic sea ice",
            "glacier", "coral bleaching", "extreme heat", "very hot", "hong kong observatory",
            "renewable energy", "solar power", "wind power", "nuclear power", "carbon pricing", "cbam",
            "carbon capture", "paris agreement", "cop29", "cop30", "cop31", "climate adaptation",
            "climate action plan 2050", "methane", "heatwave", "el nino", "la nina", "decarbonisation",
        ],
        "cards": ["c-49", "c-52", "c-55", "e-49", "e-52", "e-55"],
        "hook_template": (
            "Part (a)–(b): Link this trend to the enhanced greenhouse effect, positive feedback loops, or local UHI amplification. "
            "Part (c): Weigh mitigation (renewables, carbon pricing, CCS) against adaptation, noting MDC–LDC equity "
            "and implementation bottlenecks."
        ),
    },
}

# Precompile word-boundary keyword patterns
CP_PATTERNS = {
    cp: [(kw, re.compile(r"\b" + re.escape(kw) + r"\b", re.IGNORECASE)) for kw in cfg["keywords"]]
    for cp, cfg in CP_RULES.items()
}

MEASURE_RE = re.compile(
    r"\b(scheme|strategy|policy|measure|programme|program|retrofit|barrier|storage tank|"
    r"restoration|conservation|ban|carbon tax|carbon pricing|subsidy|initiative|technology|"
    r"early warning|zoning|revitalisation|revitalization|redevelopment|rehabilitation|"
    r"diversion|renewable|target|precinct|technopole|shelterbelt|sand dam|drip irrigation)\b",
    re.IGNORECASE,
)

DATA_SIGNALS_RE = re.compile(
    r"(\b\d+(?:\.\d+)?\s?(?:%|percent|billion|million|hectares|ha\b|km2|km²|mm\b|°c|mw\b|gw\b|tonnes|tons|hk\$|us\$|\$|magnitude\s?\d))",
    re.IGNORECASE,
)


def strip_html(text):
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def parse_pubdate(raw):
    if not raw:
        return NOW_HKT
    raw = raw.strip()
    try:
        dt = email.utils.parsedate_to_datetime(raw)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=datetime.timezone.utc)
        return dt.astimezone(HKT)
    except Exception:
        pass
    for fmt in ("%Y-%m-%dT%H:%M:%S%z", "%Y-%m-%dT%H:%M:%SZ", "%Y-%m-%d"):
        try:
            dt = datetime.datetime.strptime(raw[:25], fmt)
            if dt.tzinfo is None:
                dt = dt.replace(tzinfo=datetime.timezone.utc)
            return dt.astimezone(HKT)
        except Exception:
            continue
    return NOW_HKT


def fetch_url(url, timeout=18):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def parse_rss_or_atom(raw_bytes, feed):
    items = []
    root = ET.fromstring(raw_bytes)
    channel = root.find("channel")
    if channel is not None:
        for it in channel.findall("item")[:25]:
            title = strip_html(it.findtext("title"))
            link = (it.findtext("link") or "").strip()
            desc = strip_html(it.findtext("description"))
            pub = parse_pubdate(it.findtext("pubDate"))
            if title and link:
                items.append({
                    "title": title, "url": link, "summary": desc[:320],
                    "published": pub.strftime("%Y-%m-%d"), "source": feed["name"],
                    "region": feed["region"], "default_cp": feed.get("default_cp"),
                    "require_geo_match": feed.get("require_geo_match", True),
                })
    else:
        ns = {"a": "http://www.w3.org/2005/Atom"}
        for entry in root.findall("a:entry", ns)[:25]:
            title = strip_html(entry.findtext("a:title", "", ns))
            link_el = entry.find("a:link", ns)
            link = link_el.attrib.get("href", "") if link_el is not None else ""
            desc = strip_html(entry.findtext("a:summary", "", ns) or entry.findtext("a:content", "", ns))
            pub = parse_pubdate(entry.findtext("a:updated", "", ns) or entry.findtext("a:published", "", ns))
            if title and link:
                items.append({
                    "title": title, "url": link, "summary": desc[:320],
                    "published": pub.strftime("%Y-%m-%d"), "source": feed["name"],
                    "region": feed["region"], "default_cp": feed.get("default_cp"),
                    "require_geo_match": feed.get("require_geo_match", True),
                })
    return items


def parse_usgs_json(raw_bytes, feed):
    data = json.loads(raw_bytes.decode("utf-8", errors="ignore"))
    items = []
    for feat in data.get("features", [])[:15]:
        props = feat.get("properties", {})
        geom = feat.get("geometry", {})
        coords = geom.get("coordinates", [0, 0, 0])
        mag = props.get("mag") or 0
        if mag < 5.0:
            continue
        place = props.get("place", "Unknown region")
        depth = coords[2] if len(coords) > 2 else None
        ts = props.get("time", 0) / 1000.0
        dt = datetime.datetime.fromtimestamp(ts, tz=HKT) if ts else NOW_HKT
        tsunami = "Tsunami alert issued. " if props.get("tsunami") else ""
        depth_str = f"Focus depth: {depth:.1f} km ({'shallow' if depth < 70 else 'intermediate/deep'}). " if depth is not None else ""
        title = f"M{mag} Earthquake — {place}"
        summary = f"USGS Significant Event: Magnitude {mag} earthquake near {place}. {depth_str}{tsunami}Strong CP1 case for focus depth, plate boundary & MDC/LDC vulnerability."
        items.append({
            "title": title, "url": props.get("url", "https://earthquake.usgs.gov/"),
            "summary": summary, "published": dt.strftime("%Y-%m-%d"),
            "source": feed["name"], "region": "global", "default_cp": "CP1",
            "require_geo_match": False,
        })
    return items


def classify_and_score(item):
    blob = f"{item['title']} {item['summary']}"
    if NOISE_RE.search(blob):
        return None

    cp_scores = {}
    matched_kws = {}
    for cp, patterns in CP_PATTERNS.items():
        hits = [kw for kw, pat in patterns if pat.search(blob)]
        if hits:
            cp_scores[cp] = len(hits)
            matched_kws[cp] = hits

    if not cp_scores:
        if item.get("require_geo_match", True):
            return None
        primary_cp = item.get("default_cp") or "CP7"
        cp_list = [primary_cp]
        top_hits = []
    else:
        sorted_cps = sorted(cp_scores.items(), key=lambda x: (-x[1], x[0]))
        # Tie-breaker: prefer feed's default_cp if tied for top score
        top_score = sorted_cps[0][1]
        tied = [c for c, sc in sorted_cps if sc == top_score]
        if item.get("default_cp") in tied:
            primary_cp = item["default_cp"]
        else:
            primary_cp = sorted_cps[0][0]
        cp_list = [primary_cp] + [c for c, _ in sorted_cps if c != primary_cp][:1]
        top_hits = matched_kws[primary_cp][:4]

    is_hk_gov = item["region"] == "hk_gov" or bool(HK_DEPT_RE.search(blob))
    has_data = bool(DATA_SIGNALS_RE.search(blob))
    has_measure = bool(MEASURE_RE.search(blob))

    raw_score = 2
    if cp_scores.get(primary_cp, 0) >= 2:
        raw_score += 1
    if is_hk_gov and primary_cp in ("CP2", "CP4", "CP7"):
        raw_score += 1
    if has_data:
        raw_score += 1
    if has_measure:
        raw_score += 1
    score = max(2, min(5, raw_score))

    uid = hashlib.sha1((item["title"].lower() + "|" + primary_cp).encode("utf-8")).hexdigest()[:12]
    signals = []
    if is_hk_gov:
        signals.append("HK Gov / Technical Data")
    if has_data:
        signals.append("Quantitative Figures")
    if has_measure:
        signals.append("Policy / Measure Evaluation")
    if len(cp_list) > 1:
        signals.append(f"Cross-Topic ({' + '.join(cp_list)})")

    return {
        "id": uid,
        "title": item["title"],
        "url": item["url"],
        "summary": item["summary"] or "Click through to inspect the full official release, figures, and maps.",
        "published": item["published"],
        "source": item["source"],
        "region": "hk_gov" if is_hk_gov else "global",
        "cp": primary_cp,
        "cps": cp_list,
        "score": score,
        "signals": signals,
        "keywords": top_hits,
        "relatedCards": CP_RULES[primary_cp]["cards"],
        "examHook": CP_RULES[primary_cp]["hook_template"],
        "aiEnriched": False,
        "aiAngle": None,
    }


def enrich_with_gemini(issues, max_items=5):
    """Optional Option-3 enrichment using GEMINI_API_KEY GitHub Secret (zero extra pip packages)."""
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("GEMINI_API_KEY not set — using zero-cost deterministic HKDSE exam angles.")
        return issues

    targets = [it for it in issues if not it.get("aiEnriched") and it["score"] >= 4][:max_items]
    if not targets:
        return issues

    print(f"Enriching {len(targets)} top issues with Gemini AI...")
    endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

    for it in targets:
        prompt = (
            "You are an expert HKDSE Geography senior examiner. Analyse this news/government update "
            "for Compulsory Parts CP1–CP7 and return STRICT JSON only with keys: "
            '"dbq_q" (1 concise 2-part HKDSE DBQ question: Part a/b mechanism + Part c evaluation), '
            '"merits" (1 crisp sentence on measure strength), '
            '"limits" (1 crisp sentence on limitation/trade-off), '
            '"condition" (1 crisp sentence on MDC/LDC/HK condition for success).\n\n'
            f"Module: {it['cp']} ({CP_RULES[it['cp']]['label']})\n"
            f"Source: {it['source']} ({it['published']})\n"
            f"Headline: {it['title']}\n"
            f"Summary: {it['summary']}\n"
        )
        body = json.dumps({
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.3, "responseMimeType": "application/json"},
        }).encode("utf-8")
        req = urllib.request.Request(endpoint, data=body, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=25) as resp:
                res = json.loads(resp.read().decode("utf-8"))
            txt = res["candidates"][0]["content"]["parts"][0]["text"]
            parsed = json.loads(txt)
            if parsed.get("dbq_q"):
                it["aiEnriched"] = True
                it["aiAngle"] = {
                    "dbq_q": str(parsed.get("dbq_q", "")).strip(),
                    "merits": str(parsed.get("merits", "")).strip(),
                    "limits": str(parsed.get("limits", "")).strip(),
                    "condition": str(parsed.get("condition", "")).strip(),
                }
                print("  AI enriched:", it["title"][:65])
        except Exception as e:
            print(f"  Gemini skip ({it['id']}):", e)
    return issues


def write_weekly_digest(issues):
    iso_year, iso_week, _ = NOW_HKT.isocalendar()
    week_tag = f"{iso_year}-W{iso_week:02d}"
    top_hk = sorted([i for i in issues if i["region"] == "hk_gov"], key=lambda x: (-x["score"], x["published"]), reverse=False)[:10]
    top_hk = sorted([i for i in issues if i["region"] == "hk_gov"], key=lambda x: (x["score"], x["published"]), reverse=True)[:10]
    top_global = sorted([i for i in issues if i["region"] == "global"], key=lambda x: (x["score"], x["published"]), reverse=True)[:12]

    lines = [
        f"# HKDSE Geography Issue Scout Digest — {week_tag}",
        f"*Auto-generated on {NOW_HKT.strftime('%Y-%m-%d %H:%M HKT')} by the CP1–CP7 Daily Issue Scanner.*",
        "",
        "> **How to use:** Scan the 4–5★ cases below for DBQ data stimuli (HK Gov) and new global evaluation measures (CP1, 3, 5, 6, 7).",
        "",
        "## 1. Hong Kong Government & Technical Radar (CP2, CP4, CP7 + EP1/EP2)",
        "",
    ]
    for idx, it in enumerate(top_hk, 1):
        stars = "★" * it["score"] + "☆" * (5 - it["score"])
        lines.append(f"### {idx}. [{it['cp']}] {it['title']} ({stars})")
        lines.append(f"- **Source & Date:** {it['source']} · {it['published']} · [Read Original]({it['url']})")
        lines.append(f"- **Summary:** {it['summary']}")
        if it.get("aiEnriched") and it.get("aiAngle"):
            a = it["aiAngle"]
            lines.append(f"- **AI DBQ Hook:** {a['dbq_q']}")
            lines.append(f"- **6-Lens Snapshot:** **Merits:** {a['merits']} | **Limits:** {a['limits']} | **Condition:** {a['condition']}")
        else:
            lines.append(f"- **Exam Angle:** {it['examHook']}")
        lines.append("")

    lines.append("## 2. Global Issues & New Solutions Radar (CP1, CP3, CP5, CP6, CP7)")
    lines.append("")
    for idx, it in enumerate(top_global, 1):
        stars = "★" * it["score"] + "☆" * (5 - it["score"])
        lines.append(f"### {idx}. [{it['cp']}] {it['title']} ({stars})")
        lines.append(f"- **Source & Date:** {it['source']} · {it['published']} · [Read Original]({it['url']})")
        lines.append(f"- **Summary:** {it['summary']}")
        if it.get("aiEnriched") and it.get("aiAngle"):
            a = it["aiAngle"]
            lines.append(f"- **AI DBQ Hook:** {a['dbq_q']}")
            lines.append(f"- **6-Lens Snapshot:** **Merits:** {a['merits']} | **Limits:** {a['limits']} | **Condition:** {a['condition']}")
        else:
            lines.append(f"- **Exam Angle:** {it['examHook']}")
        lines.append("")

    md = "\n".join(lines)
    with open(os.path.join(DIGEST_DIR, f"{week_tag}.md"), "w", encoding="utf-8") as f:
        f.write(md)
    with open(os.path.join(DIGEST_DIR, "LATEST_WEEKLY_DIGEST.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Wrote digests/{week_tag}.md & digests/LATEST_WEEKLY_DIGEST.md")


def main():
    existing = {}
    if os.path.exists(ISSUES_JSON):
        try:
            with open(ISSUES_JSON, encoding="utf-8") as f:
                old = json.load(f)
            for it in old.get("issues", []):
                existing[it["id"]] = it
        except Exception as e:
            print("Could not load existing issues.json:", e)

    new_count = 0
    feed_status = []

    for feed in FEEDS:
        try:
            if "news.google.com" in feed["url"]:
                time.sleep(1.5)
            raw = fetch_url(feed["url"])
            parsed = parse_usgs_json(raw, feed) if feed["kind"] == "usgs_json" else parse_rss_or_atom(raw, feed)
            candidates = []
            for raw_item in parsed:
                scored = classify_and_score(raw_item)
                if scored:
                    candidates.append(scored)
            candidates.sort(key=lambda x: (x["score"], x["published"]), reverse=True)
            kept_list = candidates[: feed.get("max_keep", 8)]
            for sc in kept_list:
                if sc["id"] not in existing:
                    existing[sc["id"]] = sc
                    new_count += 1
            feed_status.append({"name": feed["name"], "region": feed["region"], "ok": True, "matched": len(kept_list)})
            print(f"[OK] {feed['name']}: {len(parsed)} raw -> {len(kept_list)} kept")
        except Exception as e:
            feed_status.append({"name": feed["name"], "region": feed["region"], "ok": False, "matched": 0})
            print(f"[WARN] {feed['name']} failed: {e}")

    # Balance rolling 90-day window: max 12 best issues per CP so every CP1-CP7 stays well represented!
    cutoff = (NOW_HKT - datetime.timedelta(days=90)).strftime("%Y-%m-%d")
    by_cp = {f"CP{i}": [] for i in range(1, 8)}
    for it in existing.values():
        if it.get("published", "2026-01-01") >= cutoff and it.get("cp") in by_cp:
            by_cp[it["cp"]].append(it)

    balanced = []
    for cp, lst in by_cp.items():
        lst.sort(key=lambda x: (x.get("score", 0), x.get("published", "")), reverse=True)
        balanced.extend(lst[:12])
    balanced.sort(key=lambda x: (x.get("published", ""), x.get("score", 0)), reverse=True)

    balanced = enrich_with_gemini(balanced, max_items=5)

    out_payload = {
        "updatedAt": NOW_HKT.strftime("%Y-%m-%d %H:%M HKT"),
        "aiEnabled": bool(os.environ.get("GEMINI_API_KEY", "").strip()),
        "totalCount": len(balanced),
        "newToday": new_count,
        "feeds": feed_status,
        "issues": balanced,
    }
    with open(ISSUES_JSON, "w", encoding="utf-8") as f:
        json.dump(out_payload, f, ensure_ascii=False, indent=2)
    print(f"Saved {ISSUES_JSON}: {len(balanced)} balanced issues ({new_count} new)")

    write_weekly_digest(balanced)


if __name__ == "__main__":
    main()
