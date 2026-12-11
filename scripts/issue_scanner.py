#!/usr/bin/env python3
"""
HKDSE Geography CP1–CP7 Automated Daily Issue Scanner
Runs daily via GitHub Actions (07:30 HKT) at $0 cost using Python stdlib only.
- Scouts official HK Government & local sources (info.gov.hk / CEDD / DSD / PlanD / URA / HKO / DEVB)
  and Global Geography / Sustainability / Hazards feeds (USGS, Smithsonian GVP,
  Mongabay, Carbon Brief, targeted Iron & Steel, IT Industry, & Sustainable Farming RSS).
- Strictly enforces Hong Kong local-only cases for CP2 (split into River and Coast)
  and splits CP3 into Iron & Steel and IT Industry.
- Uses word-boundary syllabus matching + near-duplicate deduplication + balanced per-CP / sub-topic
  capping (max 12 per CP) so every Compulsory Part CP1–CP7 has high-signal, zero-fluff DBQ & Essay cases.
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
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ISSUES_JSON = os.path.join(ROOT, "issues.json")
DIGEST_DIR = os.path.join(ROOT, "digests")
os.makedirs(DIGEST_DIR, exist_ok=True)

HKT = datetime.timezone(datetime.timedelta(hours=8))
NOW_HKT = datetime.datetime.now(HKT)
USER_AGENT = "HKDSE-Geography-IssueScanner/1.2 (+https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/)"


def gnews(query, hk=False):
    q = urllib.parse.quote(query)
    if hk:
        return f"https://news.google.com/rss/search?q={q}&hl=en-HK&gl=HK&ceid=HK:en"
    return f"https://news.google.com/rss/search?q={q}&hl=en-US&gl=US&ceid=US:en"


# =============================================================================
# 1. OFFICIAL & HIGH-SIGNAL FEEDS (ALL VERIFIED XML/JSON)
# =============================================================================
FEEDS = [
    # --- HONG KONG LOCAL & GOVERNMENT / TECHNICAL DEPARTMENTS (CP2, CP4, CP7) ---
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
            'site:info.gov.hk ("Drainage Services" OR "stormwater" OR "flooding" OR "Shoreline Management" OR "CEDD" OR "Planning Department" OR "Urban Renewal" OR "Northern Metropolis" OR "Climate Action") -"PRESS WEATHER" when:365d',
            hk=True,
        ),
        "kind": "rss",
        "region": "hk_gov",
        "max_keep": 10,
        "require_geo_match": True,
    },
    {
        "name": "HK DSD — CP2 Rivers, Flooding & Drainage (HK Local)",
        "url": gnews(
            '(site:dsd.gov.hk OR "Drainage Services Department" OR "Hong Kong") '
            '("flood resilience" OR "flood prevention" OR "drainage tunnel" OR "stormwater storage" OR "rainstorm defences" OR "Ping Che" OR "sponge city" OR "river revitalisation" OR "river revitalization" OR "Tsui Ping River" OR "Kai Tak River" OR "black rainstorm" OR "drainage improvement") when:365d',
            hk=True,
        ),
        "kind": "rss",
        "region": "hk_gov",
        "default_cp": "CP2",
        "default_subtopic": "river",
        "hk_only_feed": True,
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "HK CEDD / Gov — CP2 Coasts, Shorelines & Storm Surge (HK Local)",
        "url": gnews(
            '("Hong Kong" OR site:cedd.gov.hk OR site:info.gov.hk) '
            '("shoreline management" OR "eco-shoreline" OR "coastal hazard" OR "coastal enhancement" OR "coastal protection" OR "coastal erosion" OR "flood wall" OR "floodwall" OR "seawall" OR "breakwater" OR "storm surge" OR "mangrove planting" OR "flooding in Tai O" OR "Tseung Kwan O South") -"PRESS WEATHER" when:365d',
            hk=True,
        ),
        "kind": "rss",
        "region": "hk_gov",
        "default_cp": "CP2",
        "default_subtopic": "coast",
        "hk_only_feed": True,
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "HK PlanD / URA / DEVB — Urban & Sustainability",
        "url": gnews(
            '"Hong Kong" ("Urban Renewal Authority" OR "Planning Department" OR "Northern Metropolis" OR "brownfield" OR "Kau Yi Chau" OR "San Tin Technopole" OR "urban heat island" OR "district cooling") when:120d',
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
            '"Hong Kong" ("Hong Kong Observatory" OR "Climate Action Plan 2050" OR "extreme heat" OR "very hot" OR "sea level" OR "carbon neutrality" OR "tropical cyclone") when:120d',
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
        "name": "Global CP3 — Iron & Steel Industry & Green Steel",
        "url": gnews(
            '("iron and steel" OR "green steel" OR "electric arc furnace" OR "steel plant" OR "steelmaking" OR "steel industry" OR "Baowu" OR "blast furnace") '
            '(China OR Asia OR relocation OR decarbonisation OR decarbonization OR investment OR port OR ore) -earnings -shares -stock -NASDAQ when:90d',
            hk=False,
        ),
        "kind": "rss",
        "region": "global",
        "default_cp": "CP3",
        "default_subtopic": "iron_steel",
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "Global CP3 — IT Industry, Silicon Valley & Tech Clusters",
        "url": gnews(
            '("semiconductor fab" OR "chip factory" OR "Silicon Valley" OR "tech hub" OR "R&D hub" OR "IT industry" OR "microelectronics" OR "San Tin Technopole") '
            '(cluster OR hub OR campus OR relocation OR manufacturing OR expansion OR talent OR "living costs") when:90d',
            hk=False,
        ),
        "kind": "rss",
        "region": "global",
        "default_cp": "CP3",
        "default_subtopic": "it_industry",
        "max_keep": 8,
        "require_geo_match": True,
    },
    {
        "name": "Global Solutions — CP5 Sustainable Farming & Drought",
        "url": gnews(
            '("sand dam" OR "drip irrigation" OR "soil salinisation" OR "drought-tolerant crops" OR "regenerative agriculture" OR "Sahel drought" OR "California drought") '
            '(farming OR agriculture OR water) when:90d',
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
# 2. WORD-BOUNDED HKDSE SYLLABUS TAXONOMY, HK-LOCAL GUARD & NOISE FILTER
# =============================================================================
NOISE_RE = re.compile(
    r"\b(swimming pool|hongkong post|aquatic products|customs|vaccination|lottery|"
    r"concert|film festival|horse racing|football|basketball|murder|arrested|court|"
    r"sleighing|postage|stamp|celebrity|fashion|stock price|quarterly earnings|calendar|"
    r"press weather|south china coastal waters|shipping forecast|"
    r"earnings|shares|stocks|nasdaq|stock rout|ipo|"
    r"cannabis|drug trafficking|pre-match|livescore|goals stats|bus collision|"
    r"pavement fire|coastal trail challenge|coastal cleanup|soft tailoring|"
    r"flights delayed|damaged cable|explosions|swimming trunks|carnival|"
    r"innopark lease|open 4,000 homes|"
    r"elections|magistrate vote|movers and packers|street vendors|"
    r"visited drainage services|visits drainage services|delegation attends|"
    r"group visit|technical exchange|courtesy visit)\b",
    re.IGNORECASE,
)

OFFICIAL_HK_SOURCE_RE = re.compile(
    r"(?:info\.gov\.hk|dsd\.gov\.hk|cedd\.gov\.hk|pland\.gov\.hk|ura\.org\.hk|"
    r"hko\.gov\.hk|devb\.gov\.hk|epd\.gov\.hk|afcd\.gov\.hk|渠務署|\s-\s(?:CEDD|DSD)$)",
    re.IGNORECASE,
)

HK_LOCAL_RE = re.compile(
    r"(?<!\w)(?:hong kong|hksar|kowloon|new territories|lantau|hong kong island|"
    r"dsd|drainage services department|cedd|civil engineering and development department|"
    r"devb|development bureau|sdev|hko|hong kong observatory|pland|planning department|"
    r"ura|urban renewal authority|epd|afcd|wsd|town planning board|"
    r"tsui ping river|kai tak river|shing mun river|lam tsuen river|tung chung|"
    r"tai o|tseung kwan o|heng fa chuen|lei yue mun|yuen long|ping che|"
    r"happy valley|tai hang tung|sha tin|tai po|tsuen wan|sai kung|shui hau|"
    r"sheung shui|fanling|san tin|northern metropolis|kau yi chau|victoria harbour|"
    r"tolo harbour|deep bay|mai po|kwun tong|wan chai|tsim sha tsui|shek o|"
    r"cheung chau|lamma)(?!\w)",
    re.IGNORECASE,
)

FOREIGN_EVENT_RE = re.compile(
    r"(?<!\w)(?:indonesia|jakarta|africa|african|spain|nepal|india|bangkok|thai capital|"
    r"thailand|california|texas|florida|australia|wagga|oman|romania|bucharest|ghana|"
    r"amazon|borneo|philippines|alaska|japan|europe|uk|britain|london|paris|new york|"
    r"antarctic|antarctica|united states|u\.s\.|china-nepal|singapore|guangzhou)(?!\w)",
    re.IGNORECASE,
)

SUBTOPIC_RULES = {
    "CP2": {
        "river": {
            "label": "River (HK Local)",
            "keywords": [
                "drainage services", "dsd", "stormwater", "storage tank", "underground stormwater",
                "drainage tunnel", "sponge city", "river revitalisation", "river revitalization",
                "channelisation", "channelization", "river flooding", "urban flooding",
                "flood resilience", "flood prevention", "flood control", "flood management",
                "flood alert", "flood alerts", "flooding", "flood", "floods", "flash flood",
                "rainstorm", "black rainstorm", "catchment", "surface runoff", "drainage",
                "wading line", "tsui ping river", "kai tak river", "shing mun river",
                "lam tsuen river", "tung chung river", "ping che", "happy valley",
                "tai hang tung", "yuen long bypass", "nullah", "floodplain",
            ],
            "cards": ["c-9", "c-10", "c-12", "e-10", "e-11", "e-12"],
            "hook_template": (
                "Part (a)–(b): Explain how Hong Kong's urbanised river catchments, impermeable surfaces, "
                "and intense rainstorms shorten lag time and raise peak discharge. "
                "Part (c): Evaluate HK DSD hard engineering (drainage tunnels, underground storage tanks, "
                "channelisation) against soft/blue-green measures (sponge city, river revitalisation "
                "e.g. Kai Tak / Tsui Ping River) using land cost, maintenance, and extreme-rainstorm limits."
            ),
        },
        "coast": {
            "label": "Coast (HK Local)",
            "keywords": [
                "coastal hazard", "coastal hazards", "coastal erosion", "coastal enhancement",
                "coastal protection", "coastal development", "coastal management",
                "shoreline management", "eco-shoreline", "shoreline", "storm surge", "storm surges",
                "overtopping waves", "seawall", "sea wall", "wave wall", "flood wall", "floodwall",
                "breakwater", "groyne", "groynes", "revetment", "gabion", "mangrove",
                "mangrove planting", "beach nourishment", "longshore drift", "tidal flooding",
                "coastal low-lying", "tai o", "tseung kwan o", "heng fa chuen", "lei yue mun",
                "tung chung", "shui hau", "cheung chau", "managed retreat",
            ],
            "cards": ["c-13", "c-14", "c-15", "c-16", "e-13", "e-15", "e-16"],
            "hook_template": (
                "Part (a)–(b): Explain how destructive typhoon waves, storm surges, or longshore drift "
                "threaten Hong Kong's low-lying coasts (e.g. Tai O, Tseung Kwan O, Lei Yue Mun, Heng Fa Chuen). "
                "Part (c): Weigh hard coastal defences (seawalls, wave/flood walls, breakwaters, groynes) "
                "against soft/nature-based measures (eco-shorelines, mangrove planting, beach nourishment, "
                "CEDD's 4-tier shoreline strategy)."
            ),
        },
    },
    "CP3": {
        "iron_steel": {
            "label": "Iron & Steel",
            "keywords": [
                "iron and steel", "green steel", "electric arc furnace", "steel plant", "steel mill",
                "steelmaking", "steelmaker", "steel industry", "blast furnace", "iron ore",
                "baowu", "baosteel", "ansteel", "shougang", "direct reduced iron", "dri", "hbi",
                "scrap steel", "coking coal", "steel decarbonisation", "steel decarbonization",
                "low-carbon steel", "low-carbon iron", "metallurgical", "steel capacity", "excess capacity",
            ],
            "cards": ["c-17", "c-18", "c-21", "e-20", "e-21", "e-22", "e-23"],
            "hook_template": (
                "Part (a)–(b): Account for the changing location of iron and steel production "
                "(raw-material/coal pull → deep-water coastal ports for imported iron ore → "
                "cleaner production / EAF scrap recycling). "
                "Part (c): Evaluate whether coastal relocation, mill consolidation, and green steel "
                "upgrading effectively balance competitiveness, capital cost, and decarbonisation."
            ),
        },
        "it_industry": {
            "label": "IT Industry",
            "keywords": [
                "silicon valley", "semiconductor", "semiconductors", "chipmaking", "chipmaker",
                "chip fab", "wafer fab", "foundry", "tsmc", "microelectronics", "it industry",
                "information technology", "high-tech cluster", "tech hub", "tech cluster",
                "r&d hub", "r&d centre", "r&d center", "san tin technopole", "innopark",
                "science park", "cyberport", "ai hub", "ai cluster", "data centre", "data center",
                "software hub", "innovation quarter", "ai alley", "research park",
                "footloose", "agglomeration", "spatial division of labour", "multi-point production",
                "offshoring", "reshoring", "nearshoring", "supply chain shift",
                "re-industrialisation", "reindustrialisation", "deindustrialisation", "deindustrialization",
            ],
            "cards": ["c-19", "c-20", "c-22", "c-23", "c-24", "e-17", "e-18", "e-24"],
            "hook_template": (
                "Part (a)–(b): Explain the locational pull factors of the IT / high-tech industry "
                "(university R&D, skilled talent, venture capital, agglomeration economies) and why TNCs "
                "adopt multi-point production or decentralise from congested hubs. "
                "Part (c): Evaluate whether high-tech upgrading, R&D clusters, and worker retraining "
                "offset rising land/wage diseconomies and job polarisation."
            ),
        },
    },
}

EXPLICIT_COAST_TERMS = {
    "shoreline", "eco-shoreline", "shoreline management", "coastal hazard", "coastal hazards",
    "coastal erosion", "coastal enhancement", "coastal protection", "coastal development",
    "coastal management", "seawall", "sea wall", "wave wall", "flood wall", "floodwall",
    "breakwater", "groyne", "groynes", "storm surge", "storm surges", "overtopping waves",
    "mangrove", "mangrove planting", "beach nourishment", "longshore drift", "tidal flooding",
    "coastal low-lying", "tai o", "tseung kwan o", "heng fa chuen", "lei yue mun",
    "shui hau", "cheung chau", "managed retreat",
}

GENERIC_RIVER_TERMS = {"flood", "floods", "flooding"}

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
        "label": "River & Coastal Environments (HK Local Cases)",
        "hk_only": True,
        "keywords": list(
            dict.fromkeys(
                SUBTOPIC_RULES["CP2"]["river"]["keywords"]
                + SUBTOPIC_RULES["CP2"]["coast"]["keywords"]
            )
        ),
        "cards": ["c-9", "c-12", "c-15", "e-11", "e-12", "e-16"],
        "hook_template": (
            "Part (a)–(b): Explain how Hong Kong's urban runoff or typhoon storm-surge / wave processes "
            "elevate local flood or coastal hazard risk. "
            "Part (c): Weigh HK hard engineering (drainage tunnels, storage tanks, seawalls) against "
            "soft/nature-based measures (sponge city, river revitalisation, eco-shorelines, CEDD 4-tier strategy)."
        ),
    },
    "CP3": {
        "label": "Changing Industrial Location (Iron & Steel / IT Industry)",
        "keywords": list(
            dict.fromkeys(
                SUBTOPIC_RULES["CP3"]["iron_steel"]["keywords"]
                + SUBTOPIC_RULES["CP3"]["it_industry"]["keywords"]
            )
        ),
        "cards": ["c-19", "c-21", "c-22", "e-17", "e-21", "e-23"],
        "hook_template": (
            "Part (a)–(b): Explain the locational shift in Iron & Steel (coal/raw-material → coastal ports / "
            "cleaner EAF production) or IT Industry (R&D/agglomeration → multi-point production / decentralisation). "
            "Part (c): Evaluate whether green steel upgrading or high-tech cluster policies balance "
            "competitiveness, capital/living costs, and sustainability."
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
            "housing estate", "new town", "san tin technopole",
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
            "net zero", "sea level rise", "sea-level rise", "sea level", "rising seas", "coastal cities",
            "permafrost", "albedo", "arctic sea ice", "glacier", "coral bleaching", "extreme heat",
            "very hot", "hong kong observatory", "renewable energy", "solar power", "wind power",
            "nuclear power", "carbon pricing", "cbam", "carbon capture", "paris agreement",
            "cop29", "cop30", "cop31", "climate adaptation", "climate action plan 2050",
            "methane", "heatwave", "el nino", "la nina", "decarbonisation",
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
    cp: [(kw, re.compile(r"(?<!\w)" + re.escape(kw) + r"(?!\w)", re.IGNORECASE)) for kw in cfg["keywords"]]
    for cp, cfg in CP_RULES.items()
}

SUBTOPIC_PATTERNS = {
    cp: {
        sub: [(kw, re.compile(r"(?<!\w)" + re.escape(kw) + r"(?!\w)", re.IGNORECASE)) for kw in subcfg["keywords"]]
        for sub, subcfg in submap.items()
    }
    for cp, submap in SUBTOPIC_RULES.items()
}

MEASURE_RE = re.compile(
    r"\b(scheme|strategy|policy|measure|programme|program|retrofit|barrier|storage tank|"
    r"restoration|conservation|ban|carbon tax|carbon pricing|subsidy|initiative|technology|"
    r"early warning|zoning|revitalisation|revitalization|redevelopment|rehabilitation|"
    r"diversion|renewable|target|precinct|technopole|shelterbelt|sand dam|drip irrigation|"
    r"guideline|eco-shoreline|drainage tunnel|flood wall|floodwall)\b",
    re.IGNORECASE,
)

DATA_SIGNALS_RE = re.compile(
    r"(\b\d+(?:\.\d+)?\s?(?:%|percent|billion|million|hectares|ha\b|km2|km²|mm\b|°c|mw\b|gw\b|tonnes|tons|hk\$|us\$|\$|magnitude\s?\d))",
    re.IGNORECASE,
)

TITLE_STOPWORDS = {
    "the", "and", "for", "with", "from", "that", "this", "into", "over",
    "under", "amid", "says", "hong", "kong",
}


def strip_html(text):
    text = html.unescape(text or "")
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\s+", " ", text).strip()
    return text


def strip_gnews_publisher(title):
    return re.sub(r"\s+[-–—|]\s+[^-–—|]+$", "", (title or "").strip()).strip()


def get_clean_text(title, summary):
    clean_title = strip_gnews_publisher(title)
    norm_title = re.sub(r"\W+", "", clean_title).lower()
    norm_sum = re.sub(r"\W+", "", summary or "").lower()
    if norm_sum and norm_title and norm_sum.startswith(norm_title[:32]):
        return clean_title
    return f"{clean_title} {summary or ''}".strip()


def is_official_hk_source(item):
    if item.get("source") == "HKSAR Gov Press Releases":
        return True
    hay = f"{item.get('url', '')} {item.get('title', '')}"
    return bool(OFFICIAL_HK_SOURCE_RE.search(hay))


def is_hk_local(item):
    clean_title = strip_gnews_publisher(item.get("title", ""))
    if FOREIGN_EVENT_RE.search(clean_title):
        return False
    if is_official_hk_source(item):
        return True
    clean_text = get_clean_text(item.get("title", ""), item.get("summary", ""))
    return bool(HK_LOCAL_RE.search(clean_text))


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
    delays = (6, 15)
    for attempt in range(len(delays) + 1):
        req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=timeout) as resp:
                return resp.read()
        except urllib.error.HTTPError as e:
            if e.code in (429, 503) and attempt < len(delays):
                time.sleep(delays[attempt])
                continue
            raise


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
                    "default_subtopic": feed.get("default_subtopic"),
                    "hk_only_feed": feed.get("hk_only_feed", False),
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
                    "default_subtopic": feed.get("default_subtopic"),
                    "hk_only_feed": feed.get("hk_only_feed", False),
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
            "default_subtopic": None, "hk_only_feed": False,
            "require_geo_match": False,
        })
    return items


def resolve_subtopic(primary_cp, clean_text, default_subtopic=None):
    if primary_cp not in SUBTOPIC_PATTERNS:
        return None, None
    hits_by_sub = {
        sub: [kw for kw, pat in pats if pat.search(clean_text)]
        for sub, pats in SUBTOPIC_PATTERNS[primary_cp].items()
    }
    if primary_cp == "CP2":
        river_hits = hits_by_sub["river"]
        coast_hits = hits_by_sub["coast"]
        explicit_coast = [kw for kw in coast_hits if kw in EXPLICIT_COAST_TERMS]
        non_generic_river = [kw for kw in river_hits if kw not in GENERIC_RIVER_TERMS]
        if explicit_coast and (len(coast_hits) >= len(river_hits) or not non_generic_river):
            chosen = "coast"
        elif len(coast_hits) > len(river_hits):
            chosen = "coast"
        elif len(river_hits) > len(coast_hits):
            chosen = "river"
        else:
            chosen = default_subtopic if default_subtopic in ("river", "coast") else "river"
    elif primary_cp == "CP3":
        steel_n = len(hits_by_sub["iron_steel"])
        it_n = len(hits_by_sub["it_industry"])
        if steel_n > it_n:
            chosen = "iron_steel"
        elif it_n > steel_n:
            chosen = "it_industry"
        else:
            chosen = default_subtopic if default_subtopic in ("iron_steel", "it_industry") else "iron_steel"
    else:
        return None, None

    return chosen, SUBTOPIC_RULES[primary_cp][chosen]["label"]


def classify_and_score(item):
    raw_blob = f"{item['title']} {item.get('summary', '')}"
    if NOISE_RE.search(raw_blob):
        return None

    hk_local = is_hk_local(item)
    if item.get("hk_only_feed") and not hk_local:
        return None

    clean_text = get_clean_text(item["title"], item.get("summary", ""))

    cp_scores = {}
    matched_kws = {}
    for cp, patterns in CP_PATTERNS.items():
        hits = [kw for kw, pat in patterns if pat.search(clean_text)]
        if hits:
            cp_scores[cp] = len(hits)
            matched_kws[cp] = hits

    # Strict CP2 Hong Kong local-only guard
    if not hk_local:
        cp_scores.pop("CP2", None)
        matched_kws.pop("CP2", None)

    if not cp_scores:
        if item.get("require_geo_match", True):
            return None
        fallback_cp = item.get("default_cp") or "CP7"
        if fallback_cp == "CP2" and not hk_local:
            fallback_cp = "CP7"
        primary_cp = fallback_cp
        cp_list = [primary_cp]
        top_hits = []
    else:
        sorted_cps = sorted(cp_scores.items(), key=lambda x: (-x[1], x[0]))
        top_score = sorted_cps[0][1]
        tied = [c for c, sc in sorted_cps if sc == top_score]
        if item.get("default_cp") in tied:
            primary_cp = item["default_cp"]
        else:
            primary_cp = sorted_cps[0][0]
        cp_list = [primary_cp] + [c for c, _ in sorted_cps if c != primary_cp][:1]
        top_hits = matched_kws[primary_cp][:4]

    subtopic, subtopic_label = resolve_subtopic(primary_cp, clean_text, item.get("default_subtopic"))

    if subtopic and primary_cp in SUBTOPIC_RULES:
        sub_cfg = SUBTOPIC_RULES[primary_cp][subtopic]
        related_cards = sub_cfg["cards"]
        exam_hook = sub_cfg["hook_template"]
    else:
        related_cards = CP_RULES[primary_cp]["cards"]
        exam_hook = CP_RULES[primary_cp]["hook_template"]

    has_data = bool(DATA_SIGNALS_RE.search(clean_text))
    has_measure = bool(MEASURE_RE.search(clean_text))

    raw_score = 2
    if cp_scores.get(primary_cp, 0) >= 2:
        raw_score += 1
    if hk_local and primary_cp in ("CP2", "CP4", "CP7"):
        raw_score += 1
    if has_data:
        raw_score += 1
    if has_measure:
        raw_score += 1
    score = max(2, min(5, raw_score))

    uid_seed = f"{item['title'].lower()}|{primary_cp}|{subtopic or ''}"
    uid = hashlib.sha1(uid_seed.encode("utf-8")).hexdigest()[:12]
    signals = []
    if hk_local:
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
        "summary": item.get("summary") or "Click through to inspect the full official release, figures, and maps.",
        "published": item["published"],
        "source": item["source"],
        "region": "hk_gov" if hk_local else "global",
        "cp": primary_cp,
        "cps": cp_list,
        "subtopic": subtopic,
        "subtopicLabel": subtopic_label,
        "score": score,
        "signals": signals,
        "keywords": top_hits,
        "relatedCards": related_cards,
        "examHook": exam_hook,
        "aiEnriched": False,
        "aiAngle": None,
    }


def title_tokens(title, source=""):
    base = title if source in ("USGS Significant Earthquakes", "Smithsonian GVP Volcanoes") else strip_gnews_publisher(title)
    words = re.findall(r"[a-z0-9]{3,}", (base or "").lower())
    normalized = [re.sub(r"is(ation|ing)\b", r"iz\1", w) for w in words]
    return {w for w in normalized if w not in TITLE_STOPWORDS}


def dedupe_similar(items):
    ordered = sorted(
        items,
        key=lambda x: (
            1 if is_official_hk_source(x) else 0,
            x.get("score", 0),
            x.get("published", ""),
        ),
        reverse=True,
    )
    kept = []
    kept_tokens = []
    for it in ordered:
        toks = title_tokens(it.get("title", ""), it.get("source", ""))
        if not toks:
            kept.append(it)
            kept_tokens.append(toks)
            continue
        is_dup = False
        for prev in kept_tokens:
            if not prev:
                continue
            inter = len(toks & prev)
            union = len(toks | prev)
            if union and (inter / union) >= 0.45:
                is_dup = True
                break
        if not is_dup:
            kept.append(it)
            kept_tokens.append(toks)
    return kept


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
        sub_line = f"Sub-topic: {it['subtopicLabel']}\n" if it.get("subtopicLabel") else ""
        cp2_note = "Note: CP2 strictly covers Hong Kong local river/coastal cases only.\n" if it["cp"] == "CP2" else ""
        prompt = (
            "You are an expert HKDSE Geography senior examiner. Analyse this news/government update "
            "for Compulsory Parts CP1–CP7 and return STRICT JSON only with keys: "
            '"dbq_q" (1 concise 2-part HKDSE DBQ question: Part a/b mechanism + Part c evaluation), '
            '"merits" (1 crisp sentence on measure strength), '
            '"limits" (1 crisp sentence on limitation/trade-off), '
            '"condition" (1 crisp sentence on MDC/LDC/HK condition for success).\n\n'
            f"Module: {it['cp']} ({CP_RULES[it['cp']]['label']})\n"
            f"{sub_line}"
            f"{cp2_note}"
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


def format_digest_items(items):
    lines = []
    if not items:
        lines.append("*No items matched in the current rolling window.*")
        lines.append("")
        return lines
    for idx, it in enumerate(items, 1):
        stars = "★" * it["score"] + "☆" * (5 - it["score"])
        sub = f" · {it['subtopicLabel']}" if it.get("subtopicLabel") else ""
        lines.append(f"### {idx}. [{it['cp']}{sub}] {it['title']} ({stars})")
        lines.append(f"- **Source & Date:** {it['source']} · {it['published']} · [Read Original]({it['url']})")
        lines.append(f"- **Summary:** {it['summary']}")
        if it.get("aiEnriched") and it.get("aiAngle"):
            a = it["aiAngle"]
            lines.append(f"- **AI DBQ Hook:** {a['dbq_q']}")
            lines.append(f"- **6-Lens Snapshot:** **Merits:** {a['merits']} | **Limits:** {a['limits']} | **Condition:** {a['condition']}")
        else:
            lines.append(f"- **Exam Angle:** {it['examHook']}")
        lines.append("")
    return lines


def write_weekly_digest(issues):
    iso_year, iso_week, _ = NOW_HKT.isocalendar()
    week_tag = f"{iso_year}-W{iso_week:02d}"

    def sort_key(x):
        return (x.get("score", 0), x.get("published", ""))

    cp2_river = sorted([i for i in issues if i["cp"] == "CP2" and i.get("subtopic") == "river"], key=sort_key, reverse=True)[:4]
    cp2_coast = sorted([i for i in issues if i["cp"] == "CP2" and i.get("subtopic") == "coast"], key=sort_key, reverse=True)[:4]
    hk_other = sorted([i for i in issues if i["region"] == "hk_gov" and i["cp"] != "CP2"], key=sort_key, reverse=True)[:6]

    cp3_steel = sorted([i for i in issues if i["cp"] == "CP3" and i.get("subtopic") == "iron_steel"], key=sort_key, reverse=True)[:4]
    cp3_it = sorted([i for i in issues if i["cp"] == "CP3" and i.get("subtopic") == "it_industry"], key=sort_key, reverse=True)[:4]
    global_other = sorted(
        [i for i in issues if i["region"] == "global" and i["cp"] in ("CP1", "CP5", "CP6", "CP7")],
        key=sort_key,
        reverse=True,
    )[:10]

    lines = [
        f"# HKDSE Geography Issue Scout Digest — {week_tag}",
        f"*Auto-generated on {NOW_HKT.strftime('%Y-%m-%d %H:%M HKT')} by the CP1–CP7 Daily Issue Scanner.*",
        "",
        "> **How to use:** Scan the 4–5★ cases below for DBQ data stimuli (HK Local CP2 River/Coast, CP4, CP7) and global evaluation measures (CP3 Iron & Steel / IT Industry, CP1, CP5, CP6, CP7).",
        "",
        "## 1. Hong Kong Local & Technical Radar (CP2 River & Coast, CP4, CP7)",
        "",
        "### 1A. CP2 River & Drainage (Hong Kong Local Only)",
        "",
    ]
    lines.extend(format_digest_items(cp2_river))
    lines.append("### 1B. CP2 Coast & Shoreline (Hong Kong Local Only)")
    lines.append("")
    lines.extend(format_digest_items(cp2_coast))
    lines.append("### 1C. CP4 Urban & CP7 Climate (Hong Kong Local)")
    lines.append("")
    lines.extend(format_digest_items(hk_other))

    lines.append("## 2. Global Issues & New Solutions Radar (CP3 Iron & Steel / IT Industry, CP1, CP5, CP6, CP7)")
    lines.append("")
    lines.append("### 2A. CP3 Iron & Steel Industry")
    lines.append("")
    lines.extend(format_digest_items(cp3_steel))
    lines.append("### 2B. CP3 IT Industry & High-Tech Clusters")
    lines.append("")
    lines.extend(format_digest_items(cp3_it))
    lines.append("### 2C. Global Hazards, Farming, Rainforests & Climate (CP1, CP5, CP6, CP7)")
    lines.append("")
    lines.extend(format_digest_items(global_other))

    md = "\n".join(lines)
    with open(os.path.join(DIGEST_DIR, f"{week_tag}.md"), "w", encoding="utf-8") as f:
        f.write(md)
    with open(os.path.join(DIGEST_DIR, "LATEST_WEEKLY_DIGEST.md"), "w", encoding="utf-8") as f:
        f.write(md)
    print(f"Wrote digests/{week_tag}.md & digests/LATEST_WEEKLY_DIGEST.md")


def balance_split_cp(items, sub_a, sub_b):
    a_list = sorted([x for x in items if x.get("subtopic") == sub_a], key=lambda x: (x.get("score", 0), x.get("published", "")), reverse=True)
    b_list = sorted([x for x in items if x.get("subtopic") == sub_b], key=lambda x: (x.get("score", 0), x.get("published", "")), reverse=True)
    a_cap = 6
    b_cap = 6
    if len(b_list) < 4:
        a_cap = min(8, 12 - len(b_list))
    if len(a_list) < 4:
        b_cap = min(8, 12 - len(a_list))
    return a_list[:a_cap] + b_list[:b_cap]


def main():
    cutoff_90 = (NOW_HKT - datetime.timedelta(days=90)).strftime("%Y-%m-%d")
    cutoff_365 = (NOW_HKT - datetime.timedelta(days=365)).strftime("%Y-%m-%d")

    existing = {}
    if os.path.exists(ISSUES_JSON):
        try:
            with open(ISSUES_JSON, encoding="utf-8") as f:
                old = json.load(f)
            for it in old.get("issues", []):
                if NOISE_RE.search(f"{it.get('title', '')} {it.get('summary', '')}"):
                    continue
                hk_ok = is_hk_local(it)
                it["region"] = "hk_gov" if hk_ok else "global"
                if not hk_ok and it.get("signals"):
                    it["signals"] = [s for s in it["signals"] if s != "HK Gov / Technical Data"]
                if it.get("cp") == "CP2":
                    if it.get("region") != "hk_gov" or not hk_ok:
                        continue
                    if it.get("subtopic") not in ("river", "coast"):
                        continue
                if it.get("cp") == "CP3":
                    sub = it.get("subtopic")
                    if sub not in ("iron_steel", "it_industry"):
                        continue
                    clean_text = get_clean_text(it.get("title", ""), it.get("summary", ""))
                    if not any(pat.search(clean_text) for _, pat in SUBTOPIC_PATTERNS["CP3"][sub]):
                        continue
                if not hk_ok and "CP2" in (it.get("cps") or []):
                    it["cps"] = [c for c in it["cps"] if c != "CP2"] or [it["cp"]]
                existing[it["id"]] = it
        except Exception as e:
            print("Could not load existing issues.json:", e)

    new_count = 0
    feed_status = []

    for feed in FEEDS:
        try:
            if "news.google.com" in feed["url"]:
                time.sleep(2.5)
            raw = fetch_url(feed["url"])
            parsed = parse_usgs_json(raw, feed) if feed["kind"] == "usgs_json" else parse_rss_or_atom(raw, feed)
            candidates = []
            for raw_item in parsed:
                scored = classify_and_score(raw_item)
                if not scored:
                    continue
                item_cutoff = cutoff_365 if scored["cp"] == "CP2" else cutoff_90
                if scored.get("published", "2026-01-01") < item_cutoff:
                    continue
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

    # Balance rolling windows: 365-day window for HK-local CP2 (seasonal wet/typhoon cases), 90-day for others
    by_cp = {f"CP{i}": [] for i in range(1, 8)}
    for it in existing.values():
        cp = it.get("cp")
        if cp not in by_cp:
            continue
        cutoff = cutoff_365 if cp == "CP2" else cutoff_90
        if it.get("published", "2026-01-01") >= cutoff:
            by_cp[cp].append(it)

    balanced = []
    for cp, lst in by_cp.items():
        deduped = dedupe_similar(lst)
        if cp == "CP2":
            balanced.extend(balance_split_cp(deduped, "river", "coast"))
        elif cp == "CP3":
            balanced.extend(balance_split_cp(deduped, "iron_steel", "it_industry"))
        else:
            deduped.sort(key=lambda x: (x.get("score", 0), x.get("published", "")), reverse=True)
            balanced.extend(deduped[:12])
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
