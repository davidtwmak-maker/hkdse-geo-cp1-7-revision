#!/usr/bin/env python3
"""
Idempotently restores all 39 stripped Google Drive EP1 geological photos & regional map pairs,
adds curated CC/Public Domain "Identify from Photo" images across CP1–CP7, EP1, and EP2 notes,
recomputes accurate figure counts in notes/modules/*.json, notes/index.json, and notes/README.md,
and builds the HKDSE Photo Identification bank in notes/photo-id.json.
"""
from __future__ import annotations

import html as html_lib
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "notes"
MODULES_DIR = NOTES_DIR / "modules"
CREDITS_PATH = NOTES_DIR / "assets" / "photo_credits.json"


def load_credits() -> dict:
    if CREDITS_PATH.exists():
        return json.loads(CREDITS_PATH.read_text(encoding="utf-8"))
    return {}


def credit_label(credits: dict, asset_rel: str, fallback: str) -> str:
    key = asset_rel.replace("notes/assets/", "")
    info = credits.get(key)
    if info:
        author = (info.get("author") or "Wikimedia Commons").strip()
        lic = (info.get("license") or "").strip()
        return f"{author} ({lic})" if lic else author
    return fallback


def fig_html(kind: str, src: str, caption: str, credit: str) -> str:
    k_label = "Map" if kind == "map" else "Photo" if kind == "photo" else "Diagram"
    c_esc = html_lib.escape(caption, quote=True)
    cr_esc = html_lib.escape(credit, quote=True)
    s_esc = html_lib.escape(src, quote=True)
    return (
        f'<figure class="note-figure" data-fig-kind="{kind}">'
        f'<img src="{s_esc}" alt="{c_esc}" loading="lazy" class="note-zoom-img" '
        f'data-caption="{c_esc}" data-credit="{cr_esc}" data-kind="{k_label}" />'
        f'<figcaption><span class="fig-badge fig-badge-{kind}">{k_label}</span> {c_esc}'
        f' <span class="fig-credit">({cr_esc})</span></figcaption></figure>'
    )


def restore_ep1_geol_features(note: dict, credits: dict) -> dict:
    """Replace all 39 stripped <p>!...</p> placeholders + add companion EP1 assets idempotently."""
    h = note["html"]

    # Always restore clean placeholder -> figure markup if any stripped <p>!...</p> remains
    single_map = [
        ("!Lai Chi Chong — minor fold in sedimentary rock", "photo", "notes/assets/ep1/hk-geol-proc-p01-1.jpg",
         "Lai Chi Chong (Sai Kung / Tolo Channel): minor fold buckled in layered sedimentary rocks by compressional stress.", "EP1 Field Photo Sheet"),
        ("!Folded strata cross-section with stress directions", "diagram", "notes/assets/ep1/hk-geol-proc-p01-3.png",
         "HK structural geology map & fault/foliation legend highlighting major NE–SW faults (San Tin, Sha Tau Kok, Tiu Tang Lung).", "HK CEDD / EP1 Notes"),
        ("!Hong Kong major NE–SW fault lines", "map", "notes/assets/ep1/hk-geol-proc-p01-2.jpg",
         "Satellite relief map overlaid with Hong Kong's systematic NE–SW major fault zones.", "EP1 Field Photo Sheet"),
        ("!Shing Mun Valley and Shing Mun River", "photo", "notes/assets/ep1/hk-geol-proc-p02-1.jpg",
         "Shing Mun Valley and River (Sha Tin): linear fault-guided valley carved along crushed rock before urban development.", "EP1 Field Photo Sheet"),
        ("!Mafic dyke within parental granite", "photo", "notes/assets/ep1/hk-geol-proc-p03-1.jpg",
         "Intrusive dark fine-grained mafic dyke cutting across pale coarse-grained Hong Kong granite host rock.", "EP1 Field Photo Sheet"),
        ("!Basaltic dyke within parental tuff", "photo", "notes/assets/ep1/hk-geol-proc-p03-2.jpg",
         "Basaltic dyke intruding layered volcanic tuff host rock along a vertical fracture plane.", "EP1 Field Photo Sheet"),
        ("!Granite exposed as a batholith", "photo", "notes/assets/ep1/hk-geol-proc-p03-3.jpg",
         "Lion Rock exposed granite batholith: overburden stripped by denudation, revealing coarse-grained intrusive granite.", "EP1 Field Photo Sheet"),
        ("!Sharp Peak — extinct volcanic cone", "photo", "notes/assets/ep1/hk-geol-proc-p04-1.jpg",
         "Sharp Peak (Nam She Tsim, Sai Kung): sharp pyramidal volcanic peak sculpted from erosion-resistant tuff.", "EP1 Field Photo Sheet"),
        ("!Tai Mo Shan — high-altitude upland", "photo", "notes/assets/ep1/hk-geol-proc-p04-2.jpg",
         "Tai Mo Shan (957 m, HK's highest peak): resistant compact volcanic tuff upland with broad summit ridge.", "EP1 Field Photo Sheet"),
        ("!High Island — hexagonal columnar joints in tuff", "photo", "notes/assets/ep1/hk-geol-proc-p04-3.jpg",
         "High Island Reservoir: vertical polygonal (~120°) hexagonal cooling-contraction joints in acidic rhyolitic tuff.", "EP1 Field Photo Sheet"),
        ("!Po Toi Island / Cheung Chau — sheeting joints", "photo", "notes/assets/ep1/hk-geol-proc-p05-1.jpg",
         "Po Toi / Cheung Chau granite coast: surface-parallel sheeting joints formed by pressure release (unloading) after erosion.", "EP1 Field Photo Sheet"),
        ("!Buddha Hand Rock, Po Toi Island", "photo", "notes/assets/ep1/hk-geol-proc-p05-2.jpg",
         "Buddha's Hand Rock (Po Toi Island): sheeting by pressure release (unloading) forming curved surface-parallel granite slabs.", "EP1 Field Photo Sheet"),
        ("!Bread Rock of a granitic boulder, Castle Peak", "photo", "notes/assets/ep1/hk-geol-proc-p05-3.jpg",
         "'Bread Rock' granitic boulder (Castle Peak): angular block disintegration along parallel sets of granite joints.", "EP1 Field Photo Sheet"),
        ("!Sharp Island — Pineapple Bun Rock", "photo", "notes/assets/ep1/hk-geol-proc-p06-1.jpg",
         "Pineapple Bun Rock (Kiu Tsui Chau / Sharp Island): thermal expansion & contraction flaking on volcanic tuff.", "EP1 Field Photo Sheet"),
        ("!Deep weathering profile", "photo", "notes/assets/ep1/hk-geol-proc-p06-2.png",
         "Deep chemical weathering profile in Hong Kong: thick reddish-orange oxidized regolith (saprolite) over dark fresh bedrock.", "EP1 Field Photo Sheet"),
        ("!Rhino Rock", "photo", "notes/assets/ep1/hk-geol-proc-p07-1.jpg",
         "Rhino Rock coastal granite tor showing both spheroidal boulder rounding and honeycombed salt-crystallisation cavities.", "EP1 Field Photo Sheet"),
        ("!Castle Peak / Tai Lam — gully and badland", "photo", "notes/assets/ep1/hk-geol-proc-p07-2.jpg",
         "Castle Peak / Tai Lam badlands: dense V-shaped gullies carved into loose deeply weathered granite regolith after vegetation loss.", "EP1 Field Photo Sheet"),
        ("!Tor at Shek O hillslope", "photo", "notes/assets/ep1/hk-geol-proc-p08-1.jpg",
         "Shek O coastal granite hillslope studded with exhumed corestones and granite tors.", "EP1 Field Photo Sheet"),
        ("!Scar and scree below a slope", "photo", "notes/assets/ep1/hk-geol-proc-p08-2.jpg",
         "Hillside landslide scars (bare stripped slide tracks upslope) and scree/debris accumulation downslope after intense rain.", "EP1 Field Photo Sheet"),
        ("!Strata and bedding planes in sedimentary rock", "photo", "notes/assets/ep1/hk-geol-proc-p09-1.jpg",
         "Tilted stratified sedimentary rock beds showing prominent bedding planes along the coastal cliff face.", "EP1 Field Photo Sheet"),
        ("!Long Lok Shui, Tung Ping Chau — chert interbed", "photo", "notes/assets/ep1/hk-geol-proc-p09-2.jpg",
         "Long Lok Shui (Tung Ping Chau): hard resistant thin chert interbed protruding above softer eroded siltstone beds.", "EP1 Field Photo Sheet"),
        ("!Lai Chi Chong — tuffaceous sandstone", "photo", "notes/assets/ep1/hk-geol-proc-p10-1.jpg",
         "Lai Chi Chong: thinly bedded multi-coloured tuffaceous sandstone deposited by alternating sedimentation and volcanic ashfall.", "EP1 Field Photo Sheet"),
        ("!Devil Fist, Bluff Head", "photo", "notes/assets/ep1/hk-geol-proc-p10-2.jpg",
         "Devil's Fist (Bluff Head, NE NT): near-vertical folded Devonian sandstone beds etched along vertical bedding planes.", "EP1 Field Photo Sheet"),
        ("!Hong Kong geological map, 1:100000", "map", "notes/assets/ep1/hk-geol-reg-p01-1.jpg",
         "CEDD Geological Map of Hong Kong (1:100,000) showing distribution of volcanic, granitic, sedimentary, and marble units + fault lines.", "HK CEDD Geological Survey"),
    ]

    for placeholder, kind, src, cap, cr in single_map:
        token = f"<p>{placeholder}</p>"
        if token in h:
            h = h.replace(token, fig_html(kind, src, cap, cr))

    # 14 Regional Topo + Geological Map pairs -> cleanly side-by-side in .note-figure-pair
    regions = [
        ("Victoria Harbour Region", "p02"),
        ("Sha Tin Region", "p03"),
        ("Tai Mo Shan Region", "p04"),
        ("Yuen Long Region", "p05"),
        ("Tai Lam Region", "p06"),
        ("Tsing Yi / Eastern Lantau Region", "p07"),
        ("Western Lantau Region", "p08"),
        ("Chi Ma Wan / Cheung Chau / Lamma Island Region", "p09"),
        ("Shek O / Po Toi Island Region", "p10"),
        ("Central Hong Kong Island Region", "p11"),
        ("Tseung Kwan O / Clear Water Bay Region", "p12"),
        ("Sai Kung Region", "p13"),
        ("NE New Territories Region", "p14"),
        ("Tai Po / Fanling / Sheung Shui Region", "p15"),
    ]
    for reg_name, code in regions:
        token = f"<p>!{reg_name} — map !{reg_name} — map 2</p>"
        if token in h:
            f1 = fig_html(
                "map",
                f"notes/assets/ep1/hk-geol-reg-{code}-1.jpg",
                f"{reg_name} — Topographic map (contours, drainage & urban settlement pattern).",
                "HK LandsD / EP1.9 Sheet",
            )
            f2 = fig_html(
                "map",
                f"notes/assets/ep1/hk-geol-reg-{code}-2.jpg",
                f"{reg_name} — CEDD Geological map (rock units, superficial fill & fault lines).",
                "HK CEDD / EP1.9 Sheet",
            )
            h = h.replace(token, f'<div class="note-figure-pair">{f1}{f2}</div>')

    # Add companion EP1 assets once (guarded by exact src check for strict idempotency)
    if "hk-geol-proc-p02-2.jpg" not in h:
        anchor = "so the valley is thin, steep-sided and follows the fault exactly.</em></p>"
        if anchor in h:
            bonus = fig_html(
                "photo",
                "notes/assets/ep1/hk-geol-proc-p02-2.jpg",
                "Faulted rock outcrop along a hillside fault zone: displaced strata and fractured rock create zones of structural weakness.",
                "EP1 Field Photo Sheet",
            )
            h = h.replace(anchor, anchor + bonus, 1)

    if "photo-hk-honeycomb-weathering.jpg" not in h:
        anchor = "and leaves the corestone standing.</em></p>"
        if anchor in h:
            bonus = fig_html(
                "photo",
                "notes/assets/ep1/photo-hk-honeycomb-weathering.jpg",
                "Close-up of honeycombed (pitted) coastal rock formed by salt crystallisation — Exam Trap: salt crystallisation = PROCESS; honeycomb = FORM.",
                credit_label(credits, "notes/assets/ep1/photo-hk-honeycomb-weathering.jpg", "Wikimedia Commons"),
            )
            h = h.replace(anchor, anchor + bonus, 1)

    if "hk-geol-proc-p09-3.png" not in h:
        anchor = "a chert bed within the strata.</em></p>"
        if anchor in h:
            bonus = fig_html(
                "diagram",
                "notes/assets/ep1/hk-geol-proc-p09-3.png",
                "Formation mechanism of Long Lok Shui chert interbed: submarine volcanism enriches silica for siliceous beds within siltstone.",
                "EP1 Teaching Diagram",
            )
            h = h.replace(anchor, anchor + bonus, 1)

    if "hk-geol-proc-p10-3.png" not in h:
        anchor = "weathering and erosion along the folded bedding.</em></p>"
        if anchor in h:
            bonus = fig_html(
                "diagram",
                "notes/assets/ep1/hk-geol-proc-p10-3.png",
                "Six-stage formation sequence of Devil's Fist (Bluff Head): horizontal sandstone → folding → upper erosion → differential bedding erosion → wave-undercut wrist.",
                "EP1 Teaching Diagram",
            )
            h = h.replace(anchor, anchor + bonus, 1)

    # Idempotent text/caption synchronization for already-restored HTML
    h = h.replace(
        "Buddha&#x27;s Hand Rock (Po Toi Island): block disintegration splitting jointed coastal granite into vertical rock slabs.",
        "Buddha&#x27;s Hand Rock (Po Toi Island): sheeting by pressure release (unloading) forming curved surface-parallel granite slabs.",
    )
    h = h.replace(
        "<p><em>Continued block disintegration along those sheeting joints.</em></p>",
        "<p><em>Sheeting by pressure release (unloading): removal of overlying rock lets the granite expand and split into thick, curved surface-parallel slabs along sheeting joints.</em></p>",
    )

    # Guard: ensure zero stripped <p>! placeholders remain
    leftover = re.findall(r"<p>[^<]*![A-Z][^<]*</p>", h)
    assert not leftover, f"Leftover placeholders in ep1-geol-features: {leftover}"
    note["html"] = h
    return note


def enrich_galleries(credits: dict) -> dict[str, dict[str, list[dict]]]:
    """Return mapping of mod_code -> note_id -> list of gallery items to append if absent."""
    def cr(path: str, fb: str = "Wikimedia Commons") -> str:
        return credit_label(credits, path, fb)

    return {
        "EP1": {
            "ep1-overview": [
                {"kind": "map", "src": "notes/assets/ep1/hk-geol-reg-p01-1.jpg", "caption": "Official CEDD 1:100,000 Geological Map of Hong Kong (rock formations, NE–SW faults, cross-sections).", "credit": "HK CEDD Geological Survey"},
            ],
            "ep1-2-1-rock-types": [
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p03-1.jpg", "caption": "Dark fine-grained mafic dyke intruded into pale coarse-grained granite host rock.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p03-2.jpg", "caption": "Basaltic dyke cutting across layered volcanic tuff host rock.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p03-3.jpg", "caption": "Exposed granite batholith outcrop (Lion Rock) uncovered by denudation.", "credit": "EP1 Field Photo Sheet"},
            ],
            "ep1-2-2-sedimentary": [
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p01-1.jpg", "caption": "Minor fold in layered sedimentary rock at Lai Chi Chong, Tolo Channel.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p09-1.jpg", "caption": "Steeply inclined sedimentary strata with distinct bedding planes.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p09-2.jpg", "caption": "Long Lok Shui (Tung Ping Chau): resistant silica-rich chert interbed jutting out from softer siltstone.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "diagram", "src": "notes/assets/ep1/hk-geol-proc-p09-3.png", "caption": "Submarine volcanic silica enrichment forming resistant chert interbeds in marine siltstone.", "credit": "EP1 Teaching Diagram"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p10-1.jpg", "caption": "Thinly bedded multi-coloured tuffaceous sandstone at Lai Chi Chong.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p10-2.jpg", "caption": "Devil's Fist (Bluff Head): vertically tilted sedimentary beds etched by differential weathering and wave erosion.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "diagram", "src": "notes/assets/ep1/hk-geol-proc-p10-3.png", "caption": "Six-stage formation sequence of Devil's Fist at Bluff Head (folding → differential bedding erosion → wave undercutting).", "credit": "EP1 Teaching Diagram"},
            ],
            "ep1-3-3-faults": [
                {"kind": "map", "src": "notes/assets/ep1/hk-geol-proc-p01-2.jpg", "caption": "Major NE–SW fault zones across Hong Kong controlling linear valleys and channels.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "diagram", "src": "notes/assets/ep1/hk-geol-proc-p01-3.png", "caption": "CEDD structural map of HK major fault lines (San Tin, Sha Tau Kok, Tiu Tang Lung Faults).", "credit": "HK CEDD / EP1 Notes"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p02-1.jpg", "caption": "Shing Mun Valley & Shing Mun River following a linear NE–SW fault zone in Sha Tin.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p02-2.jpg", "caption": "Displaced faulted hillside strata along a zone of structural weakness.", "credit": "EP1 Field Photo Sheet"},
            ],
            "ep1-4-1-weathering": [
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p05-1.jpg", "caption": "Sheeting joints parallel to the surface from pressure release in coastal granite (Po Toi / Cheung Chau).", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p05-2.jpg", "caption": "Buddha's Hand Rock (Po Toi Island): sheeting by pressure release in coastal granite.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p05-3.jpg", "caption": "'Bread Rock' granite boulder (Castle Peak) sliced by block disintegration along parallel joints.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p06-1.jpg", "caption": "Pineapple Bun Rock (Sharp Island): thermal expansion/contraction exfoliation in volcanic tuff.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p06-2.png", "caption": "Deep chemical weathering profile: reddish oxidized saprolite/regolith above unweathered dark bedrock.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p07-1.jpg", "caption": "Rhino Rock coastal granite tor with honeycomb pitting from salt crystallisation.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/photo-hk-honeycomb-weathering.jpg", "caption": "Close-up of honeycombed rock pits (form) carved by salt crystallisation (process).", "credit": cr("notes/assets/ep1/photo-hk-honeycomb-weathering.jpg")},
            ],
            "ep1-4-2-erosion": [
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p07-2.jpg", "caption": "Castle Peak / Tai Lam badlands carved by sheetwash → rill → gully erosion on deeply weathered granite.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/photo-hk-po-pin-chau-stack.jpg", "caption": "Po Pin Chau sea stack (Sai Kung) separated by marine wave erosion along volcanic columnar joints.", "credit": cr("notes/assets/ep1/photo-hk-po-pin-chau-stack.jpg")},
            ],
            "ep1-4-3-mass-movement": [
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p08-2.jpg", "caption": "Hillside landslide scars (bare upslope tracks) and debris fans on Hong Kong slopes.", "credit": "EP1 Field Photo Sheet"},
            ],
            "ep1-5-1-granite": [
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p03-3.jpg", "caption": "Lion Rock exposed granite batholith shaped by hydrolysis and denudation.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p05-1.jpg", "caption": "Pressure-release sheeting joints on coastal granite (Po Toi / Cheung Chau).", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p05-3.jpg", "caption": "Castle Peak 'Bread Rock' granite boulder fractured by block disintegration.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p07-1.jpg", "caption": "Rhino Rock granite tor with coastal honeycomb cavities.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p07-2.jpg", "caption": "Castle Peak / Tai Lam severe gully erosion and granite badlands.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p08-1.jpg", "caption": "Exhumed granite corestones and tors along a Shek O hillslope.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/photo-hk-honeycomb-weathering.jpg", "caption": "Honeycomb surface pitting produced by salt crystallisation on exposed coastal granite.", "credit": cr("notes/assets/ep1/photo-hk-honeycomb-weathering.jpg")},
            ],
            "ep1-5-2-volcanic": [
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p04-1.jpg", "caption": "Sharp Peak (Nam She Tsim): steep pyramidal volcanic peak formed on resistant tuff.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p04-2.jpg", "caption": "Tai Mo Shan (957 m): highest upland in Hong Kong formed on durable volcanic tuff.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p04-3.jpg", "caption": "Overhead view of ~120° hexagonal cooling joints in rhyolitic tuff at High Island.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p06-1.jpg", "caption": "Pineapple Bun Rock (Sharp Island): thermal exfoliation on a volcanic tuff boulder.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/photo-hk-po-pin-chau-stack.jpg", "caption": "Po Pin Chau sea stack eroded from hexagonal volcanic tuff headland in Sai Kung.", "credit": cr("notes/assets/ep1/photo-hk-po-pin-chau-stack.jpg")},
            ],
            "ep1-5-3-geopark": [
                {"kind": "photo", "src": "notes/assets/ep1/photo-hk-po-pin-chau-stack.jpg", "caption": "Po Pin Chau sea stack in the Sai Kung Volcanic Rock Region, HK UNESCO Global Geopark.", "credit": cr("notes/assets/ep1/photo-hk-po-pin-chau-stack.jpg")},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p09-2.jpg", "caption": "Long Lok Shui chert interbed at Tung Ping Chau (NE Sedimentary Rock Region).", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p10-1.jpg", "caption": "Lai Chi Chong multi-layered tuffaceous sandstone wave-cut platform.", "credit": "EP1 Field Photo Sheet"},
                {"kind": "photo", "src": "notes/assets/ep1/hk-geol-proc-p10-2.jpg", "caption": "Devil's Fist (Bluff Head): folded vertical sandstone eroded into fingers along bedding planes.", "credit": "EP1 Field Photo Sheet"},
            ],
            "ep1-6-human-landscape": [
                {"kind": "photo", "src": "notes/assets/ep1/photo-hk-coastal-reclamation.jpg", "caption": "Victoria Harbour (Central–Wan Chai) reclamation converting coastal sea into flat urban corridor with vertical seawalls.", "credit": cr("notes/assets/ep1/photo-hk-coastal-reclamation.jpg")},
            ],
        },
        "CP1": {
            "cp1-2-internal-forces": [
                {"kind": "photo", "src": "notes/assets/cp1/photo-fold-mountains-strata.jpg", "caption": "Compressional folding contorting sedimentary limestone strata into steep anticlines and synclines (Lulworth Crumple).", "credit": cr("notes/assets/cp1/photo-fold-mountains-strata.jpg")},
            ],
            "cp1-3-1-convergent": [
                {"kind": "photo", "src": "notes/assets/cp1/photo-fold-mountains-strata.jpg", "caption": "Tightly folded sedimentary strata produced by compressional tectonic convergence.", "credit": cr("notes/assets/cp1/photo-fold-mountains-strata.jpg")},
            ],
            "cp1-3-2-divergent": [
                {"kind": "photo", "src": "notes/assets/cp1/photo-rift-valley-iceland.jpg", "caption": "Þingvellir rift valley along the Mid-Atlantic divergent plate boundary showing stepped normal-fault scarps.", "credit": cr("notes/assets/cp1/photo-rift-valley-iceland.jpg")},
            ],
            "cp1-3-4-hotspot": [
                {"kind": "photo", "src": "notes/assets/cp1/photo-shield-volcano-hawaii.jpg", "caption": "Mauna Loa shield volcano (Hawaii): broad, gentle convex slope built by fluid basaltic hotspot lava.", "credit": cr("notes/assets/cp1/photo-shield-volcano-hawaii.jpg")},
            ],
            "cp1-4-1-volcanoes": [
                {"kind": "photo", "src": "notes/assets/cp1/photo-shield-volcano-hawaii.jpg", "caption": "Contrast shield volcano (Mauna Loa gentle basaltic profile) vs composite cone (Mount Fuji steep andesitic profile).", "credit": cr("notes/assets/cp1/photo-shield-volcano-hawaii.jpg")},
            ],
            "cp1-4-2-earthquakes": [
                {"kind": "photo", "src": "notes/assets/cp1/photo-earthquake-base-isolation.jpg", "caption": "Seismic structural engineering inside Taipei 101: giant tuned mass damper sphere stabilizing skyscraper sway.", "credit": cr("notes/assets/cp1/photo-earthquake-base-isolation.jpg")},
            ],
        },
        "CP2": {
            "cp2-1-4-fluvial-landforms": [
                {"kind": "photo", "src": "notes/assets/cp2/photo-river-v-shaped-valley-waterfall.jpg", "caption": "Upper-course waterfall, steep gorge & V-shaped valley carved by vertical hydraulic action and abrasion.", "credit": cr("notes/assets/cp2/photo-river-v-shaped-valley-waterfall.jpg")},
                {"kind": "photo", "src": "notes/assets/cp2/photo-river-meander-oxbow.jpg", "caption": "Lower-course meander loops, point bars, cut banks, floodplain, and cut-off oxbow lakes.", "credit": cr("notes/assets/cp2/photo-river-meander-oxbow.jpg")},
            ],
            "cp2-2-5-coastal-management": [
                {"kind": "photo", "src": "notes/assets/cp2/photo-wave-cut-notch-platform.jpg", "caption": "Coastal sea cliff undercut by a wave-cut notch above a gently sloping wave-cut platform.", "credit": cr("notes/assets/cp2/photo-wave-cut-notch-platform.jpg")},
                {"kind": "photo", "src": "notes/assets/cp2/photo-hk-dolosse-seawall.jpg", "caption": "Concrete dolos armour seawall at High Island Reservoir East Dam dissipating typhoon wave energy.", "credit": cr("notes/assets/cp2/photo-hk-dolosse-seawall.jpg")},
            ],
            "cp2-hk-coastal-cases": [
                {"kind": "photo", "src": "notes/assets/cp2/photo-hk-dolosse-seawall.jpg", "caption": "High Island Reservoir East Dam dolosse armour seawall protecting Sai Kung coast from destructive swell.", "credit": cr("notes/assets/cp2/photo-hk-dolosse-seawall.jpg")},
                {"kind": "photo", "src": "notes/assets/cp2/photo-shap-sze-heung-2020.jpg", "caption": "Shap Sze Heung coast (2020) before large-scale urban residential & coastal modification.", "credit": "CP2 Field Archive"},
                {"kind": "photo", "src": "notes/assets/cp2/photo-shap-sze-heung-2024.jpg", "caption": "Shap Sze Heung coast (2024) showing rapid coastal development, land-use change & engineered seawall edge.", "credit": "CP2 Field Archive"},
            ],
        },
        "CP3": {
            "cp3-1-3-silicon-valley": [
                {"kind": "photo", "src": "notes/assets/cp3/photo-hk-science-park.jpg", "caption": "Hong Kong Science Park (Sha Tin): landscaped waterfront R&D environment attracting footloose IT & AI firms.", "credit": cr("notes/assets/cp3/photo-hk-science-park.jpg")},
                {"kind": "photo", "src": "notes/assets/cp3/photo-semiconductor-cleanroom.jpg", "caption": "High-precision cleanroom manufacturing requiring skilled R&D talent and dust-controlled environments.", "credit": cr("notes/assets/cp3/photo-semiconductor-cleanroom.jpg")},
            ],
            "cp3-1-5-tncs": [
                {"kind": "photo", "src": "notes/assets/cp3/photo-semiconductor-cleanroom.jpg", "caption": "Capital-intensive high-value fabrication stage in global multi-point IT production networks.", "credit": cr("notes/assets/cp3/photo-semiconductor-cleanroom.jpg")},
            ],
        },
        "CP4": {
            "cp4-4-2-urban-problems": [
                {"kind": "photo", "src": "notes/assets/cp4/photo-hk-central-cbd.jpg", "caption": "Central Business District (Central, HK): extreme skyscraper intensity driven by peak bid-rent accessibility.", "credit": cr("notes/assets/cp4/photo-hk-central-cbd.jpg")},
                {"kind": "photo", "src": "notes/assets/cp4/photo-hk-old-tenements-decay.jpg", "caption": "Ageing inner-city HK tenement buildings (tong lau) facing structural decay and mixed residential-commercial congestion.", "credit": cr("notes/assets/cp4/photo-hk-old-tenements-decay.jpg")},
                {"kind": "photo", "src": "notes/assets/cp4/photo-hk-brownfield-fringe.jpg", "caption": "Urban–rural fringe (Tin Shui Wai, HK): high-rise housing & construction encroaching on coastal wetlands.", "credit": cr("notes/assets/cp4/photo-hk-brownfield-fringe.jpg")},
            ],
            "cp4-4-5-planning": [
                {"kind": "photo", "src": "notes/assets/cp4/photo-hk-brownfield-fringe.jpg", "caption": "Managing urban–rural fringe encroachment and wetland buffer zones in Northwest New Territories.", "credit": cr("notes/assets/cp4/photo-hk-brownfield-fringe.jpg")},
            ],
        },
        "CP5": {
            "cp5-5-2-sahel": [
                {"kind": "photo", "src": "notes/assets/cp5/photo-sahel-contour-stone-bunds.jpg", "caption": "Low-cost Sahel contour stone bunds slowing sheetwash, trapping fertile sediment, and boosting moisture infiltration.", "credit": cr("notes/assets/cp5/photo-sahel-contour-stone-bunds.jpg")},
            ],
            "cp5-5-3-socal": [
                {"kind": "photo", "src": "notes/assets/cp5/furrow.jpg", "caption": "Open furrow surface irrigation in dry farmland — prone to high evaporation loss and secondary salinisation.", "credit": "CP5 Teaching Photo"},
            ],
        },
        "CP6": {
            "cp6-6-2-structure": [
                {"kind": "photo", "src": "notes/assets/cp6/photo-rainforest-epiphytes-lianas.jpg", "caption": "Woody lianas climbing rainforest host trunks to reach canopy sunlight without investing in self-supporting trunks.", "credit": cr("notes/assets/cp6/photo-rainforest-epiphytes-lianas.jpg")},
            ],
            "cp6-6-5-causes": [
                {"kind": "photo", "src": "notes/assets/cp6/photo-slash-and-burn-clearing.jpg", "caption": "Slash-and-burn rainforest clearing burning biomass nutrients and exposing bare oxisol soils to leaching.", "credit": cr("notes/assets/cp6/photo-slash-and-burn-clearing.jpg")},
            ],
            "cp6-6-10-livelihood": [
                {"kind": "photo", "src": "notes/assets/cp6/photo-slash-and-burn-clearing.jpg", "caption": "Shifting cultivation plot cleared by cutting and burning: brief ash fertility before nutrient exhaustion.", "credit": cr("notes/assets/cp6/photo-slash-and-burn-clearing.jpg")},
            ],
        },
        "CP7": {
            "cp7-7-6-human": [
                {"kind": "photo", "src": "notes/assets/cp7/photo-coal-power-plant-emissions.jpg", "caption": "Lamma Power Station (Hong Kong): fossil-fuel combustion releasing CO2 that strengthens radiative forcing.", "credit": cr("notes/assets/cp7/photo-coal-power-plant-emissions.jpg")},
            ],
            "cp7-7-12-uhi": [
                {"kind": "photo", "src": "notes/assets/cp7/photo-green-roof-adaptation.jpg", "caption": "Urban living green roof increasing surface albedo & evapotranspiration to mitigate Urban Heat Island intensity.", "credit": cr("notes/assets/cp7/photo-green-roof-adaptation.jpg")},
            ],
            "cp7-7-21-adaptation": [
                {"kind": "photo", "src": "notes/assets/cp7/photo-green-roof-adaptation.jpg", "caption": "Sponge-city green roof adaptation cutting peak stormwater runoff and cooling building roofs.", "credit": cr("notes/assets/cp7/photo-green-roof-adaptation.jpg")},
                {"kind": "photo", "src": "notes/assets/cp7/photo-hk-tai-o-coastal-flooding.jpg", "caption": "Tai O low-lying stilt settlement in HK requiring seawalls, flood barriers, and warning systems against storm surge.", "credit": cr("notes/assets/cp7/photo-hk-tai-o-coastal-flooding.jpg")},
            ],
            "cp7-7-22-hk-trends": [
                {"kind": "photo", "src": "notes/assets/cp7/photo-hk-tai-o-coastal-flooding.jpg", "caption": "Tai O coastal community (<5 m elevation) vulnerable to sea-level rise and intensifying typhoon surges.", "credit": cr("notes/assets/cp7/photo-hk-tai-o-coastal-flooding.jpg")},
            ],
        },
        "EP2": {
            "ep2-1-insolation-budget": [
                {"kind": "photo", "src": "notes/assets/ep2/photo-stevenson-screen-station.jpg", "caption": "White louvred Stevenson screen shielding air thermometers from direct insolation while letting ambient air circulate.", "credit": cr("notes/assets/ep2/photo-stevenson-screen-station.jpg")},
            ],
            "ep2-3-condensation-rainfall": [
                {"kind": "photo", "src": "notes/assets/ep2/photo-cumulonimbus-anvil.jpg", "caption": "Towering cumulonimbus cloud with flat tropopause anvil driven by vigorous unstable convectional uplift.", "credit": cr("notes/assets/ep2/photo-cumulonimbus-anvil.jpg")},
            ],
            "ep2-8-tropical-cyclones": [
                {"kind": "photo", "src": "notes/assets/ep2/photo-typhoon-mangkhut-satellite.jpg", "caption": "Super Typhoon Mangkhut (Sept 2018) over the Pacific/South China Sea showing calm eye, dense eyewall & anticlockwise spiral rainbands.", "credit": cr("notes/assets/ep2/photo-typhoon-mangkhut-satellite.jpg")},
            ],
            "ep2-9-china-droughts": [
                {"kind": "photo", "src": "notes/assets/ep2/photo-drought-cracked-earth.jpg", "caption": "Severe desiccation cracks in dried soil/reservoir bed under prolonged rainfall deficit & excessive potential evapotranspiration.", "credit": cr("notes/assets/ep2/photo-drought-cracked-earth.jpg")},
            ],
            "ep2-10-china-sandstorms": [
                {"kind": "photo", "src": "notes/assets/ep2/photo-sandstorm-dust-wall.jpg", "caption": "Approaching dense sandstorm/haboob dust wall mobilized by strong dry gusty winds over bare arid ground.", "credit": cr("notes/assets/ep2/photo-sandstorm-dust-wall.jpg")},
                {"kind": "photo", "src": "notes/assets/ep2/photo-straw-checkerboard-shelterbelt.jpg", "caption": "Shelterbelt windbreak tree rows reducing surface wind velocity to prevent wind deflation and trap drifting soil/sand.", "credit": cr("notes/assets/ep2/photo-straw-checkerboard-shelterbelt.jpg")},
            ],
        },
    }


def compute_counts(note: dict) -> dict:
    c = {"diagram": 0, "map": 0, "photo": 0}
    for g in note.get("gallery") or []:
        k = g.get("kind", "diagram")
        if k in c:
            c[k] += 1
    for m in re.finditer(r'class="note-figure"[^>]*data-fig-kind="(diagram|map|photo)"', note.get("html") or ""):
        k = m.group(1)
        c[k] += 1
    return c


def html_to_plain(html_str: str) -> str:
    txt = re.sub(r"<style[\s\S]*?</style>", " ", html_str)
    txt = re.sub(r"<[^>]+>", " ", txt)
    txt = html_lib.unescape(txt)
    return re.sub(r"\s+", " ", txt).strip()


def update_index_entry(note: dict) -> dict:
    plain = html_to_plain(note.get("html", ""))
    snippet = (plain[:180] + "...") if len(plain) > 180 else plain
    gal_text = " ".join(
        f"{g.get('caption', '')} {g.get('credit', '')}"
        for g in (note.get("gallery") or [])
    )
    search = f"{note.get('title', '')} {plain} {gal_text}".lower().strip()
    search = re.sub(r"\s+", " ", search)
    return {
        "id": note["id"],
        "module": note["module"],
        "title": note["title"],
        "counts": note["counts"],
        "snippet": snippet,
        "search": search,
    }


def build_photo_id_cards(credits: dict) -> list[dict]:
    def cr(path: str, fb: str = "Wikimedia Commons") -> str:
        return credit_label(credits, path, fb)

    def card(
        cid: str,
        module: str,
        paper: str,
        category: str,
        src: str,
        note_id: str,
        prompt: str,
        identify: str,
        visual_clues: list[str],
        process_chain: str,
        exam_trap: str,
        hk_example: str,
        fb_credit: str = "Wikimedia Commons",
    ) -> dict:
        return {
            "id": cid,
            "module": module,
            "paper": paper,
            "category": category,
            "src": src,
            "noteId": note_id,
            "prompt": prompt,
            "identify": identify,
            "visualClues": visual_clues,
            "processChain": process_chain,
            "examTrap": exam_trap,
            "hkExample": hk_example,
            "credit": cr(src, fb_credit),
        }

    cards = [
        # ================= EP1 (24) =================
        card(
            "pid-ep1-honeycomb", "EP1", "Paper 2", "Weathering Process vs Form",
            "notes/assets/ep1/photo-hk-honeycomb-weathering.jpg", "ep1-4-1-weathering",
            "Name the physical weathering PROCESS shown on this coastal rock face AND the resulting FORM visible on the rock surface.",
            "Process: Salt crystallisation (salt weathering) | Form: Honeycomb rock surface",
            [
                "Closely spaced shallow rounded pits/cavities clustered across exposed rock faces",
                "Located in coastal splash zone exposed to saline sea spray and evaporation",
                "Resistant thin walls separate weaker weathered grain pits",
            ],
            "Sea spray enters pores & micro-cracks → intense coastal evaporation precipitates salt crystals → crystals grow and exert outward crystallisation pressure → mineral grains pry loose into a pitted honeycomb form.",
            "HKEAA 2024 Trap: 'Honeycomb' is the FORM (appearance), NOT the PROCESS! When asked 'What is the physical weathering process?', write 'salt crystallisation' (physical), NOT 'honeycomb weathering' (and never use 'tafoni'). Exception: pits in marble clasts form by chemical solution!",
            "Cheung Chau coastal granite (Fa Peng Rock, Human Head Rock, Rock of the Ringing Bell) & Lamma Island coast",
        ),
        card(
            "pid-ep1-pineapple-bun", "EP1", "Paper 2", "Physical Weathering (Thermal)",
            "notes/assets/ep1/hk-geol-proc-p06-1.jpg", "ep1-4-1-weathering",
            "Identify this famous Hong Kong rock feature, its dominant ROCK TYPE, and the physical weathering process producing its cracked outer crust.",
            "Pineapple Bun Rock — Exfoliation (thermal expansion & contraction) in volcanic tuff",
            [
                "Network of polygonal cracks & concentric onion-skin peeling on the outer rock rind",
                "Dark fine-grained volcanic boulder sitting in the intertidal zone",
            ],
            "Intense daytime heating expands the poorly conducting outer layer → rapid cooling at night or by sudden summer rain/splash contracts it → repeated expansion/contraction stress cracks and peels thin outer shells (exfoliation).",
            "Do NOT confuse with pressure release / sheeting (larger granite batholith scale at Po Toi) or block disintegration (angular slices along granite joints). Characteristically in TUFF, not granite!",
            "Pineapple Bun Rock, Kiu Tsui Chau (Sharp Island), Sai Kung", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-sheeting-joints", "EP1", "Paper 2", "Physical Weathering (Unloading)",
            "notes/assets/ep1/hk-geol-proc-p05-1.jpg", "ep1-4-1-weathering",
            "Identify the jointing pattern running parallel to this granite rock surface and state the physical weathering process that formed it.",
            "Sheeting joints formed by Pressure Release (unloading)",
            [
                "Sub-horizontal curved fractures running closely parallel to the exposed ground/rock surface",
                "Massive coarse-grained pale granite outcrop above the waterline",
            ],
            "Intrusive granite cools under high overburden pressure → prolonged denudation strips overlying rock → confining weight drops → granite expands upward radially and cracks parallel to the surface as sheeting joints.",
            "Sheeting = large-scale pressure release (unloading) in GRANITE; Exfoliation = small-boulder thermal expansion/contraction in TUFF. Never swap the rock or process!",
            "Po Toi Island & Cheung Chau exposed granite coasts", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-buddha-hand", "EP1", "Paper 2", "Physical Weathering (Unloading)",
            "notes/assets/ep1/hk-geol-proc-p05-2.jpg", "ep1-4-1-weathering",
            "Identify this famous Po Toi Island granite landmark and name the physical weathering process that peeled it into thick surface-parallel slabs.",
            "Buddha's Hand Rock — Sheeting by pressure release (unloading) in granite",
            [
                "Coarse-grained coastal granite peeled into thick curved slabs parallel to the hillslope surface",
                "Closely spaced unloading fractures (sheeting joints) separating parallel granite sheets",
            ],
            "Overlying rock is stripped by prolonged denudation → confining pressure drops (unloading) → underlying intrusive granite expands outward perpendicular to the slope → rock fractures parallel to the surface (sheeting joints) forming thick peeling slabs (sheeting).",
            "Po Toi Island (including Buddha's Hand Rock) is the classic HK example of SHEETING by pressure release in granite — do NOT confuse it with block disintegration (Bread Rock, Castle Peak), thermal exfoliation in tuff (Pineapple Bun Rock, Sharp Island), or folded Devonian sandstone (Devil's Fist, Bluff Head).",
            "Buddha's Hand Rock (Fat Sau Ngam), Po Toi Island", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-bread-rock", "EP1", "Paper 2", "Physical Weathering (Joints)",
            "notes/assets/ep1/hk-geol-proc-p05-3.jpg", "ep1-4-1-weathering",
            "Identify this sliced boulder feature and explain how internal rock characteristics controlled its shape.",
            "'Bread Rock' granitic boulder — Block disintegration along parallel joints",
            [
                "Single rounded granite boulder sliced vertically like loaves of bread",
                "Smooth parallel internal fractures cutting right through the boulder",
            ],
            "Well-jointed coarse granite underwent initial spheroidal rounding underground → later unloading, wetting/drying & thermal stresses widened parallel vertical joints → boulder broke cleanly into flat slices (block disintegration).",
            "State BOTH the granite rock characteristic (well-jointed coarse intrusive rock) AND the process (block disintegration along parallel joints).",
            "Bread Rock, Castle Peak, Tuen Mun", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-rhino-rock", "EP1", "Paper 2", "Chemical + Physical Granite",
            "notes/assets/ep1/hk-geol-proc-p07-1.jpg", "ep1-5-1-granite",
            "Identify the geological landform shown here and name TWO weathering processes acting on its shape and pitted underside.",
            "Granite Tor (Rhino Rock) — Spheroidal hydrolysis + Coastal salt crystallisation",
            [
                "Isolated rounded perched granite outcrop overhanging a hillside/coast",
                "Noticeable deep honeycomb cavities etched into the shaded flank",
            ],
            "Stage 1: Rainwater infiltrates perpendicular granite joints underground; hydrolysis converts feldspar to soft kaolin clay fastest at 3-face corners → rounded corestone. Stage 2: Surface erosion strips regolith leaving an exposed tor. Stage 3: Coastal salt crystallisation etches honeycomb pits.",
            "Never say a tor is 'deposited by glaciers or rivers' — it is an IN SITU bedrock corestone exposed after surrounding weathered grus washed away.",
            "Rhino Rock (Stanley) & Amah Rock (Sha Tin)", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-amah-lion-tor", "EP1", "Paper 2", "Granite Landforms",
            "notes/assets/ep1/photo-hk-lion-rock-granite.jpg", "ep1-5-1-granite",
            "Identify this iconic Hong Kong granite landform perched above the hillside and outline its two-stage formation.",
            "Granite Tor (Amah Rock / Mong Fu Shek) perched above Lion Rock Country Park",
            [
                "Distinctive towering rounded corestone block balanced atop a hillspur",
                "Developed within pale coarse Mesozoic granite terrain",
            ],
            "Subsurface chemical weathering (hydrolysis along rectangular joints, rounding corners faster than flat faces) creates hard unweathered corestones inside soft clay grus → subsequent subaerial erosion washes away loose regolith → corestones emerge as tors.",
            "Always distinguish 'corestone' (boulder while buried/detached) from 'tor' (exposed bedrock outcrop standing above the surroundings after regolith removal).",
            "Amah Rock (Sha Tin) & Lion Rock ridges",
        ),
        card(
            "pid-ep1-batholith", "EP1", "Paper 2", "Intrusive Igneous",
            "notes/assets/ep1/hk-geol-proc-p03-3.jpg", "ep1-2-1-rock-types",
            "Identify the large intrusive rock body exposed on this Hong Kong mountain and explain how it became visible at the surface.",
            "Exposed Granite Batholith (Lion Rock)",
            [
                "Pale, craggy massive crystalline peak contrasting with greener lower slopes",
                "Lacks volcanic layering or basaltic columns; coarse crystal texture on close inspection",
            ],
            "Mesozoic magma rose into the crust and cooled slowly deep underground → large interlocking crystals (quartz, feldspar, mica) solidified as a huge batholith → tectonic uplift & prolonged denudation stripped the overlying rock roof to expose the granite.",
            "Students often claim 'granite forms HK's highest peaks because it is harder'. Correction: volcanic tuff forms the highest peaks (Tai Mo Shan 957 m), while coarse jointed granite weathers more readily into lower hills (~80–450 m) except where resistant corestone crests remain.",
            "Lion Rock, Kowloon Peninsula & Kowloon Peak granite margins", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-deep-weathering", "EP1", "Paper 2", "Chemical Weathering",
            "notes/assets/ep1/hk-geol-proc-p06-2.png", "ep1-4-1-weathering",
            "Identify the geological feature exposed in this cut slope and explain how Hong Kong's climate created it.",
            "Deep Chemical Weathering Profile (Thick reddish saprolite/regolith over dark fresh bedrock)",
            [
                "Sharp colour contrast: thick orange-reddish loose soil/saprolite above dark solid rock below",
                "Deep weathering front reaching tens of metres below the surface (see geologists for scale)",
            ],
            "HK's hot, humid subtropical monsoon climate accelerates hydrolysis (feldspar → soft kaolin clay) and oxidation (iron minerals rust red-brown) deeply along rock joints over millions of years → thick weak mantle of weathered grus above fresh rock.",
            "Deep weathering explains why cut slopes in Hong Kong easily lose shear strength during heavy rainstorms and fail by mass movement.",
            "Deeply weathered granite & volcanic profiles across Kowloon, Tai Lam, and Mid-Levels", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-badlands", "EP1", "Paper 2", "Fluvial / Slope Erosion",
            "notes/assets/ep1/hk-geol-proc-p07-2.jpg", "ep1-4-2-erosion",
            "Identify the severe erosional landform on this Hong Kong hillside and sequence the erosion stages after vegetation is stripped.",
            "Severe Gully Erosion & Badlands in deeply weathered granite",
            [
                "Dense branching network of deep bare V-shaped gullies (>30 cm to metres deep)",
                "Pale eroded sandy granite grus exposed between patchy hillslope grass",
            ],
            "Hillfire/human deforestation bares weathered granite soil → winter drought cracks crust → summer heavy rain causes rainsplash detachment → uniform sheetwash → concentrated rill erosion (<30 cm) → deep irreversible gullies (>30 cm) coalesce into badlands.",
            "Naming 'Castle Peak badlands' alone only earns 1 example mark; you MUST give the full chain: bare slope → rainsplash → sheetwash → rill → gully → badlands on deeply weathered granite.",
            "Castle Peak (Tsing Shan) & Tai Lam Chung weathered granite slopes", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-scar-scree", "EP1", "Paper 2", "Mass Movement",
            "notes/assets/ep1/hk-geol-proc-p08-2.jpg", "ep1-4-3-mass-movement",
            "Identify the two linked slope-failure features shown upslope vs. at the foot of these vegetated hills and explain the main trigger.",
            "Landslide Scars (upslope bare tracks) and Scree / Debris Fans (downslope)",
            [
                "Elongate orange-brown stripped channels cutting straight down steep green slopes",
                "Accumulated loose debris cones fanning out near valley floors/foot slopes",
            ],
            "Intense rainstorms infiltrate deeply weathered rock → saturate pores → raise pore-water pressure (reducing friction/shear strength) & add slope weight (increasing shear stress) → Shear Stress > Shear Strength → rapid failure leaves upslope scar & downslope scree.",
            "Always specify BOTH positions: SCAR marks the upper detachment zone, while SCREE/TALUS sits at the foot slope (with larger boulders rolling farthest).",
            "Natural terrain landslides on Lantau & hillside fill/cut slopes across Hong Kong", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-soil-nails", "EP1", "Paper 2", "Slope Stabilisation (LPMitP)",
            "notes/assets/ep1/photo-hk-slope-soil-nails.jpg", "ep1-4-4-slope-management",
            "Identify the slope engineering measures visible here and classify whether each reduces shear stress or increases shear strength.",
            "Surface stepped drainage channels + reinforced concrete grid / soil nailing + vegetated bio-engineering",
            [
                "Stepped concrete surface drainage U-channels running down & across the slope",
                "Concrete slope protection panels/soil-nail grid paired with hydroseeding vegetation",
            ],
            "Drainage channels intercept surface runoff before infiltration (limiting pore-water pressure rise and water weight → keeps shear stress low & preserves strength). Soil nails & concrete grids anchor loose regolith to deep bedrock (directly increasing shear strength).",
            "Exam Evaluation: Never say soil nails alone solve everything—even hard engineering can be clogged if drainage is poorly maintained; explain how LPMitP combines hard, drainage, and soft vegetative measures and improves FoS = τf ÷ τ.",
            "Ho Man Tin / CEDD GEO Landslip Prevention and Mitigation Programme (LPMitP) slopes",
        ),
        card(
            "pid-ep1-hex-columns", "EP1", "Paper 2", "Volcanic Landforms",
            "notes/assets/ep1/hk-geol-proc-p04-3.jpg", "ep1-5-2-volcanic",
            "Identify these regular polygonal rock structures, state their exact rock type, and explain why they are ~6-sided.",
            "Hexagonal Columnar Joints in acidic rhyolitic volcanic tuff (High Island)",
            [
                "Tightly packed vertical rock columns with distinct 5–6 sided cross-sections",
                "Uniform fine-grained acidic volcanic rock surface meeting at ~120° angles",
            ],
            "Caldera eruption ~140 Ma deposited thick hot volcanic ash (silicic/rhyolitic tuff) → as the ash sheet cooled slowly and evenly inside the caldera, thermal contraction pulled inward equally along 120° stress centres → hexagonal columnar joints formed perpendicular to the cooling surface.",
            "HKDSE Key Distinction: Unlike Giant's Causeway (dark basaltic lava), Hong Kong's hexagonal columns are pale, silica-rich ACIDIC RHYOLITIC TUFF (globally rare!) — explaining why Sai Kung won UNESCO Global Geopark status.",
            "High Island Reservoir East Dam (Man Yee Reservoir), Sai Kung UNESCO Global Geopark", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-po-pin-chau", "EP1", "Paper 2", "Volcanic & Coastal Erosion",
            "notes/assets/ep1/photo-hk-po-pin-chau-stack.jpg", "ep1-5-2-volcanic",
            "Identify this famous Sai Kung Geopark coastal feature and explain how internal rock structure + external wave erosion created it.",
            "Po Pin Chau Sea Stack carved in hexagonal volcanic tuff columns",
            [
                "Tall isolated vertical rock pinnacle completely detached from the adjacent cliff headland",
                "Parallel vertical hexagonal columnar joints visible down the entire cliff face",
            ],
            "Cooling contraction formed vertical hexagonal joints in tuff → waves attacked lines of weakness/fault at headland base (hydraulic action + abrasion) → sea cave → sea arch → roof collapse → vertical joints collapsed cleanly to leave an isolated sea stack.",
            "Integrate BOTH topics for full marks: cooling contraction created vertical joints (EP1 internal/volcanic), AND destructive wave erosion exploited those joints to isolate the stack (CP2 coastal process).",
            "Po Pin Chau, High Island East Dam, Sai Kung Volcanic Rock Region",
        ),
        card(
            "pid-ep1-tai-mo-shan", "EP1", "Paper 2", "Volcanic Landforms",
            "notes/assets/ep1/hk-geol-proc-p04-2.jpg", "ep1-5-2-volcanic",
            "Identify this Hong Kong upland landscape and explain why volcanic tuff builds HK's highest mountains rather than granite.",
            "Tai Mo Shan (957 m) — Resistant Volcanic Tuff High-Altitude Upland",
            [
                "Highest upland ridge in Hong Kong crowned by radar station dome",
                "Gentle convex high summit plateau resisting steep valley incision",
            ],
            "Extrusive pyroclastic volcanic ash welded into dense, fine-grained, tightly packed tuff → lower permeability and slower chemical weathering than coarse jointed granite → differential erosion removes softer granite valleys around it while volcanic tuff stands highest.",
            "Core Exam Correction: Granites do NOT make Hong Kong's tallest peaks! Tuff/rhyolite build Tai Mo Shan (957 m), Lantau Peak (934 m), and Sunset Peak (869 m).",
            "Tai Mo Shan, Central New Territories", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-sharp-peak", "EP1", "Paper 2", "Volcanic Landforms",
            "notes/assets/ep1/hk-geol-proc-p04-1.jpg", "ep1-5-2-volcanic",
            "Identify this iconic pyramidal Sai Kung summit and name the rock & denudation processes shaping its sharp ridges.",
            "Sharp Peak (Nam She Tsim) — Denuded extinct volcanic upland peak in tough tuff/rhyolite",
            [
                "Steep pyramidal conical peak with knife-edge hiking ridge converging at top",
                "Flanked by Sai Kung coastal embayments",
            ],
            "Extrusive volcanism built volcanic rocks → long-term subaerial stream erosion & mass wasting along radiating joints steepened flanks while compact volcanic rock resisted rapid lowering → sharp pyramidal peak remains.",
            "Do not describe Sharp Peak as an 'active magma volcano'; Mesozoic volcanism ended ~140 Ma and denudation carved its current steep pyramidal relief.",
            "Sharp Peak (468 m), Sai Kung East Country Park", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-mafic-dyke", "EP1", "Paper 2", "Intrusive Igneous / Differential",
            "notes/assets/ep1/hk-geol-proc-p03-1.jpg", "ep1-2-1-rock-types",
            "Identify the dark rock band cutting vertically through the pale coarse rock and explain what landform it creates after erosion.",
            "Intrusive Mafic Dyke within Granite Host Rock → Headland / Ridge",
            [
                "Sharp straight-walled dark fine-grained intrusion cutting discordantly across pale coarse granite",
                "Clear chilled contact margins between the younger dyke and older granite",
            ],
            "Late-stage molten magma was injected vertically into a crack/fault inside pre-existing granite → solidified rapidly as a hard fine-grained mafic dyke → differential erosion removes surrounding jointed granite faster while the resistant dyke protrudes as a headland or ridge.",
            "Always state WHY a dyke shapes coastlines: the dyke is finer-grained and MORE resistant than its surrounding coarse granite (creating headlands at Silvermine Bay & Tsing Yi), whereas granite retreats to bays.",
            "Lantau (Silvermine Bay headland), Tsing Yi, & Cheung Chau coastal dykes", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-basalt-dyke", "EP1", "Paper 2", "Intrusive Igneous",
            "notes/assets/ep1/hk-geol-proc-p03-2.jpg", "ep1-2-1-rock-types",
            "Contrast the dark cross-cutting intrusion with the orange-striped surrounding rock layers shown in this Hong Kong cliff.",
            "Basaltic Dyke intruding layered Volcanic Tuff host rock",
            [
                "Diagonal dark fine-grained basalt band cutting sharply across orange/grey layered strata",
                "Discontinuity proves the dyke intruded AFTER the tuff layers were deposited",
            ],
            "Volcanic tuff beds were laid down first → later crustal tension opened a fracture → basaltic magma injected along the crack (intrusive volcanism) and cooled into a dyke younger than its host tuff.",
            "Use Cross-Cutting Relationships: a dyke is ALWAYS younger than the rock strata/granite it cuts across!",
            "Hong Kong volcanic coastlines (Sai Kung / Clear Water Bay)", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-fault-valley", "EP1", "Paper 2", "Faulting & Landforms",
            "notes/assets/ep1/hk-geol-proc-p02-1.jpg", "ep1-3-3-faults",
            "Explain how tectonic faulting controlled the straight river channel and valley alignment seen here, and state ONE urban advantage & constraint.",
            "Fault-Guided Linear Valley (Shing Mun Valley / NE–SW Fault Zone)",
            [
                "Straight, narrow river valley cutting cleanly between upland mountain ridges",
                "Linear alignment matching Hong Kong's NE–SW major fault orientation",
            ],
            "Tectonic stress fractured and displaced rock along a NE–SW fault zone → crushed, fractured rock inside the fault zone weathered and eroded much faster than solid granite on both sides → straight valley (Shing Mun River).",
            "Double-Edged Urban Effect: Low flat fault valleys attract transport corridors, reservoirs & New Towns (Sha Tin), BUT deep crushed water-bearing fault rock increases tunnel inflow, foundation depth & landslip risk!",
            "Shing Mun Valley / Sha Tin (NE–SW fault corridor) & Tolo Channel", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-fold-lcc", "EP1", "Paper 2", "Folding in Hong Kong",
            "notes/assets/ep1/hk-geol-proc-p01-1.jpg", "ep1-geol-features",
            "Identify the tectonic structure traced by the red dashed curves and name the horizontal internal force responsible.",
            "Minor Fold in Sedimentary Rock (Lai Chi Chong) — Compressional Folding",
            [
                "Once-horizontal rock beds visibly bent into a tight curved U-shaped fold hinge (blue axial trace)",
                "Distinct dark/pale rock beds bent continuously without clean shear offset",
            ],
            "Sedimentary strata were deposited horizontally in water → lateral compressional forces associated with regional fault-zone compression (Lianhuashan Fault Zone) pushed beds from both sides → strata plastically buckled into folds.",
            "Do NOT say 'tension' creates folds—folds require COMPRESSIONAL force; tension stretches rock into normal faults/rift valleys.",
            "Lai Chi Chong, Tolo Channel (NE New Territories Sedimentary Region)", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-long-lok-shui", "EP1", "Paper 2", "Sedimentary & Differential Erosion",
            "notes/assets/ep1/hk-geol-proc-p09-2.jpg", "ep1-2-2-sedimentary",
            "Identify this geological feature at Tung Ping Chau and explain why one thin ridge juts diagonally down into the sea.",
            "Long Lok Shui ('Dragon Falling into the Water') — Resistant Chert Interbed in Siltstone",
            [
                "Narrow, pale jagged spine sloping at ~20° across dark grey siltstone wave-cut beds",
                "Hard band clearly stands ~1 m proud of weaker surrounding layers",
            ],
            "Thin submarine silica-rich chert bed formed between softer calcareous siltstone strata → regional tilting inclined beds ~20° → marine wave erosion eroded softer siltstone rapidly while tough silica chert survived as a projecting ridge.",
            "Name the exact rock contrast: tough SILICA-RICH CHERT interbed vs softer MUDSTONE/SILTSTONE (not a volcanic dyke!).",
            "Long Lok Shui, Tung Ping Chau, Mirs Bay (HK UNESCO Global Geopark)", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-tpc-platform", "EP1", "Paper 2", "Sedimentary Coastal Landforms",
            "notes/assets/ep1/photo-hk-tung-ping-chau.jpg", "ep1-2-2-sedimentary",
            "Identify the rock category and two coastal/geological features shown along this Hong Kong shoreline.",
            "Gently dipping thin-bedded Sedimentary Siltstone + Wave-cut Platform & Notched Cliff",
            [
                "Flat broad rocky shore bench backed by low layered cliff",
                "Paper-thin stacked horizontal/gently tilted rock beds (stratification & bedding planes)",
            ],
            "Fine mud and silt compacted into thin bedded Cenozoic sedimentary siltstone → tectonic tilting dipped beds gently seaward → hydraulic action and wave abrasion undercut cliff base (notch) → cliff retreated leaving a broad flat wave-cut platform.",
            "Remember rock uniqueness: Tung Ping Chau is Hong Kong's youngest Cenozoic sedimentary island (~55–65 Ma) — horizontal/gently dipping strata contrast with the vertical older folded beds at Bluff Head.",
            "Tung Ping Chau Marine Park & Geopark, Mirs Bay",
        ),
        card(
            "pid-ep1-devils-fist", "EP1", "Paper 2", "Folding + Wave Erosion",
            "notes/assets/ep1/hk-geol-proc-p10-2.jpg", "ep1-2-2-sedimentary",
            "Identify this landmark, explain how horizontal sandstone layers became vertical 'fingers', and how the 'wrist' was cut.",
            "Devil's Fist (Bluff Head) — Folded vertical Devonian sandstone + differential erosion + wave undercutting",
            [
                "Vertical rock pillars resembling 4 upturned 'fingers' over a narrowed base ('wrist')",
                "Visible steeply dipping / ~90° vertical sedimentary sandstone bedding planes",
            ],
            "1) Devonian river sands compacted into horizontal sandstone → 2) Compressional folding tilted beds near-vertical → 3) Subaerial weathering & erosion removed upper fold arch & etched softer bedding planes into separate 'fingers' → 4) Marine wave undercutting carved the thinner 'wrist'.",
            "Must include ALL FOUR steps (sedimentation → folding → subaerial differential erosion along vertical bedding → wave undercutting at the base) for full Paper 2 marks.",
            "Devil's Fist (Kwai Sau Ngam), Bluff Head / Wong Chuk Kok Tsui, NE New Territories", "EP1 Field Photo Sheet",
        ),
        card(
            "pid-ep1-reclamation", "EP1", "Paper 2", "Human Modification of Relief",
            "notes/assets/ep1/photo-hk-coastal-reclamation.jpg", "ep1-6-human-landscape",
            "Identify this human land-supply process in Hong Kong, state typical fill sources, and give ONE engineering + environmental constraint.",
            "Coastal Land Reclamation along Victoria Harbour creating flat urban corridor land",
            [
                "Geometric straight artificial seawalls extending sharply out into harbour waters",
                "Flat low reclaimed terrace backed immediately by steep forested mountain slopes",
            ],
            "Mountainous HK (~75% hilly relief) lacks flat buildable lowland → cut-and-fill rock spoil from site formation, marine sand, and sorted inert C&D fill placed inside seawalls over dredged/drained marine mud → creates prime flat waterfront transport & CBD land.",
            "Paper 2 Balance: Always state BOTH engineering challenges (slow marine mud consolidation/settlement, buried seawall stability, storm surge exposure) AND environmental/legislative limits (Victoria Harbour Protection Ordinance, Chinese White Dolphin habitat loss, marine silt plumes).",
            "Central–Wan Chai Reclamation, West Kowloon Reclamation, Kai Tak & HKIA Third Runway",
        ),

        # ================= CP1 (6) =================
        card(
            "pid-cp1-stratovolcano", "CP1", "Paper 1", "Tectonic Landforms",
            "notes/assets/cp1/photo-mount-fuji-stratovolcano.jpg", "cp1-3-1-convergent",
            "Identify this volcano type, deduce the magma viscosity/silica content, and state its typical plate boundary.",
            "Composite Volcano (Stratovolcano) — High-silica viscous lava at Destructive (Convergent) Boundary",
            [
                "Tall symmetrical steep-sided conical mountain (~30° upper slopes) with summit crater",
                "Layered structure formed by alternating violent ash (pyroclastic) & lava eruptions",
            ],
            "Subducting oceanic slab melts in asthenosphere → thick, silica-rich felsic/andesitic magma traps gas → explosive pyroclastic eruptions followed by slow sticky lava flows build steep layered composite cone.",
            "Contrast cleanly with shield volcanoes: stratovolcano = steep, explosive, viscous high-silica lava (destructive boundary); shield = broad/gentle, effusive, fluid basalt (constructive/hotspot).",
            "Mount Fuji (Japan) / Mount St. Helens / Mount Mayon",
        ),
        card(
            "pid-cp1-shield-volcano", "CP1", "Paper 1", "Volcanism & Hotspots",
            "notes/assets/cp1/photo-shield-volcano-hawaii.jpg", "cp1-3-4-hotspot",
            "Identify this volcanic landform profile and explain how magma chemistry creates its distinctive slope angle.",
            "Shield Volcano (Mauna Loa, Hawaii) — Broad gentle convex profile from fluid low-silica basaltic lava",
            [
                "Extremely broad base rising at a very gentle slope angle (<10°)",
                "Smooth unbroken shield profile without steep pyroclastic cone sides",
            ],
            "Stationary mantle plume / divergent upwelling feeds hot, low-silica, low-viscosity basaltic magma → gases escape gently (effusive eruption) → fluid lava spreads fast for tens of km before solidifying → broad low-angle shield.",
            "Remember Hawaii is NOT on a constructive plate margin — Mauna Loa/Kīlauea sit in the middle of the Pacific Plate above an intraplate HOTSPOT mantle plume.",
            "Mauna Loa & Kīlauea (Hawaii) / Shield volcanoes in Iceland",
        ),
        card(
            "pid-cp1-fold-mountains", "CP1", "Paper 1", "Internal Processes (Folding)",
            "notes/assets/cp1/photo-fold-mountains-strata.jpg", "cp1-2-internal-forces",
            "Identify the tectonic deformation shown in these coastal cliffs and name the tectonic force + plate setting.",
            "Folded Strata (Anticline & Syncline folds) formed by Compressional Force at Convergent Boundary",
            [
                "Visibly arched and buckled parallel rock layers bent into sharp zigzag curves",
                "Continuous bent beds squeezed tightly horizontally",
            ],
            "Two plates converge (C–C or O–C) → intense horizontal compressional force squeezes marine sedimentary beds → rock layers deform plastically into upfolds (anticlines) and downfolds (synclines) forming fold mountains.",
            "Be careful: compressional folding creates young FOLD MOUNTAINS (Himalayas, Andes), whereas tensional faulting creates RIFT VALLEYS & BLOCK MOUNTAINS.",
            "Alpine–Himalayan orogeny / Coastal compressional folds (Lulworth Crumple)",
        ),
        card(
            "pid-cp1-rift-valley", "CP1", "Paper 1", "Divergent Plate Boundaries",
            "notes/assets/cp1/photo-rift-valley-iceland.jpg", "cp1-3-2-divergent",
            "Identify this tectonic valley landform bounded by steep rock walls and state the crustal stress + fault type forming it.",
            "Rift Valley (Divergent / Constructive Boundary) formed by Tensional Stress & Normal Faulting",
            [
                "Steep clean rock escarpments (normal fault scarps) flanking a sunken flat valley floor",
                "Distinct linear fault cliff cutting straight across volcanic bedrock",
            ],
            "Rising convection currents pull continental/oceanic plates apart → tensional force stretches lithosphere → parallel normal faults develop → central block (graben) subsides between uplifted flanks (horsts) to form a rift valley.",
            "Check direction carefully: divergent = TENSION = NORMAL fault = rift valley/mid-ocean ridge; convergent = COMPRESSION = REVERSE fault = fold mountain/trench.",
            "Þingvellir Rift Valley (Iceland, Mid-Atlantic Ridge) & East African Rift Valley",
        ),
        card(
            "pid-cp1-san-andreas", "CP1", "Paper 1", "Transform Plate Boundaries",
            "notes/assets/cp1/photo-san-andreas-fault.jpg", "cp1-3-3-transform",
            "Identify this linear surface fault trace and state which two hazards occur (or do NOT occur) along this plate boundary.",
            "Transform / Tear Fault at Conservative Plate Boundary (Shallow Earthquakes, NO Volcanism)",
            [
                "Long straight linear depression/scar slicing continuously across dry plains",
                "Horizontally offset stream channels along the fault line without volcanic cones",
            ],
            "Plates slide horizontally past one another → friction locks rock along fault → elastic strain energy accumulates until sudden slip ruptures horizontally → shallow severe earthquakes WITHOUT subduction or magma generation.",
            "Classic MC/DBQ Trap: Transform boundaries generate severe SHALLOW EARTHQUAKES, NOT composite volcanoes or deep ocean trenches (crust is neither created nor destroyed).",
            "San Andreas Fault (California, Pacific–North American boundary)",
        ),
        card(
            "pid-cp1-seismic-engineering", "CP1", "Paper 1", "Earthquake Mitigation",
            "notes/assets/cp1/photo-earthquake-base-isolation.jpg", "cp1-4-2-earthquakes",
            "Identify this high-tech structural device inside a skyscraper and explain how it reduces earthquake casualties.",
            "Seismic Tuned Mass Damper (plus base isolation / steel cross-bracing earthquake engineering)",
            [
                "Giant suspended spherical steel weight hung on hydraulic cables inside upper floors",
                "Engineered damping pistons connecting sphere to main building frame",
            ],
            "During seismic S/surface waves, inertia makes the suspended sphere swing opposite to the tower's motion → hydraulic shock absorbers dissipate kinetic sway energy → cuts lateral acceleration, resonance, and structural collapse risk.",
            "Paper 1 Evaluation: Earthquake-resistant buildings reduce collapse and deaths (mitigate vulnerability), NOT earthquake magnitude—and high cost limits retrofit in dense LDC slums.",
            "Taipei 101 (Taiwan) / Base-isolated skyscrapers in Tokyo, Japan",
        ),

        # ================= CP2 (8) =================
        card(
            "pid-cp2-waterfall", "CP2", "Paper 1", "Upper-Course Fluvial Landforms",
            "notes/assets/cp2/photo-river-v-shaped-valley-waterfall.jpg", "cp2-1-4-fluvial-landforms",
            "Identify the river course, valley shape, and landform visible here, and state the dominant erosional mechanism.",
            "Upper-Course V-shaped Valley, Waterfall & Gorge — Vertical Erosion (Hydraulic action + Abrasion)",
            [
                "Steep V-shaped valley walls interlocking along a narrow rocky gorge",
                "Vertical drop over resistant caprock into an agitated plunge pool below",
            ],
            "Steep gradient drives turbulent flow → water cascades over hard caprock onto softer underlying rock → hydraulic action & abrasion undercut the base → plunge pool deepens → overhang collapses → waterfall retreats upstream carving a steep gorge.",
            "Upper course = vertical erosion dominant (even though discharge is smaller than lower course, high slope energy focuses downcutting and boulder abrasion).",
            "Bride's Pool / Upper Tai Chung Hau / High Force Gorge",
        ),
        card(
            "pid-cp2-tai-chung-hau", "CP2", "Paper 1", "HK River Fieldwork",
            "notes/assets/cp2/photo-tai-chung-hau-site-a-channel.jpg", "cp2-river-fieldtrip-tai-chung-hau",
            "Inspect this Hong Kong upper-course stream bed (Site A, Tai Chung Hau) and explain how its bed roughness affects velocity.",
            "Upper-Course Boulder-Strewn Riffle Channel — High Wetted Perimeter Friction lowers Velocity despite Steep Gradient",
            [
                "Angular boulders and coarse cobbles filling a narrow shallow stream channel",
                "Turbulent broken water flowing slowly around protruding rocks",
            ],
            "Large angular boulders increase bed roughness & wetted-perimeter friction → turbulent energy loss slows upper-course velocity (0.134 m/s at Site A vs 0.291 m/s downstream at Site B) even though gradient is steepest!",
            "Fieldwork Paradox: Do NOT automatically state 'upper course flows fastest because gradient is steepest'! Measured fieldwork proves downstream velocity rises where smoother channels + higher tributary discharge cut friction.",
            "Tai Chung Hau River Site A, Sai Kung (F6 Geography Fieldwork Site)", "F6 Fieldwork Photo",
        ),
        card(
            "pid-cp2-meander-oxbow", "CP2", "Paper 1", "Lower-Course Fluvial Landforms",
            "notes/assets/cp2/photo-river-meander-oxbow.jpg", "cp2-1-4-fluvial-landforms",
            "Identify TWO fluvial landforms shown on this wide valley floor and contrast processes on outer vs. inner bends.",
            "Meanders, Point Bars (Slip-off Slopes), Floodplain & Oxbow Lakes — Lateral Erosion + Deposition",
            [
                "Sinuous S-shaped river bends winding across a flat fertile floodplain",
                "Crescent-shaped abandoned lake cutoffs (oxbow lakes) & sandy bright inner bars",
            ],
            "Thalweg swings to outer concave bend (faster flow → hydraulic action & abrasion undercut steep river cliff/cut bank); slower inner convex bend drops sand/silt (point bar/slip-off slope). Narrow meander neck breaches during flood → abandoned channel seals by deposition → oxbow lake.",
            "Always tie outer bend to MAXIMUM VELOCITY & LATERAL EROSION (concave bank) and inner bend to MINIMUM VELOCITY & DEPOSITION (convex slip-off slope).",
            "Lower course Lam Tsuen / Kam Tin plain (prior to channelisation) & Arkansas/Mississippi floodplains",
        ),
        card(
            "pid-cp2-kaitak-river", "CP2", "Paper 1", "HK River Management (Blue-Green)",
            "notes/assets/cp2/photo-kai-tak-river-hk.jpg", "cp2-1-5-river-management",
            "Identify this Hong Kong urban drainage scheme and contrast how it improves on traditional concrete nullahs.",
            "Revitalised Blue-Green River Channel (Kai Tak River, DSD)",
            [
                "Trained concrete flood-conveyance channel softened with landscaped planter embankments",
                "High-density urban residential estates lining the river corridor",
            ],
            "Old narrow nullah caused flash floods & ecological blight → deepened box culvert + upstream flood-storage tank cut peak discharge (hard flood control) while ecological planters, aerated flow & riverside walkway restore biodiversity & urban amenity.",
            "Paper 1 Evaluation: Still retains concrete flood walls to handle extreme typhoon runoff in dense Kowloon; soft ecological measures alone cannot convey peak urban storm discharge.",
            "Kai Tak River (Wong Tai Sin / San Po Kong), Hong Kong DSD",
        ),
        card(
            "pid-cp2-notch-platform", "CP2", "Paper 1", "Coastal Erosional Landforms",
            "notes/assets/cp2/photo-wave-cut-notch-platform.jpg", "cp2-2-5-coastal-management",
            "Identify the hollowed feature at the cliff base and the flat rocky shelf seaward of it, and outline cliff retreat.",
            "Sea Cliff with Wave-Cut Notch & Wave-Cut Platform — Destructive Wave Erosion",
            [
                "Undercut recessed notch carved right at high-tide wave-attack level",
                "Flat gently seaward-sloping rock bench exposed at low tide",
            ],
            "Destructive waves focus hydraulic action & abrasion at the base between high & low tide → wave-cut notch deepens → overlying unsupported cliff rock collapses → cliff retreats landward leaving a widening bare bedrock wave-cut platform.",
            "Don't confuse a WAVE-CUT PLATFORM (flat eroded bedrock shelf, CP2) with a BEACH (deposited loose sand/shingle, depositional landform).",
            "Tung Ping Chau / Lung Ha Wan / Coastal headlands",
        ),
        card(
            "pid-cp2-arch-stack", "CP2", "Paper 1", "Headland Erosion Sequence",
            "notes/assets/cp2/photo-durdle-door-arch.jpg", "cp2-2-5-coastal-management",
            "Identify the coastal erosion landform and sequence the crack → stack progression driven by wave refraction.",
            "Sea Arch (headland erosion stage between sea cave and sea stack)",
            [
                "Natural rock bridge spanning an open arch punched right through a narrow headland",
                "Refracted waves wrapping onto both flanks of the resistant limestone headland",
            ],
            "Wave refraction concentrates wave orthogonals & energy on protruding headland → hydraulic action & abrasion widen joints into sea cave → penetrates headland to form sea arch → subaerial weathering + wave undercutting collapse arch roof → detached sea stack → eroded to stump.",
            "State WAVE REFRACTION concentrating energy on headlands (erosion) while diverging energy inside bays (low energy → beach deposition).",
            "Durdle Door (UK) / Tiu Chung Chau Sea Arch & Po Pin Chau Sea Stack (Hong Kong)",
        ),
        card(
            "pid-cp2-tombolo", "CP2", "Paper 1", "Coastal Depositional Landforms",
            "notes/assets/cp2/photo-wu-chau-tombolo.jpg", "cp2-hk-coastal-cases",
            "Identify this Hong Kong coastal depositional landform linking the offshore islet to the mainland and explain how waves built it.",
            "Tombolo (Wu Chau, Three Fathoms Cove) — Wave Refraction & Longshore Drift Deposition",
            [
                "Narrow submerged/intertidal sand-and-shingle bar linking an offshore island to shore",
                "Calm sheltered water zone between the island and mainland behind it",
            ],
            "Oblique waves drive sediment alongshore (longshore drift: angled swash, perpendicular backwash); wave refraction bends waves around the offshore island creating a sheltered wave-shadow energy drop where transported sand deposits continuously into a bar (tombolo).",
            "Compare Tombolo vs Spit cleanly: SPIT = attached at one end with curved hook projecting into open water/estuary; TOMBOLO = completely connects an offshore island to the mainland!",
            "Wu Chau (Three Fathoms Cove), Sharp Island (Kiu Tsui Chau), & Cheung Chau (HK compound tombolo)",
        ),
        card(
            "pid-cp2-dolosse-seawall", "CP2", "Paper 1", "Hard Coastal Protection",
            "notes/assets/cp2/photo-hk-dolosse-seawall.jpg", "cp2-2-5-coastal-management",
            "Identify these interlocking concrete blocks along Hong Kong's coast, how they dissipate energy, and ONE limitation.",
            "Concrete Dolos Armour Blocks (Wave-Dissipating Seawall / Breakwater) at High Island East Dam",
            [
                "Hundreds of interlocking H-shaped/anchor-shaped precast concrete armour units",
                "Stacked loosely along an exposed typhoon-facing dam embankment",
            ],
            "Rough porous gaps between interlocking dolosse break incoming storm waves cleanly into turbulent eddies inside voids rather than reflecting concentrated wave shock back at the dam wall → protects against typhoon erosion & overtopping.",
            "Always give BOTH advantage & cost: breaks violent wave energy effectively without reflective toe-scour of vertical seawalls, BUT high capital/maintenance cost and visual/ecological alteration of natural coastline.",
            "High Island Reservoir East Dam (Sai Kung, Hong Kong)",
        ),

        # ================= CP3 (5) =================
        card(
            "pid-cp3-steelworks", "CP3", "Paper 1", "Industrial Location (Iron & Steel)",
            "notes/assets/cp3/photo-steelworks-blast-furnace.jpg", "cp3-1-2-china",
            "Deduce the modern location orientation of this integrated iron & steel complex and give TWO reasons for the shift from coalfields.",
            "Coastal / Tidewater-Oriented Integrated Steelworks (Break-of-bulk deepwater port)",
            [
                "Blast furnaces, chimneys & raw material stockyards directly adjacent to deep-water shipping berths",
                "Flat coastal reclaimed industrial site enabling bulk ore carrier unloading",
            ],
            "Coal-to-ore ratio fell drastically (blast furnace efficiency) + China/Japan import high-grade Australian/Brazilian iron ore → locating on coastal deepwater ports avoids expensive inland rail transshipment (break-of-bulk point) and accesses coastal markets.",
            "Track all 4 phases cleanly for China steel (Interior resource coalfields → Market near cities → Coastal ports like Baoshan/Fangchenggang → Decarbonised EAF/Hydrogen DRI + Green Steel).",
            "Baoshan (Shanghai), Fangchenggang (Guangxi), Shougang Caofeidian, Port Talbot",
        ),
        card(
            "pid-cp3-silicon-valley", "CP3", "Paper 1", "IT & High-Tech Location",
            "notes/assets/cp3/photo-silicon-valley-campus.jpg", "cp3-1-3-silicon-valley",
            "Identify the industrial cluster represented here and list THREE pull factors attracting high-tech IT firms to it.",
            "High-Tech R&D Agglomeration Cluster (Silicon Valley / University-Anchored Park)",
            [
                "University towers surrounded by low-density green campus environment",
                "Clean, quiet landscaped R&D setting completely free of smoky heavy industry",
            ],
            "Tier-1 research university (Stanford) supplies top STEM graduates & spin-off R&D + dense venture capital ecosystem + high-amenity pleasant living environment + agglomeration economies (knowledge spillovers) anchor global IT headquarters.",
            "Do NOT say Silicon Valley attracts firms because of 'cheap labour or cheap land'—it succeeds DESPITE sky-high land & wage costs because R&D talent & innovation cluster externalities outweigh costs!",
            "Silicon Valley (California), Zhongguancun (Beijing), & Austin",
        ),
        card(
            "pid-cp3-hk-science-park", "CP3", "Paper 1", "HK Innovation & Industrial Restructuring",
            "notes/assets/cp3/photo-hk-science-park.jpg", "cp3-1-3-silicon-valley",
            "Identify this Hong Kong innovation hub and explain why governments deliberately plan waterfront science parks with modern amenities.",
            "Hong Kong Science Park (Pak Shek Kok, Sha Tin) — Planned R&D / High-Tech Cluster",
            [
                "Iconic golden-egg auditorium & sleek glass R&D buildings along landscaped Tolo Harbour plaza",
                "High-amenity Campus environment situated near CUHK & MTR East Rail corridor",
            ],
            "Clean footloose AI/biotech R&D has negligible raw-material transport cost; location depends on skilled university graduates (CUHK nearby), government land/tax subsidies, high-speed telecom infrastructure, and pleasant waterfront living amenities.",
            "Distinguish R&D HQ / Design Stage (Science Park, Hong Kong — high skill, high value-added) from Labour-intensive Assembly (Guangdong / ASEAN) in Multi-Point Production.",
            "HK Science Park (Pak Shek Kok) & Cyberport",
        ),
        card(
            "pid-cp3-cleanroom", "CP3", "Paper 1", "Multi-Point Production (IT)",
            "notes/assets/cp3/photo-semiconductor-cleanroom.jpg", "cp3-1-5-tncs",
            "Identify the production stage & industrial classification shown here, and explain why TNCs separate this stage geographically from final assembly.",
            "Capital-, Tech- & Skill-Intensive Cleanroom Manufacturing (Multi-Point Production)",
            [
                "Engineers in full sterile bunny suits operating ultra-clean microfabrication hardware",
                "Dust-free climate-controlled laboratory demanding massive capital investment",
            ],
            "TNCs break IT production along spatial division of labour: R&D in Silicon Valley/HK → capital/skill-intensive wafer fabrication in Taiwan/Korea/US cleanrooms → labour-intensive assembly in lower-wage ASEAN/inland China → linked globally via air freight & container logistics.",
            "Never call semiconductor wafer cleanrooms 'labour-intensive assembly'—they require billions in capital, stable clean water/power, and elite process engineers.",
            "TSMC / Hsinchu Science Park / ASML-equipped cleanrooms",
        ),
        card(
            "pid-cp3-kwai-tsing", "CP3", "Paper 1", "TNC Global Logistics",
            "notes/assets/cp3/photo-hk-kwai-tsing-port.jpg", "cp3-1-5-tncs",
            "Explain how containerised port logistics shown here enable TNCs to operate multi-point global production networks.",
            "Container Terminal & Deepwater Logistics Hub (Victoria Harbour / Kwai Tsing, HK)",
            [
                "Extensive container berths with ship-to-shore gantry cranes and densely stacked ISO containers",
                "Direct expressway connections linking deepwater port to inland Pearl River Delta factories",
            ],
            "Standardised containerisation + automated cranes + rapid intermodal transport slash transshipment time and per-unit freight costs → factories can outsource specialised component stages across continents instead of clustering near markets or coal.",
            "Link container shipping specifically to bulky/intermediate components and finished electronics distribution, whereas microchips/high-value time-critical components travel by AIR freight.",
            "Kwai Tsing Container Terminals (HK) / Yantian / Port of Singapore",
        ),

        # ================= CP4 (5) =================
        card(
            "pid-cp4-central-cbd", "CP4", "Paper 1", "Urban Land Use (Bid-Rent)",
            "notes/assets/cp4/photo-hk-central-cbd.jpg", "cp4-4-2-urban-problems",
            "Identify this urban land-use zone and use the Bid-Rent Curve to explain its distinctive building height and layout.",
            "Central Business District (Central, Hong Kong) — Peak Accessibility & Vertical Concentration",
            [
                "Cluster of ultra-tall glass commercial skyscrapers (IFC, Bank of China) concentrated on prime harbourfront",
                "High plot ratio maximizing office floor space per square metre",
            ],
            "CBD holds highest accessibility (converging MTR/ferries/highways) → intense competition bids up land rent → only high-order finance, HQ & retail outbid others and build skyscrapers vertically to spread land cost per sq ft.",
            "Never explain CBD skyscrapers simply as 'lots of people live there'—CBD daytime population swells with commuters, whereas residential density drops right at the commercial core.",
            "Central & Admiralty, Hong Kong Island",
        ),
        card(
            "pid-cp4-mong-kok", "CP4", "Paper 1", "Inner-City Urban Problems",
            "notes/assets/cp4/photo-mong-kok-high-density.jpg", "cp4-4-2-urban-problems",
            "Identify THREE urban problems visible in this street-level photo and state the underlying land-use pattern.",
            "High-Density Mixed Commercial–Residential Zone (Mong Kok) — Congestion, Air/Noise Pollution & Crowding",
            [
                "Dense old mid-rise blocks with neon shopfronts on ground floors and apartments squeezed directly above",
                "Crowded narrow street canyon choked with red minibuses, taxis, delivery vans, and pedestrians",
            ],
            "Old inner-city unplanned mixed land use lacks buffer zones → incompatible commercial/traffic uses sit right beneath tight living quarters → traffic congestion, street-canyon air & noise pollution, heat trapping & poor open space.",
            "Evaluate Urban Renewal carefully: wholesale redevelopment solves decay & congestion, BUT gentrification raises rents and breaks working-class community networks compared with gentle rehabilitation.",
            "Mong Kok / Sham Shui Po / Yau Ma Tei, Kowloon",
        ),
        card(
            "pid-cp4-old-tenements", "CP4", "Paper 1", "Urban Decay & Renewal",
            "notes/assets/cp4/photo-hk-old-tenements-decay.jpg", "cp4-4-2-urban-problems",
            "Identify the urban problem shown in these ageing buildings and compare TWO URA urban renewal strategies to tackle it.",
            "Inner-City Urban Decay in Ageing Tenement Blocks (Tong Lau) — Rehabilitation vs. Redevelopment",
            [
                "Old low-rise concrete/brick tenements with stained facades, makeshift cages/signs & external pipes",
                "Ground-floor small workshops/shops crammed beneath ageing residential flats",
            ],
            "Ageing postwar buildings outlive structural/fire maintenance cycles while low-income residents cannot afford repairs → poor sanitation, subdivided flats, fire hazards & structural spalling.",
            "Contrast URA 4Rs: Redevelopment clears obsolete blocks for high-density modern housing (high cost/displacement) vs. Rehabilitation preserves affordable fabric & social ties when structure remains sound.",
            "Ma Tau Kok / To Kwa Wan / Sham Shui Po inner-city renewal districts",
        ),
        card(
            "pid-cp4-shatin", "CP4", "Paper 1", "Urban Decentralisation (New Towns)",
            "notes/assets/cp4/photo-shatin-new-town-hk.jpg", "cp4-4-4-hk-cases",
            "Identify the urban planning strategy illustrated here and evaluate its success vs. ONE remaining limitation in Hong Kong.",
            "Planned New Town Decentralisation (Sha Tin New Town along Shing Mun River)",
            [
                "Orderly high-rise public & private housing estates planned with wide river corridor & green buffers",
                "Clear spatial separation of housing zones from transport/commercial spines",
            ],
            "Government reclaimed shallow cove & straightened Shing Mun River to build self-contained New Town linked by MTR East Rail → relieved Kowloon overcrowding & improved housing space/greenery.",
            "Classic Paper 1 Evaluation: Self-containment partially failed—many New Town residents still commute daily into Kowloon/HK Island CBD for white-collar jobs, causing peak-hour East Rail / tunnel congestion & jobs–housing mismatch.",
            "Sha Tin, Tuen Mun, & Tseung Kwan O New Towns, Hong Kong",
        ),
        card(
            "pid-cp4-fringe-conflict", "CP4", "Paper 1", "Urban–Rural Fringe Conflict",
            "notes/assets/cp4/photo-hk-brownfield-fringe.jpg", "cp4-4-2-urban-problems",
            "Identify the land-use conflict shown along this urban margin and name TWO socio-environmental impacts.",
            "Urban–Rural Fringe Encroachment & Land-Use Conflict (Tin Shui Wai towers / construction vs. Wetlands)",
            [
                "High-rise New Town residential towers & active construction cranes directly abutting wetland fishponds",
                "Sharp spatial clash between intensive urban sprawl, bare cleared land, and sensitive ecology",
            ],
            "Urban land shortage pushes New Towns, roads, and construction/brownfield expansion outward into cheaper New Territories rural fringe → fragments wetlands/farmland, causes stormwater runoff, visual blight, and rises land prices driving out farming.",
            "In Tin Shui Wai / Northern Metropolis, evaluate how statutory wetland buffer zones (Hong Kong Wetland Park / Mai Po) & brownfield multi-storey consolidation reconcile housing supply with conservation.",
            "Tin Shui Wai / Hung Shui Kiu / Northwest New Territories urban–rural fringe",
        ),

        # ================= CP5 (6) =================
        card(
            "pid-cp5-harvester", "CP5", "Paper 1", "Farming Inputs & Commercial System",
            "notes/assets/cp5/harvester.jpg", "cp5-5-1-systems",
            "Classify the farming type shown here (capital vs labour; commercial vs subsistence; extensive vs intensive) and explain how technology overcomes labour scarcity.",
            "Capital-Intensive, Extensive Commercial Arable Farming (Mechanised Combine Harvesting)",
            [
                "Giant combine harvester operating over broad flat uniform grain fields",
                "Single operator harvesting huge crop acreage with minimal manual farmhands",
            ],
            "Sparse population & high rural wages make manual harvesting unviable → heavy capital investment in GPS/mechanised harvesters substitutes for scarce labour → huge output per worker over expansive flat fields.",
            "Watch Intensive vs Extensive: Southern California / prairies often have LOW labour/capital per HECTARE (extensive) OR high capital per hectare on specialty orchards, whereas combine grain cultivation relies on high capital per WORKER over vast acreage.",
            "US Great Plains wheat belt / Central Valley mechanised grain farms", "CP5 Teaching Photo",
        ),
        card(
            "pid-cp5-aqueduct", "CP5", "Paper 1", "Overcoming Arid Farming Constraints",
            "notes/assets/cp5/aqueduct.jpg", "cp5-5-3-socal",
            "Identify this physical infrastructure in California, explain why concrete lining is used, and state ONE downstream socio-environmental risk.",
            "Concrete-Lined Long-Distance Irrigation Aqueduct (Southern California)",
            [
                "Wide open trapezoidal concrete canal stretching straight across arid desert basin floor",
                "Smooth concrete walls cutting seepage along sandy porous desert soil",
            ],
            "Semi-arid Southern California lies in Sierra Nevada/Peninsular rain shadow (P < Ep) → state/federal aqueducts import snowmelt from northern wet mountains & Colorado River; concrete lining cuts seepage loss by >50%.",
            "Evaluation Trap: Open concrete canals STILL lose huge volumes to evaporation in hot desert air, disrupt river/delta ecosystems downstream, and over-irrigation of poorly drained basins causes secondary salinisation!",
            "California Aqueduct / All-American Canal, Imperial & San Joaquin Valleys", "CP5 Teaching Photo",
        ),
        card(
            "pid-cp5-furrow", "CP5", "Paper 1", "Irrigation Problems (Salinisation)",
            "notes/assets/cp5/furrow.jpg", "cp5-5-3-socal",
            "Identify this surface irrigation method and explain why overusing it in arid basins triggers soil salinisation.",
            "Open Furrow Surface Irrigation — High Evaporation Risk & Secondary Salinisation",
            [
                "Uncovered shallow water-filled channels flooding continuously between raised crop ridges",
                "Large exposed water surface open to strong dry sunlight and wind",
            ],
            "Excessive flood/furrow water percolates downward → raises the saline water table toward root zone → intense desert evapotranspiration (Ep > P) pulls groundwater upward by capillary action → water evaporates leaving toxic salt crust on topsoil.",
            "Contrast Furrow (flooding open trenches, huge evaporation/leaching waste) with Drip Irrigation (micro-tubes at roots: high water efficiency, minimal evaporation & lower salinisation risk).",
            "Imperial Valley / San Joaquin Valley traditional furrow fields, California", "CP5 Teaching Photo",
        ),
        card(
            "pid-cp5-drip", "CP5", "Paper 1", "Precision Water Management",
            "notes/assets/cp5/photo-drip-irrigation-field.jpg", "cp5-5-3-socal",
            "Identify this agricultural water-saving technology and give TWO environmental benefits over flood/sprinkler irrigation.",
            "Precision Drip (Trickle) Irrigation System",
            [
                "Black perforated micro-irrigation tubes laid precisely along crop plant rows",
                "Damp soil concentrated strictly around roots while inter-row earth stays dry",
            ],
            "Water delivers slowly drop-by-drop right into root zones → slashes surface evaporation, avoids waterlogging, stops water table rise, cuts secondary salinisation & lowers agricultural runoff pollution.",
            "Always add ONE limitation in evaluation: high installation/filter maintenance cost and pipe clogging from mineral salts make it difficult for poor subsistence Sahel smallholders without subsidies.",
            "California specialty farms & Israel / Xinjiang precision dryland farms",
        ),
        card(
            "pid-cp5-salinity", "CP5", "Paper 1", "Land Degradation in Irrigated Drylands",
            "notes/assets/cp5/salinity.jpg", "cp5-common-mistakes",
            "Identify the white surface crust degrading this farmland and outline the physical mechanism connecting P, Ep, and water table.",
            "Soil Salinisation (White Salt Crust from Capillary Rise when P < Ep)",
            [
                "Patchy powdery white salt crust coating dry bare cracked topsoil beside stunted crops",
                "Barren lifeless patches where osmotic stress killed vegetation",
            ],
            "Over-irrigation raises water table → under hot arid conditions (Potential Evapotranspiration Ep >> Precipitation P), evaporation pulls dissolved mineral salts upward through soil capillaries → salts accumulate in root zone/surface → toxic osmotic dehydration kills crops.",
            "Key Fix Distinction: Drip irrigation PREVENTS salinisation, whereas already salinised fields require sub-surface tile drainage + controlled freshwater flushing (leaching) + salt-tolerant crops.",
            "San Joaquin Valley & Salton Sea / Murray–Darling Basin irrigated lowlands", "CP5 Teaching Photo",
        ),
        card(
            "pid-cp5-stone-bunds", "CP5", "Paper 1", "Sahel Appropriate Technology",
            "notes/assets/cp5/photo-sahel-contour-stone-bunds.jpg", "cp5-5-2-sahel",
            "Identify this low-cost farming conservation method used across the Sahel and explain why it outperforms capital-intensive dams/aqueducts for local villagers.",
            "Contour Stone Bunds (Semi-Arid Soil & Water Conservation / Appropriate Technology)",
            [
                "Low rows of hand-stacked local field stones arranged along elevation contours",
                "Manual tools and community labour building simple permeable barriers on dry soil",
            ],
            "Rare intense Sahel storm rain washes thin bare soil away → stone lines laid along contours slow overland sheetwash velocity → water infiltrates into soil instead of flooding off → silt/manure trapped behind stones boosts crop yield.",
            "Always anchor 'Appropriate Technology': uses free local stones & community labour (affordable, maintainable, zero debt/external fuel), fitting Sahel LDC socio-economic conditions far better than expensive imported machinery.",
            "Burkina Faso, Mali, and Niger (Sahel region)",
        ),

        # ================= CP6 (4) =================
        card(
            "pid-cp6-rainforest-canopy", "CP6", "Paper 1", "Tropical Rainforest Climate",
            "notes/assets/cp6/photo-tropical-rainforest-canopy.jpg", "cp6-6-1-characteristics",
            "Identify this biome and convective weather pattern shown above it, and explain what drives daily afternoon rainfall.",
            "Tropical Rainforest Canopy & Convectional Cumulus Clouds (Hot-Wet Equatorial Climate)",
            [
                "Continuous unbroken dark green broadleaf evergreen forest carpet stretching to horizon",
                "Billowing afternoon cumulus clouds building directly out of canopy moisture",
            ],
            "Overhead equatorial sun heats forest daily (~27°C year-round, high solar angle) → massive evapotranspiration from dense trees pumps humidity skyward → rapid convectional uplift → adiabatic cooling → afternoon thunderstorms (>2,000 mm/yr).",
            "Rainforest generates up to ~50% of its own rainfall via canopy transpiration—clearing forest destroys this moisture recycling and triggers local drought!",
            "Amazon Basin / Congo Basin / Borneo–Sumatra Rainforest",
        ),
        card(
            "pid-cp6-buttress-roots", "CP6", "Paper 1", "Rainforest Adaptations",
            "notes/assets/cp6/photo-rainforest-buttress-roots.jpg", "cp6-6-2-structure",
            "Identify this prominent trunk structure and explain TWO climatic/soil factors that made such adaptation essential.",
            "Broad Plank Buttress Roots supporting tall emergent/canopy rainforest trees",
            [
                "Wide triangular fin-like woody flanges spreading out from lower trunk into shallow ground",
                "Smooth thin bark & dense upper shade overhead",
            ],
            "Hot wet conditions decompose litter & recycle nutrients almost instantly in the TOP ~10 cm of soil while heavy rain leaches lower layers → tree roots stay shallow near top nutrients → wide plank buttress roots anchor 40–50 m tall top-heavy emergent trunks against windthrow.",
            "Never claim buttress roots 'reach deep down to tap deep water/nutrients'—that is the exact opposite of reality (deep oxisol subsoils are nutrient-poor; surface roots maximize surface nutrient absorption & mechanical stability).",
            "Amazon / Kakamega / Danum Valley tropical rainforests",
        ),
        card(
            "pid-cp6-lianas", "CP6", "Paper 1", "Rainforest Vertical Stratification",
            "notes/assets/cp6/photo-rainforest-epiphytes-lianas.jpg", "cp6-6-2-structure",
            "Identify these woody climbing plants and explain the ecological competition driving their growth pattern.",
            "Woody Lianas (Climbing Vines) competing for Canopy Sunlight in Stratified Rainforest",
            [
                "Thick twisted cable-like woody vines coiling upward along massive host tree trunks",
                "Dark shaded understorey beneath dense multi-layered upper canopy",
            ],
            "Dense canopy (layers A & B) intercepts >95% of sunlight → deep shade starves floor plants → lianas root in soil nutrients on floor but climb up existing tall trunks rapidly without wasting energy growing massive thick trunks of their own.",
            "Distinguish LIANAS (rooted in soil, climb host trunks for light) vs EPIPHYTES (ferns/orchids rooted directly on high branches, absorbing rain/air moisture cleanly without soil roots) vs PARASITES.",
            "Tropical rainforests across Amazon, Borneo & West Africa",
        ),
        card(
            "pid-cp6-slash-burn", "CP6", "Paper 1", "Deforestation & Nutrient Cycle",
            "notes/assets/cp6/photo-slash-and-burn-clearing.jpg", "cp6-6-5-causes",
            "Identify this deforestation practice and use the Gersmehl Nutrient Cycle to explain why soil fertility collapses within 2–3 years.",
            "Slash-and-Burn Forest Clearing (Shifting Cultivation / Pasture & Plantation Clearing)",
            [
                "Chaotic strewn felled tree trunks & blackened charred stumps across bare cleared soil",
                "Intact rainforest wall standing abruptly behind the burned clearing",
            ],
            "70–80% of rainforest nutrients sit inside LIVING BIOMASS (not soil!) → felling & burning converts biomass into temporary soluble wood ash → crops thrive briefly → intense equatorial rainfall rapidly leaches soluble ash nutrients downward and erodes bare soil → soil turns sterile (closed → open leaky cycle).",
            "Connect directly to Gersmehl Circles: clearing shrinks BIOMASS circle, surges LITTER→SOIL transfer once via ash, then opens huge LEACHING/RUNOFF loss arrow out of the tiny SOIL circle!",
            "Amazon Frontier (Brazil/Colombia) & Kalimantan / Sarawak clearances",
        ),

        # ================= CP7 (4) =================
        card(
            "pid-cp7-glacier-retreat", "CP7", "Paper 1", "Climate Change Evidence",
            "notes/assets/cp7/photo-glacier-retreat-melt.jpg", "cp7-7-3-evidence",
            "Identify the global warming evidence documented here and explain how losing mountain land ice amplifies global sea-level rise.",
            "Mountain Glacier Retreat (Direct Cryospheric Evidence of Global Warming)",
            [
                "Receding glacier terminus far back up-valley above bare moraine gravel",
                "Dated historical ice-margin marker posts showing progressive multi-decade retreat",
            ],
            "Rising global temperatures increase net ablation (melting) over winter snow accumulation → land glaciers shrink and discharge meltwater to rivers & oceans → ADDS NEW WATER VOLUME to oceans (alongside ocean thermal expansion) + dark bare rock absorbs more SW heat (positive albedo feedback).",
            "Exam Distinction: Melting SEA ICE does NOT raise sea level (already floating by Archimedes' principle—it accelerates albedo warming), whereas melting LAND ICE (glaciers, Greenland, Antarctica) DOES raise sea level!",
            "Athabasca Glacier (Canada) & Tibetan/Himalayan glaciers",
        ),
        card(
            "pid-cp7-coral-bleaching", "CP7", "Paper 1", "Marine Ecological Impact",
            "notes/assets/cp7/photo-coral-bleaching.jpg", "cp7-7-9-physical",
            "Identify this marine impact of climate change and state TWO greenhouse-gas-driven ocean stressors hurting coral reefs.",
            "Coral Bleaching triggered by Ocean Warming (Marine Heatwaves) + Ocean Acidification",
            [
                "Stark bone-white calcium carbonate coral skeletons devoid of vibrant pigment",
                "Affected reef colonies spanning wide shallow tropical waters",
            ],
            "Warming oceans raise SST above coral thermal tolerance (~+1–2°C anomaly) → corals expel symbiotic zooxanthellae algae providing food & colour → turn stark white and starve; meanwhile absorbed oceanic CO2 lowers pH (ocean acidification), weakening CaCO3 skeleton growth.",
            "Distinguish ocean acidification (dissolved CO2 forming carbonic acid) from thermal bleaching (warming SST expelling symbiotic algae)—both harm coral reefs via distinct mechanisms.",
            "Great Barrier Reef (Australia) & Hong Kong Hoi Ha Wan / Tung Ping Chau shallow corals",
        ),
        card(
            "pid-cp7-tai-o-surge", "CP7", "Paper 1", "HK Local Climate Impacts",
            "notes/assets/cp7/photo-hk-tai-o-coastal-flooding.jpg", "cp7-7-22-hk-trends",
            "Explain why this Hong Kong coastal settlement suffers severe compound flooding and name ONE soft/adaptive measure used here.",
            "Tai O Low-Lying Coastal Village — Compound Vulnerability to Sea-Level Rise & Typhoon Storm Surge",
            [
                "Traditional timber/metal stilt houses built directly above a narrow low-lying tidal creek",
                "House floors hovering barely ~1–2 m above normal high-tide water level",
            ],
            "Long-term sea-level rise raises baseline tide height → intense Super Typhoons (Hato 2017, Mangkhut 2018) drive low-pressure uplift + onshore gale storm surge straight up Tai O creek + simultaneous heavy mountain rain runoff → severe flood inundation.",
            "Adaptation vs Mitigation: Building retractable flood barriers, raising stilts, and operating HKO storm-surge early warning/evacuation at Tai O are ADAPTATION (living with impacts), whereas cutting CO2 is MITIGATION.",
            "Tai O, Lantau Island (also Lei Yue Mun & Cheung Chau low-lying coast)",
        ),
        card(
            "pid-cp7-green-roof", "CP7", "Paper 1", "UHI & Climate Adaptation",
            "notes/assets/cp7/photo-green-roof-adaptation.jpg", "cp7-7-12-uhi",
            "Identify this urban adaptation strategy and explain BOTH its Urban Heat Island (UHI) cooling benefit and stormwater flood benefit.",
            "Extensive Urban Living Green Roof (Blue-Green Adaptation / Sponge City Design)",
            [
                "Continuous vegetated soil-mat layer covering a sweeping city-centre building rooftop",
                "Skylights & native hardy plants thriving over urban building structures",
            ],
            "1) UHI cooling: soil & plants raise albedo vs dark bitumen roofs + shade concrete + consume solar heat via latent evapotranspiration (lowering rooftop & canyon air temperature); 2) Flood mitigation: porous soil & roots intercept intense storm rainfall and delay peak discharge into drains.",
            "Evaluate scalability in Hong Kong: effective on new commercial/public buildings (WKCD / Science Park), BUT structural load limits, waterproofing costs, and tiny roof-to-wall ratios in HK's 40-storey residential towers restrict city-wide cooling alone.",
            "California Academy of Sciences / West Kowloon Cultural District / HK Public Housing Green Roofs",
        ),

        # ================= EP2 (6) =================
        card(
            "pid-ep2-stevenson-screen", "EP2", "Paper 2", "Weather Measurement",
            "notes/assets/ep2/photo-stevenson-screen-station.jpg", "ep2-1-insolation-budget",
            "Identify this meteorological instrument housing and explain THREE design features ensuring accurate air-temperature measurement.",
            "White Louvred Stevenson Screen measuring Shade Air Temperature ~1.2 m above grass",
            [
                "Elevated white wooden/plastic box raised on legs over grass",
                "Double-slatted slanted louvred sides allowing airflow while blocking direct sun",
            ],
            "1) White high-albedo paint reflects incoming shortwave solar radiation; 2) Slatted louvres allow free ambient air ventilation without direct rays striking thermometers; 3) Mounted ~1.2 m above short grass (avoiding hot concrete conduction) to capture true ambient air temp.",
            "Do NOT place a Stevenson screen on bare concrete pavement or roof asphalt—high ground heat emission skews true surface air temperature artificially upward!",
            "Hong Kong Observatory (HKO HQ, Tsim Sha Tsui) & Ta Kwu Ling rural weather station",
        ),
        card(
            "pid-ep2-cumulonimbus", "EP2", "Paper 2", "Precipitation Mechanics",
            "notes/assets/ep2/photo-cumulonimbus-anvil.jpg", "ep2-3-condensation-rainfall",
            "Identify this cloud genus & distinctive top shape, and outline the adiabatic temperature change driving torrential convectional rain.",
            "Cumulonimbus Cloud with Flat Anvil Top (Convectional Rainfall / Unstable Air)",
            [
                "Towering vertical cloud mass spreading out cleanly into a flat anvil shelf at top",
                "Dark flat rain-laden base hovering near the Lifting Condensation Level",
            ],
            "Intense summer insolation warms surface air → air becomes warmer/less dense than surroundings (unstable) → rises violently & expands → cools adiabatically at DALR (10°C/km) to dew point (condensation) → latent heat release fuels SALR ascent until reaching tropopause lid (spreading into anvil).",
            "Never write 'rising air cools because it gets closer to cold space or cold air mixes in'—EXPLAIN ADIABATIC COOLING (lower pressure aloft causes expanding air parcel to cool internally)!",
            "Summer afternoon heat-convection thunderstorms over Inland Pearl River Delta & Hong Kong",
        ),
        card(
            "pid-ep2-typhoon-satellite", "EP2", "Paper 2", "Tropical Cyclones (Typhoons)",
            "notes/assets/ep2/photo-typhoon-mangkhut-satellite.jpg", "ep2-8-tropical-cyclones",
            "Identify features A (clear central pinhole), B (dense surrounding ring), and C (curved arms) from this satellite image, and state the wind rotation hemisphere.",
            "Northern Hemisphere Mature Tropical Cyclone (Super Typhoon Mangkhut) — Calm Eye (A), Dense Eyewall (B), Anticlockwise Spiral Rainbands (C)",
            [
                "Circular cloudless central pinhole (Eye) surrounded by unbroken thick bright ring (Eyewall)",
                "Distinct anticlockwise inflowing spiral cloud arms proving Coriolis deflection to the right (N. Hemisphere)",
            ],
            "Warm ocean (>26.5°C to >50 m) feeds moist latent heat convergence ≥5° away from Equator (Coriolis force) → violent uplift in eyewall releases vast latent heat deepening central low pressure → air sinks slightly inside Eye (warm, calm, cloudless) while steepest PGF creates gale winds in eyewall.",
            "Paper 2 Key Traps: 1) Wind is CALM INSIDE THE EYE (steepest PGF & max winds occur in the EYEWALL, NOT eye!); 2) Typhoons do NOT form right at 0° Equator because Coriolis force is ZERO; 3) Typhoons weaken rapidly upon LANDFALL (latent heat moisture cut-off + surface friction).",
            "Super Typhoon Mangkhut (Sept 2018) & Typhoon Saola (Sept 2023) approaching Hong Kong",
        ),
        card(
            "pid-ep2-drought-cracked", "EP2", "Paper 2", "North China Droughts",
            "notes/assets/ep2/photo-drought-cracked-earth.jpg", "ep2-9-china-droughts",
            "Identify this hydro-climatic hazard symptom and explain TWO physical + TWO human causes behind severe droughts in North China.",
            "Severe Soil Moisture Deficit / Desiccation Cracking during Prolonged Meteorological & Agricultural Drought",
            [
                "Deep geometric mud polygons shrinking and splitting across dry bare soil/reservoir floor",
                "Complete absence of surface moisture or healthy green ground cover",
            ],
            "Physical: Delayed/weak Summer Monsoon (Onshore SE winds stall southward) + high spring/summer evaporation (Ep > P) + variable rainfall / El Niño. Human: Dense population & water-intensive wheat/industry over-extract rivers & aquifers + inefficient flood irrigation.",
            "Paper 2 Evaluation of SNWD (South–North Water Transfer): Relieves acute urban/industrial deficit in Beijing–Tianjin, BUT suffers huge evaporative losses, ecological river disruption & fails unless paired with demand-side water pricing & drip saving!",
            "North China Plain (Huang–Huai–Hai Basin: Beijing, Tianjin, Hebei, Shandong)",
        ),
        card(
            "pid-ep2-sandstorm-wall", "EP2", "Paper 2", "North China Sandstorms",
            "notes/assets/ep2/photo-sandstorm-dust-wall.jpg", "ep2-10-china-sandstorms",
            "Identify this spring meteorological hazard and explain why March–May is peak season in Northern China.",
            "Advancing Sandstorm / Dust Wall mobilized over dry bare arid ground",
            [
                "Towering turbulent wall of yellow-brown mineral dust rolling forward across the horizon",
                "Sharp dark front boundary heralding gusty wind arrival & plunging visibility",
            ],
            "Why Spring (Mar–May)? 1) Dry frozen winter soils thaw into loose bare powdery dust BEFORE summer monsoon rain arrives & BEFORE plants leaf out; 2) Intense spring heating triggers unstable vertical convection; 3) Steep pressure gradient ahead of strong dry cold fronts lifts dust upward and blasts SE across China.",
            "Key Exam Distinction: Sandstorms do NOT happen most in winter (ground stays frozen/snow-bound & calmer high centre) or summer (moist soils & full grass hold grains down); SPRING combines thawed dry loose dust + zero rain + strong cold-front winds!",
            "Gobi Desert / Hexi Corridor → Beijing–Tianjin–Hebei (Northern China)",
        ),
        card(
            "pid-ep2-shelterbelt", "EP2", "Paper 2", "Sandstorm & Desertification Control",
            "notes/assets/ep2/photo-straw-checkerboard-shelterbelt.jpg", "ep2-10-china-sandstorms",
            "Identify this vegetative mitigation strategy and state ONE strength + ONE serious ecological limitation in arid Northern China.",
            "Multi-Row Shelterbelt Windbreak Trees curbing Surface Wind Erosion & Dust Lifting",
            [
                "Parallel geometric belts of planted trees slicing at right angles across open farmland",
                "Protected calm micro-climate crop plots buffered between green tree rows",
            ],
            "Dense perpendicular tree crowns lift boundary-layer wind upward and increase aerodynamic roughness → cut near-surface wind velocity below threshold entrainment speed → stop soil deflation & sand creep.",
            "Paper 2 Evaluation (Three-North Shelterbelt): High effectiveness where groundwater supports hardy native shrubs, BUT planting thirsty fast-growing exotic monocultures in <250 mm dry steppes over-extracts scarce groundwater, leading to 'aged dying forests' and worse desertification!",
            "Three-North Shelterbelt Forest Program & Horqin / Mu Us Sandy Lands, China",
        ),
    ]
    return cards


def main() -> None:
    credits = load_credits()
    enrichments = enrich_galleries(credits)

    idx_path = NOTES_DIR / "index.json"
    idx_data = json.loads(idx_path.read_text(encoding="utf-8"))

    # Process every target module
    mod_map = {m["code"]: m for m in idx_data["modules"]}
    for code in ("CP1", "CP2", "CP3", "CP4", "CP5", "CP6", "CP7", "EP1", "EP2"):
        mod_path = MODULES_DIR / f"{code.lower()}.json"
        mod_data = json.loads(mod_path.read_text(encoding="utf-8"))
        notes_list = mod_data["notes"]

        # 1. Special restoration for ep1-geol-features
        if code == "EP1":
            for n in notes_list:
                if n["id"] == "ep1-geol-features":
                    restore_ep1_geol_features(n, credits)

        # 2. Additive gallery enrichments (idempotent by src deduplication)
        mod_enrich = enrichments.get(code, {})
        for n in notes_list:
            adds = mod_enrich.get(n["id"], [])
            if adds:
                gal = n.setdefault("gallery", [])
                by_src = {g["src"]: g for g in gal}
                for item in adds:
                    assert (ROOT / item["src"]).is_file(), f"Missing image asset: {item['src']}"
                    if item["src"] in by_src:
                        by_src[item["src"]]["caption"] = item["caption"]
                        by_src[item["src"]]["credit"] = item["credit"]
                    else:
                        gal.append(item)
                        by_src[item["src"]] = item

        # 3. Recompute accurate singular counts from gallery + inline figures
        for n in notes_list:
            n["counts"] = compute_counts(n)

        mod_path.write_text(json.dumps(mod_data, ensure_ascii=False) + "\n", encoding="utf-8")

        # Update index.json entry for this module
        m_idx = mod_map[code]
        m_idx["notes"] = [update_index_entry(n) for n in notes_list]
        m_idx["noteCount"] = len(notes_list)
        m_idx["figureCount"] = sum(sum(n["counts"].values()) for n in notes_list)

    idx_data["totalNotes"] = sum(m["noteCount"] for m in idx_data["modules"])
    idx_data["totalFigures"] = sum(m["figureCount"] for m in idx_data["modules"])
    idx_path.write_text(json.dumps(idx_data, ensure_ascii=False) + "\n", encoding="utf-8")

    # 4. Write notes/photo-id.json and verify all asset files & note references
    photo_cards = build_photo_id_cards(credits)
    all_note_ids = {n["id"] for m in idx_data["modules"] for n in m["notes"]}
    seen_card_ids = set()
    for c in photo_cards:
        assert c["id"] not in seen_card_ids, f"Duplicate card ID: {c['id']}"
        seen_card_ids.add(c["id"])
        assert (ROOT / c["src"]).is_file(), f"Missing photo-id asset: {c['src']}"
        assert c["noteId"] in all_note_ids, f"Invalid noteId: {c['noteId']}"

    pid_payload = {
        "total": len(photo_cards),
        "modules": ["CP1", "CP2", "CP3", "CP4", "CP5", "CP6", "CP7", "EP1", "EP2"],
        "cards": photo_cards,
    }
    pid_path = NOTES_DIR / "photo-id.json"
    pid_path.write_text(json.dumps(pid_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    # 5. Update notes/README.md deterministically (module counts, total line, and photo credit table)
    readme_path = NOTES_DIR / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    for m in idx_data["modules"]:
        code = m["code"]
        readme = re.sub(
            rf"(- \*\*{re.escape(code)} — [^:]+:\*\* )\d+ notes, \d+ visual figures \(`notes/modules/{re.escape(code.lower())}\.json`\)",
            rf"\g<1>{m['noteCount']} notes, {m['figureCount']} visual figures (`notes/modules/{code.lower()}.json`)",
            readme,
        )
        # Also match "**: 16 notes" format (bold ends after title)
        readme = re.sub(
            rf"(- \*\*{re.escape(code)} — [^*]+\*\*: )\d+ notes, \d+ visual figures \(`notes/modules/{re.escape(code.lower())}\.json`\)",
            rf"\g<1>{m['noteCount']} notes, {m['figureCount']} visual figures (`notes/modules/{code.lower()}.json`)",
            readme,
        )
    readme = re.sub(
        r"\*\*Total:\*\* \d+ study notes across \d+ modules, illustrated with \d+ diagrams, maps, and real-world photographs\.",
        f"**Total:** {idx_data['totalNotes']} study notes across {len(idx_data['modules'])} modules, illustrated with {idx_data['totalFigures']} diagrams, maps, and real-world photographs.",
        readme,
    )

    # Rebuild Photograph Credits table deterministically from photo_credits.json
    rows = []
    for key in sorted(credits):
        v = credits[key]
        ct = v.get("commons_title") or key
        su = v.get("source_url") or ""
        au = v.get("author") or "Wikimedia Commons"
        lic = v.get("license") or "CC"
        src_col = f"[{ct}]({su}) — {au}" if su else au
        rows.append(f"| `{v['path']}` | {src_col} | {lic} |")
    credit_block = (
        "## Photograph Credits (Wikimedia Commons / NASA Public Domain)\n\n"
        "| File | Source & Author | License |\n"
        "|---|---|---|\n"
        + "\n".join(rows)
        + "\n"
    )
    readme = re.sub(
        r"## Photograph Credits \(Wikimedia Commons / NASA Public Domain\)[\s\S]*\Z",
        credit_block,
        readme,
    )
    readme_path.write_text(readme, encoding="utf-8")

    # Summary output
    per_mod = ", ".join(f"{m['code']}={m['noteCount']}/{m['figureCount']}" for m in idx_data["modules"])
    per_pid = {}
    for c in photo_cards:
        per_pid[c["module"]] = per_pid.get(c["module"], 0) + 1
    print(f"NOTES_UPDATED: Total={idx_data['totalNotes']} notes, {idx_data['totalFigures']} figures ({per_mod})")
    print(f"PHOTO_ID_BUILT: {len(photo_cards)} cards -> {per_pid}")


if __name__ == "__main__":
    main()
