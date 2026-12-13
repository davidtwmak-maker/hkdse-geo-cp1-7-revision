#!/usr/bin/env python3
"""
Idempotently injects comprehensive HKDSE Paper 2 (EP1 Dynamic Earth & EP2 Weather & Climate)
flashcards, reference matrices, compare pairs, case drills, spot-the-trap cards, answer upgrades,
and timed workouts into data.enc.json while preserving the exact existing PBKDF2 salt & iterations
so mc/mc.enc.json and saved student unlock keys remain compatible.

Passcode is supplied via GEO_PASSCODE environment variable or CLI arg[1] (never hardcoded).
"""
from __future__ import annotations

import base64
import hashlib
import json
import os
import secrets
import sys
from pathlib import Path
from cryptography.hazmat.primitives.ciphers.aead import AESGCM

ROOT = Path(__file__).resolve().parent.parent
DATA_ENC_PATH = ROOT / "data.enc.json"


def derive_key(passcode: str, salt: bytes, iterations: int) -> bytes:
    norm = passcode.strip().lower().encode("utf-8")
    if not norm:
        raise ValueError("Passcode cannot be empty.")
    return hashlib.pbkdf2_hmac("sha256", norm, salt, iterations, dklen=32)


def ep1_ep2_payload() -> dict:
    # Exact matching headers used in existing CP1-CP7 Booklet 1 & Booklet 2 matrices
    concepts_headers = [
        "Core Topic",
        "Key Terms & Classifications",
        "Exact Process / Mechanism (→)",
        "Classic DBQ Trap / Distinction",
    ]
    eval_headers = [
        "Measure Type",
        "Specific Examples",
        "Key Merits (How It Helps)",
        "Limitations & Side-Effects",
        "Exam Condition / Case",
    ]

    # ---------------- FLASHCARDS (32 total: 16 EP1 + 16 EP2) ----------------
    ep1_concept_cards = [
        {
            "uid": "ep1-c-1",
            "booklet": "concepts",
            "cp": "EP1",
            "num": 57,
            "tag": "EP1 — HK ROCK DISTRIBUTION (1/8)",
            "frontTitle": "HONG KONG ROCK TYPES\n& SPATIAL DISTRIBUTION",
            "frontQ": "State HK's rock proportions (~85% igneous, sedimentary, marble) and trace how the rock cycle links HK's formations.",
            "name": "HK Rock Proportions & Rock Cycle",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Volcanic tuff (~48% — Tai Mo Shan, Sai Kung, Lantau) + intrusive granite (~30% — Kowloon, N. HK Island, Tuen Mun, Cheung Chau) = ~78–85% igneous (~140 Ma Mesozoic caldera activity). Sedimentary rocks (~10% — NE NT, Tung Ping Chau, Bluff Head). Metamorphic marble (<1% — Yuen Long–Tuen Mun NWNT, buried under alluvium).",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Claiming granite builds HK's tallest mountains — WRONG! Fine-grained compact volcanic tuff resists erosion better and forms Tai Mo Shan (957 m) & Lantau Peak (934 m), while coarsely jointed granite weathers deeply into lower undulating hills & basins.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Always pair rock type with crystal grain size + joint spacing + named HK region (never say 'in Hong Kong generally').",
                },
            ],
        },
        {
            "uid": "ep1-c-2",
            "booklet": "concepts",
            "cp": "EP1",
            "num": 58,
            "tag": "EP1 — INTRUSIVE vs EXTRUSIVE (2/8)",
            "frontTitle": "GRANITE vs TUFF\n& INTRUSIVE DYKES",
            "frontQ": "Compare cooling rate, texture & erosion resistance of HK granite, volcanic tuff & mafic dykes (e.g. Silvermine Bay).",
            "name": "Granite, Volcanic Tuff & Dykes",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Granite cools SLOWLY underground as a batholith → large interlocking crystals + perpendicular cooling/unloading joints (exposed later by denudation, e.g. Lion Rock). Tuff = consolidated fine volcanic ash (compact & resistant). Mafic/basaltic dykes inject vertically into fractures and cool fast into fine-grained rock MORE resistant than coarse granite host rock.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Ignoring differential erosion on dykes: at Silvermine Bay & Tsing Yi, headlands survive because fine-grained dykes outlive surrounding weathered granite (bays), NOT because granite is hard.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "State Cross-Cutting Relationships: an intrusive dyke is always YOUNGER than the granite or tuff host rock it cuts.",
                },
            ],
        },
        {
            "uid": "ep1-c-3",
            "booklet": "concepts",
            "cp": "EP1",
            "num": 59,
            "tag": "EP1 — SEDIMENTARY GEOPARK (3/8)",
            "frontTitle": "SEDIMENTARY ROCKS:\nTUNG PING CHAU, LCC & BLUFF HEAD",
            "frontQ": "Contrast rock age, bedding angle & key landforms at Tung Ping Chau, Lai Chi Chong & Devil's Fist (Bluff Head).",
            "name": "NE New Territories Sedimentary Coast",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Chain: weathering → transport → horizontal deposition → compaction → cementation. Tung Ping Chau (youngest Cenozoic ~55–65 Ma): ~20° gently dipping thin calcareous siltstone + tough silica chert interbed (Long Lok Shui) → wave-cut platforms & notches. Lai Chi Chong: folding + volcanic ashfall → tuffaceous sandstone. Bluff Head (oldest Devonian ~400 Ma): folding tilted sandstone ~90° vertical → differential erosion along vertical bedding + wave undercutting = Devil's Fist.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Calling Long Lok Shui a 'volcanic dyke' or Devil's Fist 'granite joints' — Long Lok Shui is a sedimentary CHERT interbed within siltstone; Devil's Fist is vertically FOLDED Devonian sandstone.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Include all 4 steps for Devil's Fist: horizontal sedimentation → compressional folding → subaerial bedding erosion → marine wave undercutting ('wrist').",
                },
            ],
        },
        {
            "uid": "ep1-c-4",
            "booklet": "concepts",
            "cp": "EP1",
            "num": 60,
            "tag": "EP1 — METAMORPHIC MARBLE (4/8)",
            "frontTitle": "BURIED MARBLE KARST\nIN NW NEW TERRITORIES",
            "frontQ": "How did Yuen Long–Tuen Mun marble form, WHY is it hidden under flat land, and what engineering hazard results?",
            "name": "Metamorphism & Buried Marble Karst",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Heat & pressure from Mesozoic granitic intrusions recrystallised Carboniferous limestone → marble. Weakly acidic rainwater (H₂O + CO₂ → carbonic acid) dissolves CaCO₃ rapidly along marble joints → underground solution cavities, caves & sinkholes (karst). Later river alluvium buried the uneven karst beneath flat plain topography.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "'Yuen Long is flat so it is safe and cheap to build on' — WRONG! Flat Quaternary alluvium hides steep pinnacle/cavity marble bedrock underneath → sudden sinkhole collapse & differential settlement unless deep piling reaches sound rock.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Cite Statutory 'Scheduled Area No. 2' (CEDD GCO Pub 2/90) + real sites: Yuen Long, Tuen Mun, Tung Chung & Ma On Shan.",
                },
            ],
        },
        {
            "uid": "ep1-c-5",
            "booklet": "concepts",
            "cp": "EP1",
            "num": 61,
            "tag": "EP1 — NE–SW FAULTS IN HK (5/8)",
            "frontTitle": "FAULT ZONES:\nVALLEYS, SETTLEMENT & TUNNELS",
            "frontQ": "Why do HK's valleys & channels run NE–SW, and why are fault zones BOTH attractive corridors AND construction hazards?",
            "name": "HK Fault Alignment & Urban Impacts",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Major strike-slip & thrust faults in HK trend predominantly NE–SW (e.g. Tolo Channel, Shing Mun Fault, San Tin Fault) plus NW–SE cross-faults. Crushed, shattered rock in fault zones allows deeper groundwater percolation → accelerated weathering & fluvial erosion excavate straight narrow valleys & sea channels.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Treating fault valleys as purely beneficial flat land: the SAME crushed fractured water-bearing rock causes high tunnel groundwater inflow, cave-ins & deeper slope weathering (e.g. CKR crosses 7 fault zones; West Drainage Tunnel crosses 8 faults).",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Always argue BOTH sides of fault zones: attract reservoirs/New Towns/highways (Sha Tin) while raising foundation, seepage & slope-stabilisation costs.",
                },
            ],
        },
        {
            "uid": "ep1-c-6",
            "booklet": "concepts",
            "cp": "EP1",
            "num": 62,
            "tag": "EP1 — PHYSICAL WEATHERING (6/8)",
            "frontTitle": "SHEETING vs BLOCK DISINTEGRATION\nvs EXFOLIATION vs SALT CRYSTALLISATION",
            "frontQ": "Distinguish HK's 4 physical weathering items & HK examples — WHY do candidates lose marks on honeycomb pits?",
            "name": "Physical Weathering Form vs Process",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "(1) Sheeting: pressure release / unloading as overburden erodes → surface-parallel curved slabs in GRANITE (Po Toi Island, Buddha's Hand Rock, Cheung Chau). (2) Block disintegration: joint-controlled breakdown into angular slices in GRANITE (Bread Rock, Castle Peak). (3) Exfoliation: thermal expansion/contraction peeling thin shells on TUFF boulders (Pineapple Bun Rock, Sharp Island). (4) Salt crystallisation: sea spray evaporates → growing salt crystals pry mineral grains → HONEYCOMB surface (Cheung Chau, Lamma).",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "HKEAA 2024 Q1(c) Trap: 'Honeycomb' is the FORM, NOT the PROCESS — write SALT CRYSTALLISATION when asked for the process (and never write 'tafoni')! Also never assign Buddha's Hand Rock to block disintegration or Pineapple Bun Rock to granite pressure release.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Check command words strictly: 'process' → mechanism (salt crystallisation / pressure release / thermal expansion); 'form' → appearance (honeycomb / sheeting / tor).",
                },
            ],
        },
        {
            "uid": "ep1-c-7",
            "booklet": "concepts",
            "cp": "EP1",
            "num": 63,
            "tag": "EP1 — TORS & BADLANDS (7/8)",
            "frontTitle": "SPHEROIDAL WEATHERING, TORS\n& CASTLE PEAK BADLANDS",
            "frontQ": "Explain the 2-stage formation of HK granite tors (Amah Rock) and WHY bare granite slopes erode into badlands.",
            "name": "Chemical Weathering, Tors & Badlands",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Hot humid climate speeds hydrolysis (feldspar + water → soft kaolin clay + sandy grus) and oxidation (iron rusts pink-brown). Stage 1 (Subsurface): rainwater infiltrates orthogonal joints → corners weather fastest (3 faces) → rounded corestones remain inside deep regolith. Stage 2 (Denudation): slope erosion strips loose grus exposing tors (Amah Rock, Lion Rock, Rhino Rock). If fire/cutting removes vegetation: winter drying cracks soil → heavy summer rain drives rainsplash → sheetwash → rills (<30 cm) → deep gullies (>30 cm) → badlands (Castle Peak, Tai Lam).",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Thinking weathering = erosion or claiming badlands form solely by wind: badlands in HK are WATER-eroded on deeply weathered coarse granite regolith after vegetation loss.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Quote the complete chain: subsurface hydrolysis/spheroidal rounding → exhumation by erosion → tor; or bare regolith → rainsplash → sheetwash → rill → gully → badlands.",
                },
            ],
        },
        {
            "uid": "ep1-c-8",
            "booklet": "concepts",
            "cp": "EP1",
            "num": 64,
            "tag": "EP1 — MASS MOVEMENT & FoS (8/8)",
            "frontTitle": "FACTOR OF SAFETY (FoS)\n& HONG KONG LANDSLIDES",
            "frontQ": "Use Shear Stress (τ), Shear Strength (τf) & Factor of Safety (FoS = τf ÷ τ) to explain HK storm-triggered slope failures.",
            "name": "Slope Stability & Landslide Mechanics",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Slope stays stable when FoS = τf ÷ τ > 1.0; failure happens when FoS < 1.0 (Shear Stress > Shear Strength). Heavy typhoon/trough rain infiltrates deep weathered regolith → (1) adds water weight (↑ τ) and (2) raises pore-water pressure pushing soil grains apart (↓ grain friction & cohesion → ↓↓ τf). Steep cut/fill slopes (>30°), toe undercutting & blocked drains leave an upslope bare SCAR and downslope SCREE/debris fan.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Saying rain only 'makes soil heavier' — the dominant trigger in HK weathered saprolite is rising PORE-WATER PRESSURE slashing effective friction (shear strength τf)!",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Anchor with real HK disasters: 1972 Po Shan Road (fill slope, 67 deaths), 1976 Sau Mau Ping (18 deaths), 1995 Fei Tsui Road (cut slope, 25,000 t debris).",
                },
            ],
        },
    ]

    ep1_eval_cards = [
        {
            "uid": "ep1-e-1",
            "booklet": "eval",
            "cp": "EP1",
            "num": 57,
            "tag": "EP1 — HARD SLOPE MEASURES (1/8)",
            "frontTitle": "SOIL NAILS, RETAINING WALLS\n& SHOTCRETE PROTECTION",
            "frontQ": "How do soil nails, retaining walls & shotcrete raise FoS, and what are their environmental/maintenance drawbacks?",
            "name": "Hard Slope Stabilisation Measures",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Soil nails anchor loose weathered regolith deep into sound bedrock (directly ↑ shear strength τf); retaining walls/gabions support toe weight; rock bolts pin jointed volcanic rockblocks; shotcrete seals cracks fast to block rainwater infiltration.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "High capital & drilling cost on steep vegetated slopes; impermeable shotcrete creates unsightly 'grey walls', kills habitats, triggers UHI heat & can trap hidden groundwater pressure if weep holes block → catastrophic blowout.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Essential for high-consequence man-made slopes behind roads & housing (e.g. Ho Man Tin, Mid-Levels), ONLY when paired with surface/subsurface drainage & vegetative aesthetic finishes.",
                },
            ],
        },
        {
            "uid": "ep1-e-2",
            "booklet": "eval",
            "cp": "EP1",
            "num": 58,
            "tag": "EP1 — SLOPE DRAINAGE (2/8)",
            "frontTitle": "U-CHANNELS, WEEP HOLES\n& HORIZONTAL SUBSURFACE DRAINS",
            "frontQ": "WHY is drainage critical in every HK slope upgrade even when soil nails are installed?",
            "name": "Surface & Subsurface Slope Drainage",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Concrete stepped U-channels intercept overland runoff before infiltration; weep holes & deep horizontal drains bleed trapped groundwater cleanly → keep pore-water pressure low (protecting shear strength τf) and water weight low (limiting τ).",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Fallen leaves, litter & silt easily clog drainage channels/weep holes; extreme rainfall (>100 mm/h) still overflows surface channels if routine inspection & clearance lag on private slopes.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Indispensable lowest-regret foundation of HK slope engineering — maintenance & scheduled inspection determine long-term FoS performance.",
                },
            ],
        },
        {
            "uid": "ep1-e-3",
            "booklet": "eval",
            "cp": "EP1",
            "num": 59,
            "tag": "EP1 — BIO-ENGINEERING (3/8)",
            "frontTitle": "HYDROSEEDING, VEGETATION COVER\n& SOFT SLOPE BIO-ENGINEERING",
            "frontQ": "Evaluate planting vegetation/hydroseeding & check dams against steep granitic cut slopes & badlands.",
            "name": "Soft Slope & Badland Rehabilitation",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Foliage intercepts raindrops (stops rainsplash); fibrous roots bind shallow regolith & raise soil cohesion (↑ τf); transpiration lowers moisture; improves aesthetics & biodiversity cleanly (used in Castle Peak badlands + green-slope retrofits).",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Plant roots only strengthen top ~1–2 m (useless against deep rotational slip surfaces in thick saprolite or heavy saturated fill slopes); heavy mature trees on >35° slopes add surcharge weight & wind-throw leverage!",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Effective for surface erosion control (Castle Peak gullies) and mild gradients or over soil-nail grids, NEVER sufficient alone on steep high-risk slopes above buildings.",
                },
            ],
        },
        {
            "uid": "ep1-e-4",
            "booklet": "eval",
            "cp": "EP1",
            "num": 60,
            "tag": "EP1 — GEO & LPMitP GOVERNANCE (4/8)",
            "frontTitle": "GEO, LPMitP, SLOPE CATALOGUE\n& NON-STRUCTURAL MEASURES",
            "frontQ": "Evaluate HK's post-1972 institutional system (GEO, LPMitP, Landslip Warning, Flexible Barriers) in cutting fatalities.",
            "name": "GEO LPMitP & Non-Structural Measures",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Geotechnical Engineering Office (GEO, 1977) + Landslip Prevention & Mitigation Programme (LPMitP) systematically catalogue & retrofit ~60,000 slopes by risk + install flexible debris-resisting barriers on natural terrain + HKO Landslip Warnings cut HK deaths sharply since 1970s.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Zero fatalities ≠ zero risk: climate-driven extreme black rainstorms (e.g. Sept 2023 Yiu Hing Road) trigger natural-terrain debris flows above urban estates; private slope owners often delay costly mandatory Dangerous Hillside Order repairs.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Requires combining structural LPMitP retrofits + natural-terrain debris barriers + strict statutory maintenance enforcement on private lots + early warning evacuation.",
                },
            ],
        },
        {
            "uid": "ep1-e-5",
            "booklet": "eval",
            "cp": "EP1",
            "num": 61,
            "tag": "EP1 — MARBLE FOUNDATIONS (5/8)",
            "frontTitle": "BUILDING ON BURIED MARBLE\n(SCHEDULED AREA NO. 2)",
            "frontQ": "Evaluate foundation engineering solutions used to build high-rises safely over karstic marble in Yuen Long & Tung Chung.",
            "name": "Marble Karst Foundation Engineering",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Strict deep borehole GI (Area No. 2) maps cavity depth; Buoyancy Raft Foundations float loads in upper soil stratum avoiding deep marble cavities; Shaft-Grouted Barrettes inject cement grout along pile perimeter + grouting voids restore bearing strength cleanly.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Extreme construction time & cost escalation (variable marble rockhead from 20 m to >100 m beneath West Rail/Wang Fu Court/Long Ching Estate); undetected overhangs risk differential settlement; public housing height/density often capped lower.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Feasible for strategic NDAs (Northern Metropolis/Tung Chung) ONLY after dense pre-construction site investigation, Scheduled Area statutory vetting & adaptive pile design.",
                },
            ],
        },
        {
            "uid": "ep1-e-6",
            "booklet": "eval",
            "cp": "EP1",
            "num": 62,
            "tag": "EP1 — FAULT TUNNEL ENGINEERING (6/8)",
            "frontTitle": "TUNNELLING & URBAN BUILDING\nACROSS HK FAULT ZONES",
            "frontQ": "Evaluate how HK engineers cross NE–SW fault valleys & shattered rock zones (CKR, West Drainage Tunnel) vs avoiding them.",
            "name": "Fault-Zone Tunnelling & Cavern Measures",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Pilot probe drilling ahead of TBM detects shattered wet zones; high-pressure pre-grouting seals fractures (cuts water inflow up to 150 L/min in West Drainage Tunnel); heavy steel ribs, shotcrete & rock bolts stabilise Q=0.03 crushed fault rock under Central Kowloon Route (7 faults).",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Slows excavation, skyrockets cost & risks surface groundwater drawdown causing nearby building settlement; shallow linear valleys along faults remain flood & deep-weathering zones.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Strategic alignments can cross faults safely with probe-and-grout engineering, while underground Rock Caverns (Sewage/Service Reservoirs) purposefully site inside SOLID, un-faulted granite instead.",
                },
            ],
        },
        {
            "uid": "ep1-e-7",
            "booklet": "eval",
            "cp": "EP1",
            "num": 63,
            "tag": "EP1 — RECLAMATION vs CAVERNS (7/8)",
            "frontTitle": "COASTAL RECLAMATION vs\nROCK CAVERN DEVELOPMENT",
            "frontQ": "Compare coastal reclamation vs rock cavern relocation as human responses to HK's shortage of flat land (~75% hilly relief).",
            "name": "Reclamation vs Underground Caverns",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Reclamation creates large flat prime coastal corridors (Central–Wan Chai, Kai Tak, HKIA) & reuses local rock-fill / sorted C&D fill. Rock caverns exploit HK's strong granite hills for NIMBY facilities (Stanley Sewage, Sha Tin Cavern) freeing valuable surface housing land.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Reclamation requires slow soft marine-mud consolidation/surcharging, raises storm-surge exposure, damages marine habitats (Chinese White Dolphins) & is barred inside Victoria Harbour (Protection of the Harbour Ordinance). Caverns cost more initially & suit utilities, not homes.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Use targeted reclamation outside Victoria Harbour using non-dredged deep cement mixing ONLY paired with cavern relocation (sewage/archives) & brownfield consolidation.",
                },
            ],
        },
        {
            "uid": "ep1-e-8",
            "booklet": "eval",
            "cp": "EP1",
            "num": 64,
            "tag": "EP1 — UNESCO GEOPARK ZONING (8/8)",
            "frontTitle": "HK UNESCO GLOBAL GEOPARK\nZONING & GEOTOURISM",
            "frontQ": "Evaluate opening fragile geological landforms (High Island columns, Tung Ping Chau) to geotourism under 3-tier zoning.",
            "name": "Geopark Conservation vs Geotourism",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Non-extractive economic income (boat tours, local Sai Kung hospitality) & public geo-education; 3-tier zoning protects fragile Core Zones (boat sightseeing, landing discouraged) while concentrating visitor centres & trails inside high-capacity Integrated Zones.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Geological landforms are NON-RENEWABLE heritage: excessive footfall on fragile Tung Ping Chau siltstone ledges or rock hammering/littering causes irreversible damage when carrying capacity is exceeded during holidays.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Sustainable geotourism succeeds ONLY when ferry quotas/carrying capacity, Core-Zone restrictions, boardwalk barriers & active ranger policing are strictly enforced.",
                },
            ],
        },
    ]

    # ---------------- EP2 FLASHCARDS (8 concepts + 8 eval) ----------------
    ep2_concept_cards = [
        {
            "uid": "ep2-c-1",
            "booklet": "concepts",
            "cp": "EP2",
            "num": 65,
            "tag": "EP2 — INSOLATION & BUDGET (1/8)",
            "frontTitle": "SOLAR ANGLE, RADIATION BUDGET\n& LATITUDINAL HEAT BALANCE",
            "frontQ": "WHY are low latitudes hotter than poles (give 3 reasons)? Trace the 100% incoming SW → LW counter-radiation & <38° surplus.",
            "name": "Insolation & Earth's Heat Budget",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "High sun angle (~90°) at Tropics concentrates insolation on small area, cuts atmospheric attenuation path & keeps ocean/forest albedo low (inverse at oblique poles: wide spread + thick air path + high snow albedo ~80%). Of 100% incoming SW: ~30% reflected, ~23% absorbed by air/clouds, ~47% heats ground → surface emits LW → GHGs (H₂O, CO₂) absorb LW & emit COUNTER-RADIATION downward. Net radiation surplus (<38° N/S) vs deficit (>38°) is balanced ~80% by winds & ~20% by ocean currents.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Claiming poles are cold because they are farther from the Sun (~0.004% diff — negligible!) OR saying CO₂ reflects shortwave heat! GHGs transmit incoming SW and trap outgoing terrestrial LW.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Account for cloud cover cleanly: thick clouds reflect SW by day (lower Tmax) AND trap LW counter-radiation by night (higher Tmin → smaller diurnal range than deserts).",
                },
            ],
        },
        {
            "uid": "ep2-c-2",
            "booklet": "concepts",
            "cp": "EP2",
            "num": 66,
            "tag": "EP2 — TEMPERATURE CONTROLS (2/8)",
            "frontTitle": "CONTINENTALITY, ALTITUDE,\nOCEAN CURRENTS & UHI",
            "frontQ": "WHY does coastal Qingdao have a smaller annual range than inland Urumqi, and why is Tai Mo Shan colder than TST?",
            "name": "Temperature Controls & Lapse Rates",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "1) Altitude: atmosphere is heated from BELOW by ground LW & conduction → temperature drops with height at ELR ~6.5°C/km (lower air density traps less LW aloft). 2) Continentality (Maritime vs Continental): water has high specific heat capacity, mixes deeper & transmits radiation deeper → coasts warm/cool slowly (Qingdao range ~26°C) while inland rocks/sand heat & cool violently fast (Urumqi ~39°C range). 3) Currents: warm currents warm adjacent coasts; cold currents chill & stabilise air.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Saying high mountains are colder because air is thinner 'above the sun' or closer to cold space — air cools upward mainly because distance from the LW-emitting Earth surface increases & thinner air holds fewer GHGs/dust!",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "On local HK questions, pair Tai Mo Shan elevation drop (~6°C cooler than sea level) with urban UHI in Kowloon/TST (concrete heat storage, low evap, street canyons, waste heat).",
                },
            ],
        },
        {
            "uid": "ep2-c-3",
            "booklet": "concepts",
            "cp": "EP2",
            "num": 67,
            "tag": "EP2 — WINDS & ITCZ BELTS (3/8)",
            "frontTitle": "TRI-CELLULAR MODEL, CORIOLIS\n& ITCZ PRESSURE BELT SHIFT",
            "frontQ": "Trace air circulation across Hadley, Ferrel & Polar cells and explain how Earth's tilt shifts the ITCZ & rain belts seasonally.",
            "name": "Planetary Winds & Pressure Belts",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "PGF pulls air from High → Low; Coriolis deflects moving air RIGHT in NH, LEFT in SH (zero at 0° Equator!). Equator (0°, ITCZ Low): intense heating → rising moist air → convectional rain → upper poleward flow cools & sinks at ~30° Subtropical High (dry deserts) → returns as NE/SE Trade Winds (Hadley Cell). ~30° High → Westerlies converge with Polar Easterlies at ~60° Subpolar Low (Frontal Polar Front) → Polar High (90°). Tilt (23.5°) shifts overhead sun & ITCZ north in July, south in January.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Naming winds by where they blow TOWARDS — wind is ALWAYS named by where it blows FROM (e.g. NE Trades blow FROM NE towards SW)! Subtropical 30° High is dry due to SUBSIDING air compression warming, NOT distance from sea.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "At ~30°–40° Mediterranean climates, winter equatorward ITCZ shift brings wet onshore Westerlies; summer poleward shift brings dry Subtropical High subsidence.",
                },
            ],
        },
        {
            "uid": "ep2-c-4",
            "booklet": "concepts",
            "cp": "EP2",
            "num": 68,
            "tag": "EP2 — CONDENSATION & RAINFALL (4/8)",
            "frontTitle": "ADIABATIC COOLING (DALR vs SALR)\n& THREE RAINFALL TYPES",
            "frontQ": "WHY does rising air cool and condense? Contrast Convectional, Orographic (Windward vs Föhn Rain Shadow) & Frontal rainfall.",
            "name": "Adiabatic Cooling & Three Rainfall Types",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Air rises → encounters lower pressure aloft → EXPANDS → cools internally (Adiabatic Cooling: unsaturated DALR = 10°C/km) to Dew Point (RH=100%, LCL) → condenses around condensation nuclei releasing latent heat (saturated SALR ≈ 6°C/km). (1) Convectional: intense surface heating → unstable cumulonimbus + anvil → heavy short afternoon thunderstorms. (2) Relief/Orographic: onshore moist wind forced over mountains → windward wet (Tai Mo Shan ~3,000+ mm); leeward air descends, compresses & warms adiabatically at 10°C/km → warm dry Föhn Wind & Rain Shadow. (3) Frontal: lighter warm air glides/forced over dense cold air wedge along front → steady prolonged cloud & rain.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Writing 'rising air meets cold air at high altitude and cools' — WRONG! Always write 'expands and cools ADIABATICALLY due to lower pressure aloft'. Similarly, leeward Föhn air warms by compression heating as it descends!",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Check windward vs leeward in HK: Pat Heung / Yuen Long (leeward under SE summer wind) is drier than SE windward slopes of Tai Mo Shan / Sai Kung.",
                },
            ],
        },
        {
            "uid": "ep2-c-5",
            "booklet": "concepts",
            "cp": "EP2",
            "num": 69,
            "tag": "EP2 — SYNOPTIC CHARTS (5/8)",
            "frontTitle": "DECODING SYNOPTIC CHARTS:\nISOBARS, FRONTS & COLD SURGES",
            "frontQ": "How do you read wind direction, wind speed, trough/ridge & cold-front weather changes (T, P, wind, cloud) on a HK synoptic chart?",
            "name": "Synoptic Weather Charts & Cold Surges",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Tight isobars = steep pressure gradient = STRONG wind; wide spacing = weak/calm. NH Low/Cyclone = anticlockwise inward spiral & rising cloudy/rainy air; NH High/Anticyclone = clockwise outward spiral & sinking clear dry air. Cold Front Passage (Winter Monsoon surge across HK): BEFORE = warm humid S/SE wind, falling P; PASSING = dense cloud, squally rain/drizzle, sharp wind shift to N/NE; AFTER = temperature plunges sharply, pressure rises rapidly, RH drops, skies clear under cold continental N/NE air.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Mixing up Ridge vs Trough: a TROUGH is an elongated tongue of LOW pressure (unstable cloudy/rainy convergence); a RIDGE is an elongated belt of HIGH pressure (fine/stable). Never write winds cross isobars at 90° — surface friction causes slight inward crossing across Low & outward across High.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Read station circle codes cleanly: wind barb feathers fly WITH the wind direction (tail points where wind comes FROM; 1 full feather = 10 kt, triangle pennant = 50 kt).",
                },
            ],
        },
        {
            "uid": "ep2-c-6",
            "booklet": "concepts",
            "cp": "EP2",
            "num": 70,
            "tag": "EP2 — EAST ASIAN MONSOON (6/8)",
            "frontTitle": "SIBERIAN HIGH vs ASIAN LOW\n& HONG KONG'S FOUR SEASONS",
            "frontQ": "Explain WHY HK's prevailing wind reverses seasonally between Winter (N/NE) and Summer (S/SE/SW) & drives 80% rain in May–Sept.",
            "name": "East Asian Monsoon Mechanism & HK Seasons",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Monsoon = seasonal wind reversal driven by differential heating of huge Eurasian landmass vs Pacific/Indian Oceans + Coriolis force. WINTER: Asian interior cools fast → intense thermal Siberian High (+1,040 hPa); warmer ocean = Relative Low → cold dry offshore N/NE winds blow out toward equator → HK cool dry winter (~16°C Jan, low RH). SUMMER: Eurasian landmass heats intensely → Asian Thermal Low (e.g. <998 hPa); cooler ocean = Pacific Subtropical High → warm humid onshore SE/SW winds → HK hot wet summer (~29°C July, >80% rain May–Sept via onshore monsoon + troughs + typhoons).",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Saying winter wind blows 'to warm the land' or skipping CORIOLIS deflection: dry offshore outflow from Siberia starts N/NW and deflects right over East Asia to arrive as cool NE winds in HK; onshore SE/SW trades curve across SCS/Pacific.",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Spring transition (Mar–Apr): warm humid marine SE air overrides cool coastal ground causing advection coastal fog; Autumn (Oct–Nov): N/NE high brings crisp sunny comfortable skies.",
                },
            ],
        },
        {
            "uid": "ep2-c-7",
            "booklet": "concepts",
            "cp": "EP2",
            "num": 71,
            "tag": "EP2 — CHINA CLIMOGRAPHS (7/8)",
            "frontTitle": "CHINA CLIMATE REGIONS:\nHK vs QINGDAO vs URUMQI",
            "frontQ": "Contrast temperature & precipitation patterns across Southern (HK), Northern (Qingdao) & NW Inland (Urumqi) China.",
            "name": "Regional Climate of China Comparison",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "SE → NW gradients across China: Annual rain plunges & winter cold intensifies with higher latitude + distance from sea + mountain barriers. (1) Subtropical Monsoon (Hong Kong, 22°N): winter ~16°C, ~2,400 mm rain, long summer rainy season. (2) Temperate Monsoon (Qingdao/Beijing ~36–40°N): freezing winter (-1 to -4°C), ~680 mm concentrated tightly in July–Aug, high drought risk in spring. (3) Temperate Continental Desert (Urumqi ~44°N): extreme annual range (~39°C; -13°C Jan to +24°C July), <300 mm total because deep interior & Himalayas/Tianshan block moist monsoons.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Describing Qingdao as 'dry all year' or missing why Urumqi gets summer heat despite high latitude: summer 24h long daylight + cloud-free dry continental air heats land fast (>24°C in July) despite sub-zero winter!",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Always quote 4 quantitative climograph tests: Jan mean T, Jul mean T, Annual Temperature Range, and Total + Seasonal Precipitation concentration.",
                },
            ],
        },
        {
            "uid": "ep2-c-8",
            "booklet": "concepts",
            "cp": "EP2",
            "num": 72,
            "tag": "EP2 — TYPHOONS, DROUGHT, SANDSTORMS (8/8)",
            "frontTitle": "TROPICAL CYCLONES, NORTH CHINA DROUGHTS\n& SPRING SANDSTORMS (MAR–MAY)",
            "frontQ": "Explain typhoon eye/eyewall structure, why typhoons weaken after landfall & why North China faces droughts + spring sandstorms.",
            "name": "Typhoons, Droughts & Spring Sandstorms",
            "sections": [
                {
                    "label": "Process / Concept",
                    "type": "primary",
                    "text": "Typhoon formation: SST >26.5°C (to >50 m) + moist air + ≥5° from Equator (Coriolis) + upper divergence → violent uplift in EYEWALL releases latent heat deepening central low; central EYE has light sinking warm cloudless air (CALM wind, lowest pressure); max wind & rain occur in surrounding EYEWALL; decay on LANDFALL due to lost warm ocean moisture + land friction. North China Droughts: erratic delayed summer monsoon + Ep>P + population/wheat aquifer overdraft. Sandstorms peak SPRING (Mar–May): winter frost thaws soil into loose dry bare dust BEFORE summer rain/vegetation arrives + intense spring convection + strong dry cold-front winds.",
                },
                {
                    "label": "Common Exam Trap",
                    "type": "trap",
                    "text": "Thinking wind is strongest inside the typhoon EYE (it is CALM — steepest PGF & max winds strike the EYEWALL!) OR claiming typhoons form at 0° Equator (Coriolis = 0) OR saying sandstorms peak in frozen calm winter!",
                },
                {
                    "label": "DBQ Answer Cue",
                    "type": "cue",
                    "text": "Distinguish HK typhoon right-front dangerous semicircle wind direction & coastal storm surge (especially Tolo Harbour / Tai O).",
                },
            ],
        },
    ]

    ep2_eval_cards = [
        {
            "uid": "ep2-e-1",
            "booklet": "eval",
            "cp": "EP2",
            "num": 65,
            "tag": "EP2 — TYPHOON FORECASTING (1/8)",
            "frontTitle": "HKO SATELLITE/RADAR TRACKING\n& SIGNAL/RAINSTORM WARNINGS",
            "frontQ": "Evaluate Hong Kong Observatory tropical cyclone warnings (T1–T10) & rainstorm signals (Amber/Red/Black) in reducing risk.",
            "name": "Typhoon Forecasting & Early Warning",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Doppler radar, Himawari geostationary satellites & reconnaissance probes provide 3–5 day track & storm-surge lead times; statutory HKO T8/T10 & Red/Black Rainstorm alerts suspend schools/work/ferries cleanly → slashed typhoon death tolls from hundreds pre-1960s to near zero in modern Super Typhoons (Mangkhut 2018).",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Sudden eyewall intensification near coast & erratic track wobbles limit point accuracy; warning signals cannot prevent massive property, treefall & infrastructure damage (~HK$4.6B loss in Mangkhut); early shutdown carries economic productivity trade-offs.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Highest return for saving human life (low cost/high reach), BUT must pair with resilient drainage, coastal barriers & post-storm recovery logistics.",
                },
            ],
        },
        {
            "uid": "ep2-e-2",
            "booklet": "eval",
            "cp": "EP2",
            "num": 66,
            "tag": "EP2 — TYPHOON INFRASTRUCTURE (2/8)",
            "frontTitle": "WIND BUILDING CODES, SEAWALLS\n& TAI O STORM-SURGE DEFENCE",
            "frontQ": "Evaluate structural wind & storm-surge defences (Codes of Practice, dolosse seawalls, Tai O flood barriers & DSD storage tunnels).",
            "name": "Structural Typhoon & Surge Defences",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Strict HK Wind Code buildings withstand >250 km/h gusts without skyscraper collapse; High Island East Dam dolosse & Tai O retractable flood barriers absorb typhoon storm surges; DSD Happy Valley Underground Storage & Drainage Tunnels prevent catastrophic city flash floods.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Extreme capital & maintenance cost; rigid concrete seawalls & barriers degrade tidal ecology and are gradually outpaced by sea-level rise & intensifying extreme rainstorms (e.g. Sept 2023 >158 mm/h record).",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Effective for dense high-value urban hubs & high-risk lowlands (Tai O, Lei Yue Mun), when combined with wetland sponge absorption & warning evacuation.",
                },
            ],
        },
        {
            "uid": "ep2-e-3",
            "booklet": "eval",
            "cp": "EP2",
            "num": 67,
            "tag": "EP2 — DROUGHT SUPPLY: SNWD (3/8)",
            "frontTitle": "SOUTH–NORTH WATER DIVERSION (SNWD)\nEAST & CENTRAL ROUTES EVALUATION",
            "frontQ": "Evaluate the South–North Water Diversion Project in solving North China's structural water shortage & drought hazard.",
            "name": "South–North Water Diversion (SNWD)",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Transfers >60–70 billion m³ total freshwater northward from humid Chang Jiang (Hanjiang/Danjiangkou & lower Yangtze) to arid Huang–Huai–Hai Plains → directly secures Beijing–Tianjin drinking/industrial supply & helps slow catastrophic groundwater table decline.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Enormous capital cost (>RMB 500B), >345,000 displaced residents around Danjiangkou Dam, heavy pumping power along Eastern Route, evaporation/pollution risk in open canals & cuts dry-season flow in donor Yangtze tributaries.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Crucial emergency lifeline for urban/industrial North China, BUT unsustainable alone unless matched by aggressive demand-side water pricing & agricultural drip reform.",
                },
            ],
        },
        {
            "uid": "ep2-e-4",
            "booklet": "eval",
            "cp": "EP2",
            "num": 68,
            "tag": "EP2 — DROUGHT DEMAND SAVING (4/8)",
            "frontTitle": "DRIP IRRIGATION, WATER PRICING\n& DROUGHT-TOLERANT CROPS (N. CHINA)",
            "frontQ": "WHY is agricultural & urban water-demand management more sustainable than mega-diversions alone in North China?",
            "name": "Demand-Side Drought Conservation",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Agriculture consumes >60–70% of North China water: shifting from open flood/furrow canals to drip/mulch irrigation, lining ditches, drought-tolerant wheat varieties, wastewater recycling & tiered urban water tariffs cut actual consumption cleanly without inter-basin ecological damage.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Poor rural smallholders struggle with upfront drip installation & maintenance costs; over-steep water price hikes hurt farm incomes; drought-tolerant seeds still fail during multi-year severe droughts.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "High long-term cost-effectiveness when backed by government irrigation subsidies, farmer training & strict groundwater extraction caps alongside SNWD urban relief.",
                },
            ],
        },
        {
            "uid": "ep2-e-5",
            "booklet": "eval",
            "cp": "EP2",
            "num": 69,
            "tag": "EP2 — SUPPLEMENTAL WATER (5/8)",
            "frontTitle": "CLOUD SEEDING, RESERVOIRS\n& SEAWATER DESALINATION",
            "frontQ": "Evaluate cloud seeding & seawater desalination as tactical drought countermeasures in North China vs Hong Kong.",
            "name": "Cloud Seeding & Desalination Evaluation",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Cloud seeding (AgI flares) triggers short-term extra precipitation from suitable moisture-bearing clouds above reservoirs & reduces wildfire/hail damage; coastal RO Desalination (Tseung Kwan O Plant, Qingdao) gives drought-proof freshwater independent of monsoon rainfall.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Cloud seeding CANNOT create rain out of bone-dry cloudless drought air (useless in severe clear-sky drought!) and raises downwind equity concerns; desalination consumes huge electricity (~fossil CO₂) & discharges concentrated brine harming coastal marine life.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Use cloud seeding strictly as a minor tactical supplement when moist clouds appear, and desalination as an emergency/strategic buffer (coastal HK/Tianjin) rather than primary supply.",
                },
            ],
        },
        {
            "uid": "ep2-e-6",
            "booklet": "eval",
            "cp": "EP2",
            "num": 70,
            "tag": "EP2 — THREE-NORTH SHELTERBELT (6/8)",
            "frontTitle": "THREE-NORTH SHELTERBELT FOREST\nvs GROUNDWATER LIMITS",
            "frontQ": "Evaluate China's 'Green Great Wall' (Three-North Shelterbelt): how it slows sandstorms & WHY planting wrong trees in dry zones backfires.",
            "name": "Three-North Shelterbelt Forest Evaluation",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Multi-row perpendicular windbreaks increase surface roughness, lift airflow & cut near-surface wind speed below dust-entrainment threshold → traps shifting sand, lowers soil evaporation & reduced springtime dust-storm days across parts of Beijing–Hebei.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Critically Misused in <250 mm Arid Steppes: planting thirsty exotic monocultures (e.g. fast-growing poplars) drains deep soil groundwater → lowers water table → kills surrounding native grasses & creates 'aged dying forests' leaving worse erosion & pest outbreaks!",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Effective ONLY where rainfall/groundwater (>400 mm) supports trees; arid <250 mm steppes & deserts require sparse native drought-hardy SHRUBS & grasses instead of dense monoculture forests.",
                },
            ],
        },
        {
            "uid": "ep2-e-7",
            "booklet": "eval",
            "cp": "EP2",
            "num": 71,
            "tag": "EP2 — SHAPOTOU & GRAIN-FOR-GREEN (7/8)",
            "frontTitle": "STRAW CHECKERBOARDS (SHAPOTOU),\nGRAZING BANS & GRAIN-FOR-GREEN",
            "frontQ": "Evaluate straw checkerboards & pastoral/farming restoration measures in stopping North China sandstorm dust sources.",
            "name": "Straw Checkerboards & Ecological Rest",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "Shapotou straw checkerboard grids (1 m × 1 m wheat/rice straw pressed into sand) add instant surface friction & trap windblown dust/moisture without groundwater mining → pioneer desert shrubs then take root (protected Baotou–Lanzhou railway for >60 yrs). Grazing bans & Grain-for-Green restore protective grass roots cutting loose dust supply.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Straw grids rot every 3–5 years requiring intensive manual labour & straw replacement unless vegetated cleanly; grazing/cultivation bans slash local pastoralists' short-term income unless ecological compensation subsidies are fair.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Straw checkerboards + native drought-hardy shrubs outperform thirsty poplar plantations in true deserts (<200 mm) when paired with fair rural herder compensation.",
                },
            ],
        },
        {
            "uid": "ep2-e-8",
            "booklet": "eval",
            "cp": "EP2",
            "num": 72,
            "tag": "EP2 — SANDSTORM & HAZARD GOVERNANCE (8/8)",
            "frontTitle": "CLIMATIC HAZARD MONITORING\n& CROSS-PROVINCIAL GOVERNANCE",
            "frontQ": "WHY must China tackle sandstorms & droughts across provincial & national borders (Gobi/Inner Mongolia → Beijing) rather than locally?",
            "name": "Integrated Cross-Border Hazard Governance",
            "sections": [
                {
                    "label": "Merits (Strengths)",
                    "type": "cue",
                    "text": "CMA sandstorm/drought satellite alerts warn transport & citizens hours ahead to wear masks & shut airports/railways; cross-provincial Eco-Compensation pays upstream Inner Mongolia/Gansu herders to protect headwater wetlands & steppes benefiting downstream Beijing–Tianjin.",
                },
                {
                    "label": "Limitations & Risks",
                    "type": "trap",
                    "text": "Upwind dust plumes cross borders from Mongolia's Gobi Desert beyond single-province jurisdiction; rapid climate warming speeds Mongolian/North China drying, repeatedly overwhelming local urban alerts when ecological restoration stalls.",
                },
                {
                    "label": "Best Condition / Verdict",
                    "type": "primary",
                    "text": "Long-term success demands transboundary Mongolia–China ecological restoration + urban early warnings + structural water/land conservation matching local carrying capacity.",
                },
            ],
        },
    ]

    # ---------------- MATRICES (2 Concepts + 2 Eval) ----------------
    ep1_concept_matrix = {
        "code": "EP1",
        "title": "EP1 — DYNAMIC EARTH: HK ROCKS, FAULTS, WEATHERING & LANDSLIDES",
        "subtitle": "Core Foundation (Paper 2): Internal vs. external processes shaping Hong Kong's physical landforms, slope stability & karst/fault hazards.",
        "color": "#9A3412",
        "tint": "#FFF7ED",
        "headers": concepts_headers,
        "rows": [
            [
                "Igneous Rocks &\nStructural Control\n(~85% of HK)",
                "• Volcanic Tuff (~48%): fine, compact\n• Granite (~30%): coarse, well-jointed\n• Intrusive Mafic Dykes; NE–SW Faults",
                "• Slow magma cooling → granite batholith → uplift & denudation exposes Lion Rock\n• Cooling contraction of rhyolitic tuff → 120° hexagonal columns (High Island)\n• Differential erosion: hard dykes form headlands (Silvermine Bay); crushed faults form linear valleys (Shing Mun)",
                "• Volcanic tuff builds HK's HIGHEST peaks (Tai Mo Shan 957 m); jointed granite weathers deeper into hills/basins.\n• Fault zones attract housing corridors AND increase tunnel water seepage & weathering.",
            ],
            [
                "Sedimentary &\nMetamorphic Karst",
                "• Sedimentary (~10%, NE NT): siltstone, chert, sandstone, breccia\n• Metamorphic (<1%, NWNT): Yuen Long–Tuen Mun marble",
                "• Weathering → transport → horizontal deposition → compaction/cementation\n• Devil's Fist (Bluff Head): folding ~90° vertical + differential bedding erosion + wave undercutting\n• Weak carbonic acid dissolves marble → subsurface karst cavities & sinkholes buried by flat alluvium",
                "• Never say Long Lok Shui is an igneous dyke — it is a resistant silica-rich CHERT interbed inside Tung Ping Chau siltstone!\n• Yuen Long flat plain masks buried marble cavities beneath.",
            ],
            [
                "Physical Weathering\n(Form vs. Process)",
                "• Sheeting (pressure release — granite)\n• Block disintegration (joints — granite)\n• Exfoliation (thermal — tuff)\n• Salt crystallisation → Honeycomb",
                "• Pressure release unloading → curved surface-parallel joints & slabs (Po Toi, Buddha's Hand Rock)\n• Thermal heating/cooling peels thin tuff shells (Pineapple Bun Rock, Sharp Island)\n• Sea spray evaporates → growing salt crystals pry grains out (Cheung Chau)",
                "• HKEAA 2024 TRAP: HONEYCOMB = FORM, SALT CRYSTALLISATION = PROCESS (never say 'tafoni'!).\n• Buddha's Hand Rock (Po Toi) = SHEETING by pressure release in granite, NOT block disintegration!",
            ],
            [
                "Chemical Weathering,\nTors & Badlands",
                "• Hydrolysis (feldspar → kaolin clay)\n• Oxidation (Fe → red-brown rust)\n• Corestones/Tors & Gullies/Badlands",
                "• Two-stage Tor: (1) Subsurface hydrolysis rounds corners fastest along joints → corestone inside saprolite grus; (2) Surface erosion strips regolith → exposed tor (Amah Rock)\n• Bare weathered granite: rainsplash → sheetwash → rill → gully (>30 cm) → badlands (Castle Peak)",
                "• Weathering = in situ breakdown; Erosion = transport removal.\n• Badlands require BOTH weak regolith (deeply weathered granite) AND vegetation clearance + heavy rain.",
            ],
            [
                "Mass Movement &\nFactor of Safety (FoS)",
                "• Shear Stress (τ): gravity + water weight\n• Shear Strength (τf): cohesion + grain friction\n• FoS = τf ÷ τ (<1.0 fails)",
                "• Intense storm rain infiltrates weathered saprolite → (1) adds water load (↑ τ) + (2) raises PORE-WATER PRESSURE forcing grains apart (↓↓ τf)\n• Slumping/landslide leaves bare SCAR upslope + debris SCREE cone downslope",
                "• Rain cuts friction via pore-water pressure MORE than mere water weight.\n• Cite HK cases: 1972 Po Shan Road (fill, 67 dead), 1995 Fei Tsui Road (cut slope, 25,000 t).",
            ],
        ],
        "tipTitle": "PAPER 2 SECTION D MECHANISM RULE (EP1): ",
        "tipBody": "Every landform explanation must connect all 4 links: Rock Property (grain/joint/solubility) → Exact Process (e.g. hydrolysis, pressure-release sheeting, salt crystallisation, wave refraction) → Step-by-Step Mechanism + Named HK Case → Human Impact/Constraint.",
    }

    ep1_eval_matrix = {
        "code": "EP1",
        "title": "EP1 — EVALUATING GEOLOGICAL & LANDSLIDE MEASURES IN HONG KONG",
        "subtitle": "Evaluation Focus (Paper 2): Engineering stability vs. visual/ecological costs, private slope maintenance & Geopark zoning trade-offs.",
        "color": "#9A3412",
        "tint": "#FFF7ED",
        "headers": eval_headers,
        "rows": [
            [
                "Hard Slope\nEngineering",
                "• Soil nailing\n• Retaining walls / gabions\n• Rock bolts & shotcrete",
                "• Soil nails pin regolith deep into sound bedrock (directly ↑ shear strength τf)\n• Retaining walls brace slope toes\n• Shotcrete seals fissures fast against rain infiltration",
                "• High capital & drilling cost on steep terrain\n• Ugly bare grey shotcrete destroys habitats & heats air\n• Clogged weep holes trap groundwater behind shotcrete → blowout failure",
                "Best for high-risk slopes adjacent to housing/roads (Po Shan, Ho Man Tin); pair with drainage + aesthetic planters.",
            ],
            [
                "Slope Drainage\n& Soft Bio-Eng.",
                "• Stepped U-channels, weep holes & horizontal drains\n• Hydroseeding, check dams & native shrubs",
                "• Drains divert water & bleed pore-water pressure (preserve τf & cut τ)\n• Vegetation stops rainsplash (cuts badland gullies) & shallow roots bind top ~1–2 m soil",
                "• Leaves & silt easily clog gutters/weep holes without cleaning\n• Roots CANNOT stop deep rotational failures; heavy trees >35° add weight & wind-throw load",
                "Drainage is mandatory on ALL HK slopes; bio-engineering suits mild slopes & Castle Peak badland restoration.",
            ],
            [
                "Non-Structural\nGEO / LPMitP",
                "• GEO Slope Catalogue (60,000+ slopes)\n• LPMitP retrofits & Flexible Debris Barriers\n• HKO Landslip Warnings",
                "• Proactive risk-prioritised upgrading of unsafe cut/fill slopes\n• Flexible nets trap natural hillside boulders\n• Slashed HK landslide deaths sharply since 1977",
                "• Extreme black rainstorms (e.g. Sept 2023) still trigger unexpected natural-terrain failures\n• Private slope owners frequently delay mandatory Dangerous Hillside Order repairs",
                "Combine public LPMitP retrofits + debris-flow barriers + stricter enforcement on private slope upkeep.",
            ],
            [
                "Marble Karst,\nFaults & Land Use",
                "• Scheduled Area No. 2 (GW/piling rules)\n• Buoyancy Raft & Shaft-Grouted Barrettes\n• Probe-and-grout TBM tunnels; Rock Caverns",
                "• Deep boreholes + grouting/rafts let NDAs build safely over Yuen Long/Tung Chung karst\n• Caverns house NIMBY utilities in sound granite freeing surface land",
                "• Extreme foundation cost & construction delays across variable marble rockhead or crushed faults (CKR 7 faults)\n• Reclamation kills marine habitats & faces Victoria Harbour law limits",
                "Use tight GI/grouting + caverns inside sound granite hills + brownfield consolidation instead of unrestricted harbour fill.",
            ],
            [
                "UNESCO Geopark\nZoning",
                "• 3-tier zoning: Core / Special / Integrated zones\n• Boardwalks, boat tours & quotas",
                "• Concentrates crowds/facilities inside resilient Integrated Zones while protecting delicate Core features (boat viewing)\n• Earns sustainable local geotourism income without extraction",
                "• Geological strata & honeycomb pits are NON-RENEWABLE: trampling, hammering or exceeding holiday carrying capacity damages heritage permanently",
                "Sustainable ONLY if boat/visitor quotas, Core landing bans & active Geopark ranger patrols are enforced.",
            ],
        ],
        "tipTitle": "EP1 EVALUATION BALANCE KEY: ",
        "tipBody": "Always contrast structural engineering (directly fixes shear strength τf or foundation loads cleanly, but high cost/ecological blot/maintenance-dependent) against soft bio-engineering & non-structural zoning/warnings (affordable & green, but shallow reach or unenforceable without governance).",
    }

    ep2_concept_matrix = {
        "code": "EP2",
        "title": "EP2 — WEATHER & CLIMATE: RADIATION, WINDS, RAINFALL, MONSOONS & HAZARDS",
        "subtitle": "Core Foundation (Paper 2): Physical atmospheric mechanics, synoptic chart decoding, East Asian monsoon seasonality & China hazards.",
        "color": "#0284C7",
        "tint": "#F0F9FF",
        "headers": concepts_headers,
        "rows": [
            [
                "Insolation &\nHeat Budget",
                "• Sun angle, air path, albedo (~30%), daylight, clouds\n• Incoming SW (~47% ground) vs Terrestrial LW + GHG Counter-radiation",
                "• High tropical sun angle → concentrated SW + short path → heat surplus (<38° N/S) vs polar deficit (>38°)\n• Balanced ~80% by atmospheric winds & ~20% by ocean currents",
                "• NEVER claim poles are cold due to Earth–Sun distance (~0.004% diff)!\n• Clouds cool days (reflect SW) & warm nights (trap LW → lower diurnal range).",
            ],
            [
                "Temperature &\nAdiabatic Lapse",
                "• ELR (~6.5°C/km); DALR (10°C/km); SALR (~6°C/km)\n• Continentality (heat capacity); UHI",
                "• Atmosphere heated from BELOW by Earth LW → cools upward\n• Land warms/cools rapidly (Urumqi range ~39°C); oceans moderate Qingdao (~26°C) & HK (~13°C)\n• Rising air expands under lower pressure → cools adiabatically → condenses at Dew Point",
                "• Air cools when rising because of EXPANSION (adiabatic cooling), NOT mixing with 'cold space'!\n• Descending leeward air warms by compression at 10°C/km (Föhn).",
            ],
            [
                "Pressure Belts,\nWinds & 3 Rain Types",
                "• ITCZ (0°), Subtropical High (30°), Subpolar Low (60°), Polar High (90°)\n• Convectional, Orographic (Windward/Rain Shadow), Frontal",
                "• PGF (H→L) deflected Right (NH) / Left (SH) by Coriolis (zero at 0°)\n• 23.5° tilt shifts ITCZ/rain belts north in July, south in Jan\n• Orographic: moist wind rises on windward slope (wet) → descends dry Föhn wind on leeward rain shadow",
                "• Name wind by origin (FROM NE → NE Trade Wind).\n• HK rain: Summer SW monsoon strikes south-facing slopes (Tai Mo Shan ~3,000 mm vs drier NW rain-shadow valleys).",
            ],
            [
                "Synoptic Charts &\nEast Asian Monsoon",
                "• Isobars (PGF speed), Cold Front (triangles), Trough vs Ridge\n• Siberian High (+1,040 hPa) vs Asian Low / Pacific High",
                "• Cold front passes HK: T plunges, P rises, wind veers N/NE, rain stops → crisp dry skies\n• Winter: land cools fast → cold dry offshore N/NE monsoon\n• Summer: land heats fast → moist onshore SE/SW monsoon brings >80% of HK's ~2,400 mm annual rain",
                "• Do NOT confuse Trough (unstable cloudy/rainy low tongue) with Ridge (stable clear high belt)!\n• Show how Qingdao (~680 mm, Jan <0°C) & Urumqi (<300 mm, desert) change NW inland.",
            ],
            [
                "Typhoons, Droughts &\nSpring Sandstorms",
                "• Typhoon: SST >26.5°C, ≥5° Coriolis, Eye vs Eyewall\n• Drought (Ep>P); Spring Sandstorms (Mar–May)",
                "• Violent latent-heat uplift in Eyewall deepens low; air sinks gently inside calm cloudless Eye; decays after LANDFALL (moisture cut + friction)\n• North China sandstorms peak in SPRING (Mar–May): frost thaws loose dry dust before monsoon rains/leaves + strong spring convection & cold fronts",
                "• Max typhoon winds & rain hit the EYEWALL — wind is CALM inside the Eye!\n• Sandstorms peak in SPRING, not frozen winter or wet green summer.",
            ],
        ],
        "tipTitle": "EP2 GRAPH & CHART PRECISION RULE: ",
        "tipBody": "In climograph & synoptic questions always quote specific values first (Jan/Jul T, range, total rainfall, central hPa, wind direction/speed) BEFORE explaining mechanisms (continentality, mountain rain shadow, monsoon shift, adiabatic cooling).",
    }

    ep2_eval_matrix = {
        "code": "EP2",
        "title": "EP2 — EVALUATING TYPHOON, DROUGHT & SANDSTORM MEASURES IN CHINA & HK",
        "subtitle": "Evaluation Focus (Paper 2): Forecasting vs. hard structures, SNWD supply vs. demand saving, and shelterbelts vs. groundwater limits.",
        "color": "#0284C7",
        "tint": "#F0F9FF",
        "headers": eval_headers,
        "rows": [
            [
                "Typhoon Warning &\nEarly Alert",
                "• HKO radar, satellites & storm-surge models\n• T1–T10 & Amber/Red/Black Rain Signals",
                "• Multi-day lead time enables school/work/ferry shutdown & lowland evacuation (Tai O)\n• Slashed HK typhoon deaths dramatically",
                "• Sudden coastal eyewall intensification reduces lead certainty\n• Alerts save lives NOT buildings/trees (~HK$4.6B Mangkhut damage); shutdown hurts business revenue",
                "Highest human-safety ROI globally, best paired with wind building codes & drainage storage.",
            ],
            [
                "Typhoon Structural\nDefences",
                "• HK Wind Codes; High Island dolosse\n• Tai O barriers; DSD stormwater storage/tunnels",
                "• Engineered high-rises resist >250 km/h gusts\n• Interlocking dolosse & barriers absorb typhoon surges\n• Storage tunnels prevent catastrophic urban floods",
                "• Sky-high capital cost & dense underground utility limits\n• Rising sea level & extreme climate rain (>158 mm/h, Sept 2023) stress design limits; seawalls harm coastal ecology",
                "Vital in ultra-dense urban cores & exposed HK lowlands alongside green sponge infrastructure.",
            ],
            [
                "North China Drought:\nSupply (SNWD)",
                "• South–North Water Diversion (Eastern & Central Routes)\n• Cloud seeding & Desalination",
                "• SNWD delivers tens of billion m³/yr from Yangtze basin → safeguards Beijing–Tianjin urban supply & stabilizes aquifer levels",
                "• Huge cost (>RMB 500B), >345k displaced, open-canal evaporation & reduces Yangtze donor flow\n• Cloud seeding fails in cloudless drought skies; desalination drains power",
                "SNWD secures acute city deficits but fails long-term unless demand conservation leads.",
            ],
            [
                "North China Drought:\nDemand Saving",
                "• Precision drip/mulch irrigation\n• Canal lining, drought-tolerant crops & tiered water pricing",
                "• Cuts agricultural waste (sector uses >65% of N. China water) cheaply at source without inter-basin river loss or brine waste",
                "• Poor farmers face upfront equipment cost & maintenance clogging\n• Steep tariff hikes hurt farm incomes & need strict well-metering enforcement",
                "Most sustainable foundation for North China Plain agriculture when subsidised & paired with SNWD.",
            ],
            [
                "Sandstorms:\nShelterbelts vs Grids",
                "• Three-North Shelterbelt Forest ('Green Great Wall')\n• Shapotou straw checkerboards; grazing bans",
                "• Winds slow across windbreak roughness → sand stays anchored\n• Straw grids trap moisture with ZERO groundwater extraction (Baotou–Lanzhou railway success)",
                "• Misplaced thirsty poplar monocultures in <250 mm steppes mine deep groundwater → dying forests worsen desertification!\n• Grazing bans hurt herder income without fair subsidies",
                "Use straw grids + native sparse shrubs in deserts (<250 mm); reserve tree shelterbelts strictly for wetter zones (>400 mm).",
            ],
        ],
        "tipTitle": "EP2 EVALUATION TRADE-OFF RULE: ",
        "tipBody": "Never endorse supply-side mega-projects (SNWD, desalination) or blanket tree planting (Three-North Shelterbelt) uncritically — score top evaluation marks by checking CLIMATE THRESHOLDS (<250 mm dry steppes kill thirsty trees!) and socio-economic affordability.",
    }

    # ---------------- COMPARE PAIRS (8 EP1 + 8 EP2) ----------------
    compares = [
        # EP1 (4 concepts + 4 eval)
        {"uid": "ep1-cc-1", "booklet": "concepts", "cp": "EP1",
         "prompt": "1. [EP1] Granite Relief vs Volcanic Tuff Relief in Hong Kong",
         "answer": "Tuff (~48%) is fine-grained & compact → resists chemical weathering → builds HK's highest sharp peaks (Tai Mo Shan 957 m, Sharp Peak). Granite (~30%) is coarse & heavily jointed → weathers deeply along joints to sandy kaolin grus → rounded lower hills (~80–450 m), tors (Amah Rock) & badlands (Castle Peak)."},
        {"uid": "ep1-cc-2", "booklet": "concepts", "cp": "EP1",
         "prompt": "2. [EP1] Sheeting (Po Toi / Buddha's Hand Rock) vs Exfoliation (Sharp Island / Pineapple Bun Rock)",
         "answer": "Sheeting = PRESSURE RELEASE (unloading) on massive coarse GRANITE after overburden strips away → thick surface-parallel curved slabs (Po Toi Island, Buddha's Hand Rock). Exfoliation = THERMAL expansion/contraction on small TUFF boulders → onion-skin crust cracks & flaking (Pineapple Bun Rock, Sharp Island)."},
        {"uid": "ep1-cc-3", "booklet": "concepts", "cp": "EP1",
         "prompt": "3. [EP1] Salt Crystallisation (Process) vs Honeycomb (Form) vs Block Disintegration (Bread Rock)",
         "answer": "Salt crystallisation is the PHYSICAL WEATHERING PROCESS (sea spray evaporates → growing salt crystals pry mineral grains out), while Honeycomb is only the resulting pitted FORM (Cheung Chau, Lamma). Block disintegration splits well-jointed GRANITE along perpendicular joints into angular slices (Castle Peak Bread Rock)."},
        {"uid": "ep1-cc-4", "booklet": "concepts", "cp": "EP1",
         "prompt": "4. [EP1] Long Lok Shui (Tung Ping Chau) vs Devil's Fist (Bluff Head)",
         "answer": "Long Lok Shui = gently tilted (~20°) Cenozoic siltstone containing a hard silica-rich CHERT interbed left protruding by marine differential erosion. Devil's Fist = much older Devonian sandstone squeezed near-VERTICAL (~90°) by compressional folding → etched into 'fingers' along vertical bedding planes + wave-undercut 'wrist'."},
        {"uid": "ep1-ec-1", "booklet": "eval", "cp": "EP1",
         "prompt": "5. [EP1] Hard Slope Engineering (Soil Nails/Shotcrete) vs Soft Bio-Engineering",
         "answer": "Soil nails/retaining walls anchor deep regolith to raise shear strength τf high above τ on steep urban slopes, BUT cost more & shotcrete hurts habitats/traps seepage if weep holes block. Hydroseeding/vegetation costs less, stops rainsplash & beautifies slopes, BUT roots only reach 1–2 m (useless against deep rotational slips)."},
        {"uid": "ep1-ec-2", "booklet": "eval", "cp": "EP1",
         "prompt": "6. [EP1] Slope Drainage (U-Channels/Horizontal Drains) vs Retaining Walls",
         "answer": "Drainage targets the ROOT water trigger of HK storm slides — keeps pore-water pressure down (preserves τf) & reduces water weight (limits τ) — whereas retaining walls brace slope toe weight physically. Without functioning drainage/weep holes, rising water pressure behind walls causes catastrophic blowout failure."},
        {"uid": "ep1-ec-3", "booklet": "eval", "cp": "EP1",
         "prompt": "7. [EP1] Coastal Reclamation vs Underground Rock Caverns in Hong Kong",
         "answer": "Reclamation produces vast flat waterfront transport/CBD corridors reusing rock/C&D fill, BUT damages marine ecology, settles over soft mud & is tightly restricted in Victoria Harbour. Rock caverns exploit HK's solid granite hills for NIMBY sewage/service utilities freeing surface sites, BUT cost more & suit non-residential uses."},
        {"uid": "ep1-ec-4", "booklet": "eval", "cp": "EP1",
         "prompt": "8. [EP1] Geopark Core Zone vs Integrated Zone Management",
         "answer": "Core Zone houses HK's rarest fragile geology (e.g. High Island columns, Po Pin Chau) — minimal physical contact, sightseeing from boats, landing discouraged. Integrated Zone carries visitor centres, trails & ferries to absorb high tourist volumes safely away from sensitive sites."},

        # EP2 (4 concepts + 4 eval)
        {"uid": "ep2-cc-1", "booklet": "concepts", "cp": "EP2",
         "prompt": "9. [EP2] Incoming Shortwave (SW) Radiation vs Terrestrial Longwave (LW) Counter-Radiation",
         "answer": "Hot Sun (~6,000 K) emits high-energy SHORTWAVE rays (~47% reaches ground; clouds/snow albedo reflects ~30%). Cooler Earth surface re-emits low-energy LONGWAVE infrared outward; GHGs (H₂O, CO₂, CH₄) absorb this LW and radiate warmth back downward (Counter-Radiation), warming the troposphere from BELOW."},
        {"uid": "ep2-cc-2", "booklet": "concepts", "cp": "EP2",
         "prompt": "10. [EP2] DALR (Dry Adiabatic Lapse Rate) vs SALR (Saturated) vs ELR (Environmental)",
         "answer": "ELR (~6.5°C/km) = background air cooling with height. DALR (10°C/km) = cooling rate of a rising UNSATURATED parcel expanding before Dew Point (fast). Once condensation starts above LCL, released latent heat offsets cooling → slower SALR (~6°C/km). Atmospheric instability occurs when ELR > DALR/SALR (air keeps rising!)."},
        {"uid": "ep2-cc-3", "booklet": "concepts", "cp": "EP2",
         "prompt": "11. [EP2] Typhoon EYE vs EYEWALL (Wind, Pressure, Vertical Motion & Clouds)",
         "answer": "EYE = central LOWEST pressure, gentle SINKING warm air, adiabatic warming clears cloud cover, CALM/light winds! Surrounding EYEWALL = steepest pressure gradient force (MAX gale winds), violent SPIRAL CONVERGENCE & UPWARD convection releasing huge latent heat inside towering cumulonimbus walls (torrential rain)."},
        {"uid": "ep2-cc-4", "booklet": "concepts", "cp": "EP2",
         "prompt": "12. [EP2] Maritime Monsoon (Hong Kong) vs Continental Desert (Urumqi) Climograph",
         "answer": "HK (22°N coastal): high winter temp (~16°C), mild annual range (~13°C), high ~2,400 mm monsoon rainfall May–Sept. Urumqi (44°N deep Eurasian interior behind Tianshan/Himalayas): freezing -13°C winter vs hot +24°C summer → extreme range (~39°C) & arid <300 mm rainfall year-round."},
        {"uid": "ep2-ec-1", "booklet": "eval", "cp": "EP2",
         "prompt": "13. [EP2] HKO Typhoon Warning Signals vs Structural Defences (Codes/Seawalls)",
         "answer": "Forecasting & T8/T10 + Rainstorm alerts save lives cleanly at minimal capital cost via evacuation/shutdown, BUT cannot save property/infrastructure and risk disruption if storms wobble. Structural Wind Codes, dolosse & DSD tunnels physically cut economic/flood losses without evacuation disruption, BUT cost billions and strain under extreme climate surges."},
        {"uid": "ep2-ec-2", "booklet": "eval", "cp": "EP2",
         "prompt": "14. [EP2] SNWD Supply Transfer vs Demand-Side Drip Irrigation (North China Drought)",
         "answer": "SNWD delivers rapid bulk urban/industrial water to Beijing–Tianjin, BUT costs >RMB 500B, displaces >345k people, loses evaporation & stresses Yangtze flow. Drip irrigation & tiered pricing tackle >65% farm wastage sustainably at root cause without ecological transfer loss, BUT face rural adoption costs."},
        {"uid": "ep2-ec-3", "booklet": "eval", "cp": "EP2",
         "prompt": "15. [EP2] Cloud Seeding vs Coastal Seawater Desalination",
         "answer": "Cloud seeding is cheap & flexible above catchments, BUT useless unless moist rain-bearing clouds are already present (fails in severe clear-sky droughts). Desalination provides climate-proof urban water regardless of drought, BUT has high energy cost/CO₂ & salty brine discharge."},
        {"uid": "ep2-ec-4", "booklet": "eval", "cp": "EP2",
         "prompt": "16. [EP2] Three-North Tree Shelterbelts vs Shapotou Straw Checkerboard Grids",
         "answer": "Tree windbreaks curb wind erosion & store carbon sustainably in semi-humid (>400 mm) zones, BUT fail badly in <250 mm arid steppes where thirsty exotic poplars drain groundwater & die. Shapotou straw checkerboards stabilise shifting desert sand with ZERO groundwater use & nurse native shrubs, though grids need labour/replacement every 3–5 years."},
    ]

    # ---------------- CASE DRILLS (6 EP1 + 6 EP2) ----------------
    drills = [
        # EP1 (3 concepts + 3 eval)
        {"uid": "ep1-cd-1", "booklet": "concepts", "cp": "EP1",
         "clue": "1. [EP1] Coastal granite boulder on Cheung Chau displays deep closely spaced honeycombed pits on its lower sea-facing side.",
         "prompt": "Physical Process: ___________  Resulting Form: ___________  HKEAA Exam Trap Avoided: ___________",
         "answer": "Salt crystallisation (sea spray → evaporation → salt crystals grow → pry grains apart); Honeycomb rock surface; Never name 'honeycomb weathering' when asked for PROCESS (honeycomb is the FORM; never use 'tafoni')."},
        {"uid": "ep1-cd-2", "booklet": "concepts", "cp": "EP1",
         "clue": "2. [EP1] Po Toi Island granite cliff shows thick curved slabs peeling parallel to the slope (Buddha's Hand Rock), whereas Sharp Island volcanic shore shows onion-flaked Pineapple Bun Rock.",
         "prompt": "Po Toi Rock & Process: ___________________  Sharp Island Rock & Process: ___________________",
         "answer": "Po Toi / Buddha's Hand Rock = Coarse GRANITE undergoing SHEETING by PRESSURE RELEASE (unloading); Sharp Island Pineapple Bun Rock = Volcanic TUFF undergoing EXFOLIATION by thermal expansion/contraction."},
        {"uid": "ep1-cd-3", "booklet": "concepts", "cp": "EP1",
         "clue": "3. [EP1] Flat alluvial plain in Yuen Long / Wang Fu Court experienced unexpected deep foundation obstacles during high-rise estate construction.",
         "prompt": "Underlying Metamorphic Rock: __________  Weathering Process: __________  Subsurface Hazards & Statutory Area: __________",
         "answer": "Marble (from metamorphosed limestone); Chemical solution by weak carbonic acid along joints; Buried karst topography, solution cavities & sinkholes causing differential subsidence inside CEDD Scheduled Area No. 2."},
        {"uid": "ep1-ed-1", "booklet": "eval", "cp": "EP1",
         "clue": "4. [EP1] A steep 38° deeply weathered granite cut slope above a school in Kowloon shows seepage cracks after torrential rain.",
         "prompt": "Combined Engineering Fix (Stress & Strength): ___________________  Why vegetation/shotcrete alone is insufficient: ___________________",
         "answer": "Install deep soil nails (↑ τf) + horizontal subsurface drains & stepped concrete U-channels with clean weep holes (bleed pore-water pressure to preserve τf & cut τ) + hydroseeded grid. Vegetation alone reaches only ~1–2 m (misses deep slip surfaces), while un-drained shotcrete traps groundwater causing blowout failure."},
        {"uid": "ep1-ed-2", "booklet": "eval", "cp": "EP1",
         "clue": "5. [EP1] Housing engineers discover variable karst cavities down to 80 m beneath a planned Northwest New Territories site inside Scheduled Area No. 2.",
         "prompt": "Two Specialised Foundation Options: ___________________  Trade-off on Schedule & Cost: ___________________",
         "answer": "Buoyancy Raft Foundation (floats load in soil above deep rock) OR Shaft-Grouted Barrette piles + cavity grouting; Greatly delays construction timelines, escalates foundation cost & forces stricter GI boreholes / building height trade-offs."},
        {"uid": "ep1-ed-3", "booklet": "eval", "cp": "EP1",
         "clue": "6. [EP1] Sai Kung East Dam & Tung Ping Chau attract tens of thousands of weekend hikers crowding hexagonal volcanic columns and siltstone ledges.",
         "prompt": "Geopark Zone Rules (Core vs Integrated): ___________________  Limitation if Unregulated: ___________________",
         "answer": "Restrict sensitive Core geology to low-impact viewing/boat sightseeing (discourage landing) while concentrating visitor centres & trails in Integrated Zones; If visitor load exceeds carrying capacity, non-renewable columns & thin siltstone beds suffer irreversible footfall abrasion & damage."},

        # EP2 (3 concepts + 3 eval)
        {"uid": "ep2-cd-1", "booklet": "concepts", "cp": "EP2",
         "clue": "7. [EP2] Satellite loop shows Super Typhoon Mangkhut approaching Hong Kong with a clear pinhole centre surrounded by an intense cloud ring & anticlockwise spiral bands.",
         "prompt": "A (Centre) Weather & Wind: __________  B (Ring) Wind & Rain: __________  Post-Landfall Trend & 2 Reasons: __________",
         "answer": "Eye = gentle sinking air, cloudless calm wind & lowest central pressure (~905–940 hPa); Eyewall = steepest PGF, violent uplift, MAX winds & torrential rain; Weakens rapidly after landfall due to (1) lost warm >26.5°C ocean moisture/latent heat & (2) strong surface friction slowing inflow."},
        {"uid": "ep2-cd-2", "booklet": "concepts", "cp": "EP2",
         "clue": "8. [EP2] Synoptic chart shows a packed cold front crossing Guangdong Coast southward at 12:00 HKT behind which a 1,040 hPa Siberian High extends.",
         "prompt": "Wind Direction Shift: __________  3 Weather Changes After Passage: __________  Winter Monsoon Cause: __________",
         "answer": "Veers from warm humid S/SE to cold strong N/NE; Temperature drops sharply, pressure rises rapidly, RH falls & heavy cloud/drizzle clears to crisp dry skies; Land cools faster than Pacific → intense thermal Siberian High blows dry offshore air deflected right by Coriolis."},
        {"uid": "ep2-cd-3", "booklet": "concepts", "cp": "EP2",
         "clue": "9. [EP2] Beijing–Tianjin visibility plunges under a towering yellow-brown wall of blowing dust every April after dry winter frost melts.",
         "prompt": "Hazard & Peak Season: __________  3 Seasonal Factors Combined: __________",
         "answer": "Sandstorm peaking in SPRING (March–May); (1) Winter frost thaws soil into loose dry powdery dust BEFORE summer rain & grass leaves arrive, (2) Spring daytime heating destabilises lower air (convection uplift), (3) Steep pressure gradients ahead of strong dry spring cold fronts."},
        {"uid": "ep2-ed-1", "booklet": "eval", "cp": "EP2",
         "clue": "10. [EP2] North China Plain aquifers dropped critically below Beijing while open canal irrigation wastes >45% of farm water to desert evaporation.",
         "prompt": "Evaluate SNWD Supply vs Drip/Pricing Demand Reform: ___________________  Verdict: ___________________",
         "answer": "SNWD delivers billion m³ urban security fast from Yangtze basin BUT costs >RMB 500B, displaces >345k people & drains donor flows; precision drip, canal lining & tiered pricing cut >65% farm waste cheaply without basin damage — demand saving + subsidies must run alongside SNWD."},
        {"uid": "ep2-ed-2", "booklet": "eval", "cp": "EP2",
         "clue": "11. [EP2] Local county officials propose planting dense fast-growing exotic poplar forests across a <200 mm arid Inner Mongolian desert border.",
         "prompt": "Ecological Flaw (Water Balance): ___________________  Superior Alternative Measure: ___________________",
         "answer": "Thirsty poplars consume more moisture than <200 mm rainfall supplies → mine deep groundwater → lower water table → kill native steppe grasses leaving 'aged dying forests' that worsen erosion; Use Shapotou STRAW CHECKERBOARDS (zero groundwater use) + sparse native drought-hardy shrubs & fair grazing-ban subsidies."},
        {"uid": "ep2-ed-3", "booklet": "eval", "cp": "EP2",
         "clue": "12. [EP2] Tai O stilt-house community in western Lantau faced severe inundation when Typhoon Mangkhut pushed a +2 m storm surge up the tidal creek.",
         "prompt": "Mix of Forecasting + Structural Measures Needed: ___________________  Long-Term Climate Pressure: ___________________",
         "answer": "HKO early storm-surge/T10 alerts + targeted evacuation shelters paired with retractable creek flood barriers, raised stilts & mangroves; Rising global sea level + stronger future typhoon extremes continually raise baseline surge overtopping risks."},
    ]

    # ---------------- SPOT-THE-TRAP (6 EP1 + 6 EP2) ----------------
    traps = [
        # EP1 (3 concepts + 3 eval)
        {"uid": "ep1-ct-1", "booklet": "concepts", "cp": "EP1", "tag": "1. [EP1 — Rocks]",
         "statement": "'Granite is the hardest rock in Hong Kong, so granite forms the territory's tallest mountains such as Tai Mo Shan.'",
         "fix": "Coarse jointed granite weathers deeply into lower hills/tors (Lion Rock). Fine-grained compact VOLCANIC TUFF is more erosion-resistant and builds Tai Mo Shan (957 m) & Lantau Peak (934 m)."},
        {"uid": "ep1-ct-2", "booklet": "concepts", "cp": "EP1", "tag": "2. [EP1 — Salt Weathering]",
         "statement": "'Honeycomb weathering is the physical weathering process that produces pitted cavities on Cheung Chau granite.'",
         "fix": "'Honeycomb' is only the visible FORM (appearance), NOT the process! The physical weathering PROCESS is SALT CRYSTALLISATION (sea spray → evaporation → crystal growth → grain detachment). Do not write 'tafoni'."},
        {"uid": "ep1-ct-3", "booklet": "concepts", "cp": "EP1", "tag": "3. [EP1 — Physical Weathering]",
         "statement": "'Buddha's Hand Rock on Po Toi Island is formed by block disintegration, while Pineapple Bun Rock on Sharp Island is granite pressure release.'",
         "fix": "BOTH swapped! Buddha's Hand Rock (Po Toi granite) = SHEETING BY PRESSURE RELEASE (unloading); Pineapple Bun Rock (Sharp Island volcanic tuff) = EXFOLIATION by thermal expansion/contraction; Bread Rock (Castle Peak granite) = block disintegration."},
        {"uid": "ep1-et-1", "booklet": "eval", "cp": "EP1", "tag": "4. [EP1 — Slopes]",
         "statement": "'Coating steep Hong Kong cut slopes completely with shotcrete is always effective and eliminates landslides forever.'",
         "fix": "Without maintained weep holes & subsurface horizontal drains, impermeable shotcrete traps rising groundwater behind the slab → high pore-water pressure blows out the slope! It also destroys vegetation & harms visual amenity."},
        {"uid": "ep1-et-2", "booklet": "eval", "cp": "EP1", "tag": "5. [EP1 — Marble & Faults]",
         "statement": "'Yuen Long is flat lowland and Sha Tin is a flat river valley, so both areas offer cheap, hazard-free building foundations.'",
         "fix": "Yuen Long's flat alluvium hides soluble KARSTIC MARBLE cavities/sinkholes (Scheduled Area No. 2 needing expensive deep piling/rafts); Sha Tin's NE–SW fault valley hides crushed water-bearing rock increasing seepage & foundation cost."},
        {"uid": "ep1-et-3", "booklet": "eval", "cp": "EP1", "tag": "6. [EP1 — Geopark]",
         "statement": "'Opening High Island and Tung Ping Chau completely to unlimited mass ferry landings brings sustainable tourism income with zero damage.'",
         "fix": "Hexagonal tuff columns & thin siltstone shelves are NON-RENEWABLE heritage: exceeding carrying capacity causes permanent trampling/chisel damage → Core Zones must enforce boat-based viewing and visitor quotas."},

        # EP2 (3 concepts + 3 eval)
        {"uid": "ep2-ct-1", "booklet": "concepts", "cp": "EP2", "tag": "7. [EP2 — Insolation & Lapse]",
         "statement": "'Polar regions are colder because they lie much farther from the Sun, and rising mountain air cools simply because space above is freezing.'",
         "fix": "Earth–Sun distance diff at poles is negligible (~0.004%); poles are colder due to low oblique sun angle, wide energy spread, long air path & snow albedo. Rising air cools by ADIABATIC EXPANSION under lower pressure aloft, while mountains sit farther from the LW-emitting ground."},
        {"uid": "ep2-ct-2", "booklet": "concepts", "cp": "EP2", "tag": "8. [EP2 — Typhoons]",
         "statement": "'A tropical cyclone forms right on the Equator where oceans are hottest, and its fiercest destructive winds blow inside the calm Eye.'",
         "fix": "Zero Coriolis force at 0° stops rotation — cyclones require ≥5° latitude away from Equator; MAX gale winds & torrential rain hit the surrounding EYEWALL, whereas the central EYE has calm light sinking air!"},
        {"uid": "ep2-ct-3", "booklet": "concepts", "cp": "EP2", "tag": "9. [EP2 — Sandstorms]",
         "statement": "'Northern China suffers the worst sandstorms in dead winter (January) because continental high pressure is strongest then.'",
         "fix": "Sandstorms peak in SPRING (March–May): in January frozen/snow-covered soil resists lifting & calm high centres stay stable; in Spring thaw turns soils into dry powdery bare dust before summer rain/plants arrive while strong convection & steep cold fronts mobilize dust."},
        {"uid": "ep2-et-1", "booklet": "eval", "cp": "EP2", "tag": "10. [EP2 — Shelterbelt]",
         "statement": "'Planting dense fast-growing poplar trees everywhere across Mongolia and Gansu deserts stops desertification everywhere permanently.'",
         "fix": "In <250 mm arid steppes, thirsty exotic poplars drain deep groundwater faster than rain recharges it → lowers water tables, kills native grasses & forms 'aged dying forests'. Use Shapotou straw checkerboards + sparse native shrubs in true drylands."},
        {"uid": "ep2-et-2", "booklet": "eval", "cp": "EP2", "tag": "11. [EP2 — Drought Fixes]",
         "statement": "'The South–North Water Diversion + cloud seeding completely solve North China's drought without altering agricultural irrigation practices.'",
         "fix": "Cloud seeding fails when drought skies lack moist clouds; SNWD carries huge cost, displacement & evaporation while farms waste >65% of regional supply → demand-side drip irrigation, canal lining & water pricing are essential."},
        {"uid": "ep2-et-3", "booklet": "eval", "cp": "EP2", "tag": "12. [EP2 — Typhoons & Floods]",
         "statement": "'Issuing HKO Typhoon Signal No. 8 or 10 early prevents structural wind damage and coastal storm surge flooding in Tai O.'",
         "fix": "Forecasting & T8/T10 alerts cut HUMAN CASUALTIES via evacuation & shutdown, NOT physical wind/surge force — property/flood defence still requires HK Wind Codes, seawalls, Tai O barriers & DSD drainage storage."},
    ]

    # ---------------- ANSWER UPGRADES (4 EP1 + 4 EP2) ----------------
    upgrades = [
        {"uid": "ep1-cu-1", "booklet": "concepts", "cp": "EP1",
         "tag": "1. [EP1 — Granite Tors & Spheroidal Weathering]",
         "weak": "Vague answer: \"Amah Rock is formed because rain weathered soft parts of granite away.\"",
         "cue": "Upgrade to 2-stage process (orthogonal joints → subsurface hydrolysis rounding 3-face corners fastest → corestone → erosion removes kaolin grus → exposed tor):",
         "model": "Granite develops vertical and horizontal cooling/unloading joints. Stage 1 (Subsurface): rainwater infiltrates joints so chemical hydrolysis (feldspar → soft kaolin clay) attacks exposed corners (3 faces) faster than edges/faces, rounding blocks into buried corestones inside deep saprolite grus. Stage 2 (Denudation): surface running water washes away loose weathered grus, exhuming hard unweathered corestones as exposed tors (Amah Rock, Sha Tin)."},
        {"uid": "ep1-cu-2", "booklet": "concepts", "cp": "EP1",
         "tag": "2. [EP1 — Storm-Triggered Landslides & FoS]",
         "weak": "Vague answer: \"Heavy rain makes hillsides wet and slippery so soil slides down.\"",
         "cue": "Upgrade using Factor of Safety (FoS = τf ÷ τ), water load & pore-water pressure mechanism:",
         "model": "Slope stability follows Factor of Safety (FoS = Shear Strength τf ÷ Shear Stress τ). Intense rainstorms infiltrate deeply weathered granite regolith: (1) added water weight increases downslope shear stress (τ), and (2) saturated pores raise PORE-WATER PRESSURE pushing soil particles apart, slashing inter-granular friction and cohesion (τf). Once τf < τ (FoS < 1.0), failure occurs rapidly along weathered joints leaving an upslope bare scar and downslope scree fan (e.g. 1995 Fei Tsui Road)."},
        {"uid": "ep1-eu-1", "booklet": "eval", "cp": "EP1",
         "tag": "3. [EP1 — Evaluating HK Slope Stabilisation]",
         "weak": "Weak Band-2 answer: \"Soil nailing and concrete shotcrete fix all Hong Kong slopes effectively with no problems.\"",
         "cue": "Upgrade with integrated LPMitP mix, maintenance/clogging limit & visual/habitat trade-offs:",
         "model": "Soil nails anchor weathered saprolite into deep bedrock to raise τf cleanly behind dense estates (Ho Man Tin), yet carry steep capital/drilling costs and bare shotcrete degrades greenery/UHI while clogged weep holes trap groundwater triggering blowout collapse. Sustainable HK management (LPMitP) therefore pairs soil nails with horizontal subsurface drains + stepped U-channels + hydroseeded green finishes, backed by flexible natural-terrain debris barriers and statutory private slope inspections."},
        {"uid": "ep1-eu-2", "booklet": "eval", "cp": "EP1",
         "tag": "4. [EP1 — Building on Yuen Long Karst & Faults]",
         "weak": "Weak Band-2 answer: \"Yuen Long is flat so it is good for Northern Metropolis housing without problems.\"",
         "cue": "Upgrade with buried marble karst dissolution hazard, Scheduled Area No. 2, foundation fixes & cost/time trade-offs:",
         "model": "Although surface Quaternary alluvium makes Yuen Long–Tuen Mun look flat, underlying soluble Carboniferous marble dissolved along joints under acidic groundwater to form hidden karst cavities and sinkholes. Safe high-rise construction under CEDD Scheduled Area No. 2 demands intensive deep borehole mapping plus costly Buoyancy Raft or Shaft-Grouted Barrette foundations reaching up to ~100 m rockhead — sharply raising capital costs and delaying schedules unless development balances low-density zones with sound-rock planning."},

        {"uid": "ep2-cu-1", "booklet": "concepts", "cp": "EP2",
         "tag": "5. [EP2 — East Asian Summer vs Winter Monsoon]",
         "weak": "Vague answer: \"In summer winds blow from the sea with rain, and in winter wind comes from China so it is dry.\"",
         "cue": "Upgrade with land–sea differential specific heat capacity, Siberian High vs Asian Thermal Low, Coriolis deflection & seasonal weather contrast:",
         "model": "Because land heats and cools much faster than surrounding oceans (lower specific heat capacity), extreme winter cooling builds an intense thermal Siberian High (+1,040 hPa) over Asia while oceans stay warmer (Relative Low) → cold dry air blows outward, deflected right by Coriolis force to hit HK as dry cool N/NE winds (~16°C Jan). In summer, intense heating forms an Asian Thermal Low while cooler ocean sits under the Pacific High → humid onshore SE/SW winds pump unstable moisture over HK bringing >80% of its ~2,400 mm rainfall (May–Sept)."},
        {"uid": "ep2-cu-2", "booklet": "concepts", "cp": "EP2",
         "tag": "6. [EP2 — Why Sandstorms Peak in Spring in N. China]",
         "weak": "Vague answer: \"Northern China is very dry and windy so sandstorms occur there.\"",
         "cue": "Upgrade with exact MARCH–MAY seasonal convergence (frost thaw, zero vegetation/rain lag, spring convection & cold fronts):",
         "model": "North China sandstorms peak sharply in SPRING (March–May) because three triggers converge simultaneously: (1) frozen winter topsoil thaws into loose powdery bare dust BEFORE May–June monsoon rain falls and BEFORE grass leaves emerge; (2) strong springtime insolation warms bare dry surfaces driving unstable convectional dust uplift; and (3) steep pressure gradients ahead of vigorous dry Siberian cold fronts accelerate winds above dust-entrainment thresholds across Gobi–Beijing corridors."},
        {"uid": "ep2-eu-1", "booklet": "eval", "cp": "EP2",
         "tag": "7. [EP2 — Evaluating North China Drought Measures]",
         "weak": "Weak Band-2 answer: \"The South–North Water Diversion solves Beijing and North China's drought permanently.\"",
         "cue": "Upgrade balancing SNWD scale/displacements/evap against farm demand saving (drip + pricing):",
         "model": "While the SNWD secures critical urban/industrial water across Beijing–Tianjin and slows extreme groundwater depletion, it entails >RMB 500B capital expenditure, >345k resettlements, canal evaporation losses and dry-season flow cuts along Chang Jiang tributaries. Long-term resilience demands combining targeted SNWD urban supply with agricultural demand reform (drip/mulch irrigation, ditch lining, tiered water tariffs & drought-hardy wheat) because farming consumes >65% of regional supply."},
        {"uid": "ep2-eu-2", "booklet": "eval", "cp": "EP2",
         "tag": "8. [EP2 — Evaluating Three-North Shelterbelt vs Grids]",
         "weak": "Weak Band-2 answer: \"Planting huge forests across China stops every sandstorm effectively.\"",
         "cue": "Upgrade with precipitation threshold (<250 mm groundwater mining flaw) vs Shapotou straw checkerboards:",
         "model": "While Three-North Shelterbelt rows reduce boundary-layer wind speeds and storm frequency in semi-humid belts (>400 mm rain), planting thirsty fast-growing exotic poplars inside arid <250 mm steppes mines deep fossil groundwater faster than rain recharges it — causing water-table decline, mass die-off ('aged dying forests') and worse soil exposure. True desert margins (<250 mm) require non-irrigated Shapotou straw checkerboard barriers paired with hardy native shrubs and compensated grazing bans."},
    ]

    # ---------------- TIMED WORKOUTS (2 EP1 + 2 EP2) ----------------
    workouts = [
        {"uid": "ep1-cw-1", "booklet": "concepts", "cp": "EP1",
         "tag": "WORKOUT 9 [EP1 — 7 mins]", "mins": 7,
         "question": "Compare the physical characteristics and weathering processes of Hong Kong granite vs volcanic tuff, and explain how these differences produce distinct landforms such as Amah Rock (Sha Tin) and High Island / Tai Mo Shan. (8 marks)",
         "steps": [
             "Move 1 — Contrasting Cooling, Grain Size & Jointing (Granite vs Tuff)",
             "Move 2 — Differential Chemical Weathering (Hydrolysis along granite joints vs dense tuff)",
             "Move 3 — Amah Rock Two-Stage Formation (Subsurface spheroidal corestones → exhumation)",
             "Move 4 — High Island / Tai Mo Shan Volcanic Origin (Cooling contraction 120° vs erosion resistance)",
             "Move 5 — Named HK Examples Anchored Cleanly (Lion Rock / Castle Peak / Sai Kung)",
             "Move 6 — Exam-Trap Check (Volcanic builds highest peaks; salt crystallisation vs honeycomb)",
         ],
         "checklist": [
             "Crystal size & joint density directly linked to weathering speed",
             "Both chemical hydrolysis & subsurface→exhumation steps explained for tors",
             "Hexagonal ~120° cooling joints distinguished from granite unloading sheeting",
             "Accurate HK examples tied to correct rock type",
             "Explicit check that highest peaks (Tai Mo Shan 957 m) are volcanic tuff",
         ]},
        {"uid": "ep1-ew-1", "booklet": "eval", "cp": "EP1",
         "tag": "DRILL 5 [EP1 — 8 mins]", "mins": 8,
         "question": "Evaluate the effectiveness of structural slope stabilisation works (soil nailing, shotcrete, drainage) compared with non-structural management (GEO LPMitP, flexible barriers, landslip warnings) in tackling landslide hazards in Hong Kong. (6 marks)",
         "steps": [
             "Move 1 — Upfront Judgement (Hard + drainage cuts τ & raises τf locally; warnings/barriers guard large hillsides)",
             "Move 2 — Hard Engineering + Drainage Mechanisms (Soil nails ↑τf; horizontal drains bleed pore-water P)",
             "Move 3 — Hard Engineering Limits (Cost, aesthetics/habitat, weep-hole clogging blowout risk)",
             "Move 4 — Non-Structural Strengths & Evidence (60k Slope Catalogue, LPMitP, post-1977 casualty drop)",
             "Move 5 — Non-Structural Limits (Natural terrain extreme-rain surprises e.g. Sept 2023; private owner delays)",
             "Move 6 — Conditional Synthesis (High-risk urban slopes vs natural terrain; mandatory inspection + green finishes)",
         ],
         "checklist": [
             "Explicit Factor of Safety terms (Shear Strength τf vs Shear Stress τ & pore-water pressure)",
             "Hard + drainage + bio-engineering contrasted cleanly",
             "Limitations cover cost, ecology & private-slope maintenance lags",
             "Named HK bodies/cases cited (GEO, LPMitP, Po Shan / Ho Man Tin)",
             "Balanced conditional conclusion tying measures to slope ownership & terrain type",
         ]},
        {"uid": "ep2-cw-1", "booklet": "concepts", "cp": "EP2",
         "tag": "WORKOUT 10 [EP2 — 7 mins]", "mins": 7,
         "question": "Account for Hong Kong's dry cool winter vs hot wet summer under the East Asian monsoon system, and explain why inland cities such as Urumqi experience far larger annual temperature ranges and much lower rainfall. (8 marks)",
         "steps": [
             "Move 1 — Differential Specific Heat Capacity (Eurasian landmass vs Pacific/SCS Ocean)",
             "Move 2 — Winter Mechanism (Siberian High + Coriolis right → cool dry N/NE monsoon in HK)",
             "Move 3 — Summer Mechanism (Asian Thermal Low + Pacific High → humid onshore SE/SW monsoon rain)",
             "Move 4 — Additional HK Summer Rain Triggers (Monsoon troughs + tropical cyclones + Tai Mo Shan relief uplift)",
             "Move 5 — Inland Urumqi Temperature Range & Aridity (Continentality + interior distance + mountain rain shadow)",
             "Move 6 — Exam-Trap Check (Winds named by origin; Coriolis direction in NH)",
         ],
         "checklist": [
             "Differential heating & pressure reversal clearly traced across both seasons",
             "Coriolis right-hand deflection named cleanly for wind direction",
             "Adiabatic cooling mentioned for onshore monsoon / mountain rain",
             "Urumqi extreme ~39°C range linked to low heat capacity & dry continentality",
             "Quantitative HK (~16°C–29°C, ~2,400 mm) vs Urumqi (~-13°C–+24°C, <300 mm) figures included",
         ]},
        {"uid": "ep2-ew-1", "booklet": "eval", "cp": "EP2",
         "tag": "DRILL 6 [EP2 — 8 mins]", "mins": 8,
         "question": "Evaluate whether large-scale afforestation (Three-North Shelterbelt) and water diversion projects (South–North Water Diversion) can sustainably solve sandstorms and droughts in Northern China. (6 marks)",
         "steps": [
             "Move 1 — Clear Stand (Help urban deficits & semi-humid zones, BUT unsustainable alone without limits & reform)",
             "Move 2 — SNWD Merits vs Ecological/Socio-Economic Costs (Beijing relief vs RMB 500B, >345k displaced, evap)",
             "Move 3 — Demand-Side Water Reform (Drip irrigation, pricing & crop adjustment targeting >65% farm share)",
             "Move 4 — Three-North Shelterbelt Mechanics (Roughness cuts wind deflation) vs <250 mm Groundwater Trap",
             "Move 5 — Superior Desert Alternative (Shapotou straw checkerboards + native shrubs + grazing-ban subsidies)",
             "Move 6 — Conditional Synthesis (Match measure to local annual rainfall belt & rural livelihood support)",
         ],
         "checklist": [
             "Upfront evaluative judgement distinguishing supply vs ecological sustainability",
             "Both SNWD merits and concrete limitations (displacement/cost/evaporation) detailed",
             "Critical distinction between >400 mm shelterbelts & <250 mm thirsty poplar die-off",
             "Alternative low-groundwater options (Shapotou straw grids, drip irrigation) weighed",
             "Conditional verdict anchored by precipitation thresholds & cross-provincial subsidies",
         ]},
    ]

    return {
        "cps": [
            {"code": "EP1", "name": "Dynamic Earth (HK)", "short": "Dynamic Earth", "color": "#9A3412", "paper": "Paper 2"},
            {"code": "EP2", "name": "Weather & Climate", "short": "Weather & Climate", "color": "#0284C7", "paper": "Paper 2"},
        ],
        "flashcards": ep1_concept_cards + ep1_eval_cards + ep2_concept_cards + ep2_eval_cards,
        "matrices_concepts": [ep1_concept_matrix, ep2_concept_matrix],
        "matrices_eval": [ep1_eval_matrix, ep2_eval_matrix],
        "compares": compares,
        "drills": drills,
        "traps": traps,
        "upgrades": upgrades,
        "workouts": workouts,
    }


def main() -> None:
    passcode = (sys.argv[1] if len(sys.argv) > 1 else os.environ.get("GEO_PASSCODE", "")).strip()
    if not passcode:
        print("Usage: GEO_PASSCODE=... python3 scripts/build_ep1_ep2_revision.py [passcode]", file=sys.stderr)
        sys.exit(1)

    env = json.loads(DATA_ENC_PATH.read_text(encoding="utf-8"))
    salt = base64.b64decode(env["salt"])
    iterations = int(env.get("iterations", 210000))
    key = derive_key(passcode, salt, iterations)

    raw_plain = AESGCM(key).decrypt(base64.b64decode(env["iv"]), base64.b64decode(env["data"]), None)
    data = json.loads(raw_plain.decode("utf-8"))

    # Strip any prior EP1/EP2 additions cleanly (keeps CP1-CP7 byte-for-byte untouched)
    data["meta"]["title"] = "CP1–7 & EP1–2 Interactive Revision Hub"
    data["meta"]["cps"] = [c for c in data["meta"]["cps"] if c.get("code") not in ("EP1", "EP2")]
    data["matrices"]["concepts"] = [m for m in data["matrices"]["concepts"] if m.get("code") not in ("EP1", "EP2")]
    data["matrices"]["eval"] = [m for m in data["matrices"]["eval"] if m.get("code") not in ("EP1", "EP2")]
    for coll_key in ("flashcards", "compares", "drills", "traps", "upgrades", "workouts"):
        data[coll_key] = [x for x in data[coll_key] if x.get("cp") not in ("EP1", "EP2")]

    # Validate CP1-CP7 baseline remains completely intact
    assert len(data["meta"]["cps"]) == 7, len(data["meta"]["cps"])
    assert len(data["flashcards"]) == 112, len(data["flashcards"])
    assert len(data["matrices"]["concepts"]) == 7 and len(data["matrices"]["eval"]) == 7
    assert len(data["compares"]) == 48, len(data["compares"])
    assert len(data["drills"]) == 32, len(data["drills"])
    assert len(data["traps"]) == 28, len(data["traps"])
    assert len(data["upgrades"]) == 12, len(data["upgrades"])
    assert len(data["workouts"]) == 8, len(data["workouts"])

    add = ep1_ep2_payload()
    data["meta"]["cps"].extend(add["cps"])
    data["flashcards"].extend(add["flashcards"])
    data["matrices"]["concepts"].extend(add["matrices_concepts"])
    data["matrices"]["eval"].extend(add["matrices_eval"])
    data["compares"].extend(add["compares"])
    data["drills"].extend(add["drills"])
    data["traps"].extend(add["traps"])
    data["upgrades"].extend(add["upgrades"])
    data["workouts"].extend(add["workouts"])

    # Assert exact final totals across CP1-7 + EP1-2
    assert len(data["meta"]["cps"]) == 9
    assert len(data["flashcards"]) == 144
    assert len(data["matrices"]["concepts"]) == 9 and len(data["matrices"]["eval"]) == 9
    assert len(data["compares"]) == 64
    assert len(data["drills"]) == 44
    assert len(data["traps"]) == 40
    assert len(data["upgrades"]) == 20
    assert len(data["workouts"]) == 12

    # Assert Buddha's Hand Rock explicitly reflects sheeting by pressure release (no outdated block attribution)
    serialized = json.dumps(data, ensure_ascii=False, separators=(",", ":"))
    assert "Buddha's Hand Rock" in serialized
    assert "sheeting" in serialized.lower()
    plain_sha = hashlib.sha256(serialized.encode("utf-8")).hexdigest()

    # Encrypt preserving exact salt + iterations so mc/mc.enc.json stays 100% in sync
    iv_new = secrets.token_bytes(12)
    ct_new = AESGCM(key).encrypt(iv_new, serialized.encode("utf-8"), None)
    out_env = {
        "v": env.get("v", 1),
        "alg": "AES-256-GCM",
        "kdf": "PBKDF2-SHA256",
        "iterations": iterations,
        "salt": env["salt"],
        "iv": base64.b64encode(iv_new).decode("ascii"),
        "data": base64.b64encode(ct_new).decode("ascii"),
    }
    # Round-trip decrypt check prior to saving
    chk = json.loads(AESGCM(key).decrypt(iv_new, ct_new, None).decode("utf-8"))
    assert len(chk["flashcards"]) == 144 and len(chk["meta"]["cps"]) == 9

    DATA_ENC_PATH.write_text(json.dumps(out_env, separators=(",", ":")) + "\n", encoding="utf-8")
    print(
        f"BUILT_EP1_EP2_REVISION_OK: CPs={len(chk['meta']['cps'])}, "
        f"flashcards={len(chk['flashcards'])}, matrices={len(chk['matrices']['concepts'])+len(chk['matrices']['eval'])}, "
        f"compares={len(chk['compares'])}, drills={len(chk['drills'])}, traps={len(chk['traps'])}, "
        f"upgrades={len(chk['upgrades'])}, workouts={len(chk['workouts'])}, plain_sha={plain_sha[:16]}"
    )


if __name__ == "__main__":
    main()
