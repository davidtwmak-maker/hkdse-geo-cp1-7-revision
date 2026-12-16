#!/usr/bin/env python3
"""
Build script for HKDSE Geography Revision Hub — DBQ Data Lab (CP7 2012PP–2026).

1. Converts verified PNG crops from the audit corpus into crisp, lightweight WebP
   assets under dbq/assets/cp7/ (max width 1400 px, quality 88, method 6).
2. Emits structured dataset dbq/dbq-lab.json covering:
   - Stimulus Presentation Taxonomy (6 modalities, 4-rung narrative ladder, 4 design moves)
   - Data-Handling Cognitive Taxonomy (6 categories, 44 sub-parts, 162 marks)
   - All 9 official HKEAA CP7 DBQs (2012PP–2026) with verbatim stems & design notes
3. Validates all asset paths, mark totals, and taxonomy cross-references.
"""

import json
import os
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
SRC_CROPS = Path(
    "/home/antigravity/.gemini/jetski/brain/v1/default/jetski_remote_agents_3p_devbox/"
    "fb0c6282-1072-411f-a539-758e6b48be86/cp7_crops"
)
OUT_ASSET_DIR = ROOT / "dbq" / "assets" / "cp7"
OUT_JSON_PATH = ROOT / "dbq" / "dbq-lab.json"

MAX_WIDTH = 1400
WEBP_QUALITY = 88


def build_payload():
    return {
        "version": "2026-12-16",
        "modulesCovered": ["CP7"],
        "boundaryNote": (
            "Covers all 9 Paper 1 Section B/C CP7 Data-Based Questions (2012PP–2026). "
            "Note: 2026 Paper 1 Section B Q1 was an 18-mark Fieldwork-Based Question (FBQ) "
            "on urban microclimate under CP4 and is excluded from the Section C DBQ corpus."
        ),
        "summary": {
            "totalPapers": 9,
            "totalStimuli": 25,
            "embeddedPanels": 30,
            "totalSubparts": 44,
            "totalMarks": 162,
            "higherOrderPct": 88.9,
            "literalPct": 11.1,
        },
        "modalities": [
            {
                "id": "time_series",
                "label": "Time-Series Line / Anomaly Graphs",
                "numberedCount": 7,
                "embeddedCount": 0,
                "occurrences": [
                    "2012PP Fig 4b",
                    "2012 Fig 4a",
                    "2012 Fig 4b",
                    "2015 Fig 4b",
                    "2021 Fig 5a",
                    "2022 Fig 5a",
                    "2025 Fig 5a",
                ],
                "designFeatures": (
                    "Dual y-axes with mismatched units or scales (CO2 ppm vs N2O ppb; smooth CO2 vs jagged "
                    "temperature anomalies); starred anomaly baselines in footnotes (1951–1980, 1961–1990, 1901–2000); "
                    "vertical climate summit milestone lines superimposed on rising emission curves."
                ),
            },
            {
                "id": "scenario",
                "label": "Future Projection / Scenario Curves",
                "numberedCount": 1,
                "embeddedCount": 0,
                "occurrences": ["2012 Fig 4c"],
                "designFeatures": (
                    "Historical baseline curve (1900–2000) bifurcating into contrasting future pathways "
                    "(Scenario X vs Scenario Y) paired with embedded socio-economic and technology driver callout boxes."
                ),
            },
            {
                "id": "table",
                "label": "Statistical & Comparative Tables",
                "numberedCount": 6,
                "embeddedCount": 2,
                "occurrences": [
                    "2017 Table 4b",
                    "2017 Table 4c",
                    "2019 Table 5a",
                    "2019 Fig 5b (embedded P/Q/R/S table)",
                    "2021 Table 5b",
                    "2025 Table 5c",
                    "2026 Table 5a",
                    "2026 Fig 5b (embedded NZ vs Pacific mini-table)",
                ],
                "designFeatures": (
                    "Compact 3-year time slices (e.g. 1995/2005/2015, 1976/1996/2016, 2013/2017/2023) deliberately mixing "
                    "physical indicators (CO2, forest cover, SST, sea level) with human indicators (GDP per capita, "
                    "fuel mix, renewable investment, total vs per-capita emissions)."
                ),
            },
            {
                "id": "map",
                "label": "Spatial / Thematic Maps",
                "numberedCount": 3,
                "embeddedCount": 2,
                "occurrences": [
                    "2015 Fig 4a (Arctic polar)",
                    "2019 Fig 5b (world locator)",
                    "2021 Fig 5c (Australia)",
                    "2025 Fig 5b (Arctic polar)",
                    "2026 Fig 5b (SW Pacific archipelagos)",
                ],
                "designFeatures": (
                    "Polar azimuthal projections with sea-ice extent overlays (1979 vs 2011/2019); thematic resource "
                    "layers (coal mines, deserts, potential oil reserves, Northern Sea Route); latitude markers "
                    "(23.5°S, 0°, 66.5°N) acting as hidden physical clues."
                ),
            },
            {
                "id": "photo",
                "label": "Photographs (Diachronic & Contextual)",
                "numberedCount": 4,
                "embeddedCount": 2,
                "occurrences": [
                    "2012PP Fig 4a (1948/2002/2006 glacier)",
                    "2021 Fig 5d (1976/2016 coral)",
                    "2022 Fig 5b (HK urban landscapes)",
                    "2022 Fig 5c (green buildings)",
                    "2026 Fig 5b (coconut farming & kayaking)",
                    "2026 Fig 5c (annotated Measure X photo)",
                ],
                "designFeatures": (
                    "Two core roles: (1) diachronic before/after pairs proving physical change without words; "
                    "(2) unlabelled contextual or solution photos forcing candidates to extract concepts "
                    "(canyon effect, vertical greening, eco-tourism, cash crops) visually."
                ),
            },
            {
                "id": "diagram",
                "label": "Conceptual & Engineering Diagrams",
                "numberedCount": 1,
                "embeddedCount": 1,
                "occurrences": [
                    "2017 Fig 4a (radiation balance P/Q/R)",
                    "2026 Fig 5c (Measure X cross-section)",
                ],
                "designFeatures": (
                    "Textbook or engineering schematics stripped of labels and masked (P, Q, R or Measure X), "
                    "requiring conceptual decoding or spatial-mechanics explanation before evaluation."
                ),
            },
        ],
        "narrativeLadder": [
            {
                "rung": 1,
                "title": "Driver / Trend Evidence",
                "description": "Fossil fuel mix, forest cover loss, and rising CO2 / N2O concentrations establish the human forcing.",
                "examples": "2012PP Fig 4b · 2012 Fig 4a · 2015 Fig 4b · 2017 Table 4b · 2019 Table 5a · 2021 Fig 5a · 2025 Fig 5a · 2026 Table 5a",
            },
            {
                "rung": 2,
                "title": "Physical Mechanism / Thermal Response",
                "description": "Radiation budget (shortwave incoming vs longwave trapping/counter-radiation), ice-albedo feedback, or seawater thermal expansion.",
                "examples": "2012 Fig 4b · 2017 Fig 4a · 2019 Q5(a)(ii) · 2021 Fig 5a · 2022 Fig 5a · 2025 Fig 5a+5b · 2026 Table 5a",
            },
            {
                "rung": 3,
                "title": "Place-Specific Spatial / Economic Impact",
                "description": "Before/after photographs or regional thematic maps + socio-economic profiles translate global warming into local impacts.",
                "examples": "2012PP Fig 4a (Alps) · 2015/2025 Arctic · 2021 Fig 5c+5d (GBR) · 2022 Fig 5b (HK UHI) · 2026 Fig 5b (Pacific Islands)",
            },
            {
                "rung": 4,
                "title": "Named Policy / Technology / Cooperation Evaluation",
                "description": "A fixed 4-mark final sub-part testing trade-offs, equity, cost, and feasibility anchored in stimulus constraints.",
                "examples": "2012PP Fig 4b · 2012 Fig 4c · 2015 Fig 4b · 2017 Table 4c · 2019 Fig 5b · 2021 Fig 5c · 2022 Fig 5c · 2025 Table 5c · 2026 Fig 5c",
            },
        ],
        "designMoves": [
            {
                "id": "anonymisation",
                "title": "Controlled Anonymisation (P/Q/R/S, Area X, Measure X)",
                "summary": (
                    "HKEAA masks features or countries when naming them would invite memorised textbook essays instead of data reading: "
                    "2017 masks radiation arrows P/Q/R; 2019 masks UK, Saudi Arabia, India, and Brazil as P/Q/R/S; 2021 masks the "
                    "Great Barrier Reef as Area X; 2026 masks a hybrid mangrove-boulder seawall as Measure X."
                ),
                "examples": "Recent shift (2021–2026): real countries and treaties (Australia, HK, Pacific Islands, NZ, Kyoto, Paris 1.5°C) are named openly alongside masked local measures.",
            },
            {
                "id": "metric_traps",
                "title": "Metric, Scale & Baseline Traps",
                "summary": (
                    "Dual-axis graphs pair identical 250–400 tick scales with 1,000x unit gaps (ppm vs ppb in 2012 Fig 4a) or smooth CO2 vs "
                    "noisy anomalies (2021/2025). Seven papers use starred anomaly baselines (1951–1980, 1961–1990, 1901–2000, 1991–2020), "
                    "while 2017 Table 4c contrasts Total vs Per Capita emissions."
                ),
                "examples": "Common error: calling +0.40°C an absolute temperature, confusing +85 mm sea-level change with absolute elevation, or ignoring per-capita equity.",
            },
            {
                "id": "selective_routing",
                "title": "Composite Figures & Selective Data Routing",
                "summary": (
                    "Since 2019, single numbered Figures bundle 2–3 sub-artefacts (e.g., 2019 Fig 5b map + 9-column table; 2026 Fig 5b map + "
                    "GDP/languages mini-table + 2 economic photos). Each sub-part requires routing only the relevant subset of clues."
                ),
                "examples": "2026 Candidates' Performance Report (p.57) flagged candidates misusing '16 official languages' in coastal engineering challenges 5(c)(ii) instead of NZ resettlement 5(d).",
            },
            {
                "id": "evolution",
                "title": "Chronological Shift (2012–2017 → 2019–2026)",
                "summary": (
                    "Early papers (2012PP–2017) emphasised global curves, map arithmetic (2015), and provided radiation schematics (2017). "
                    "Middle papers (2019–2022) tested diagram drawing (2019), single-nation profiles (2021), and HK UHI synthesis (2022). "
                    "Recent papers (2025–2026) demand positive feedback loops (ice-albedo), thermal expansion, and named diplomatic frameworks."
                ),
                "examples": "Compare 2015 vs 2025 Arctic maps: HKEAA dropped area arithmetic, added the Northern Sea Route, and reversed the causal arrow to ice-albedo warming.",
            },
        ],
        "categories": [
            {
                "id": "cat1",
                "code": "Cat 1",
                "shortLabel": "Extract & Calculate",
                "label": "Extract, Identify, Measure & Calculate",
                "subparts": 4,
                "pctSubparts": 9.1,
                "marks": 8,
                "pctMarks": 4.9,
                "typicalMarks": "1–3 marks",
                "color": "#64748b",
                "whatHkeaaAsks": (
                    "Decode masked diagram labels (P, Q, R in 2017), state visible landscape change across diachronic photos "
                    "(2012PP 4(a)(i)), or measure map polygons and compute percentage change (2015 4(a)(i)–(ii))."
                ),
                "examinerPitfalls": (
                    "Omitting area units (costs 1 of 2 marks in 2015 4(a)(i)) or swapping solar shortwave incoming radiation "
                    "with surface reflection / terrestrial longwave radiation."
                ),
            },
            {
                "id": "cat2",
                "code": "Cat 2",
                "shortLabel": "Trends & Comparisons",
                "label": "Describe Trends & Quantitative Comparisons",
                "subparts": 4,
                "pctSubparts": 9.1,
                "marks": 10,
                "pctMarks": 6.2,
                "typicalMarks": "2–4 marks",
                "color": "#0284c7",
                "whatHkeaaAsks": (
                    "Identify overall direction, turning points (post-2002 surge in China), amplitude gaps (HK vs World in 2022), "
                    "steady vs fluctuating curves (2025 5(a)(i)), or multi-country emission cuts across total and per-capita metrics (2017 4(c)(i))."
                ),
                "examinerPitfalls": (
                    "Copying raw table numbers without comparative synthesis (failing to contrast rate, fluctuation, or total vs per-capita direction)."
                ),
            },
            {
                "id": "cat3",
                "code": "Cat 3",
                "shortLabel": "Mechanisms & Causal Links",
                "label": "Relate, Explain & Synthesise Data to Mechanisms",
                "subparts": 17,
                "pctSubparts": 38.6,
                "marks": 73,
                "pctMarks": 45.1,
                "typicalMarks": "2–6 marks",
                "color": "#1b365d",
                "whatHkeaaAsks": (
                    "The core engine of CP7 DBQs: either explaining trends via fossil-fuel/forest/GDP drivers (3A) or wiring "
                    "data into atmospheric physics — longwave absorption, counter-radiation, ice-albedo feedback (2025), UHI (2022), "
                    "and thermal expansion + land-ice melt (2026)."
                ),
                "examinerPitfalls": (
                    "Writing 'CO2 absorbs solar radiation' (0 marks in 2015 & 2019), claiming sea-ice melting directly raises sea level "
                    "(2026 MS p.57), or omitting thermal expansion of seawater."
                ),
            },
            {
                "id": "cat4",
                "code": "Cat 4",
                "shortLabel": "Construct Diagrams",
                "label": "Construct / Transform Conceptual Diagrams",
                "subparts": 1,
                "pctSubparts": 2.3,
                "marks": 3,
                "pctMarks": 1.9,
                "typicalMarks": "3 marks",
                "color": "#7c3aed",
                "whatHkeaaAsks": (
                    "Draw and annotate an accurate atmospheric radiation schematic from memory under exam conditions "
                    "(2019 5(a)(ii)), then reference that student-drawn diagram in 5(a)(iii)."
                ),
                "examinerPitfalls": (
                    "2019 Performance Report (p.57): many candidates mislabelled terrestrial longwave radiation as 'surface reflection' "
                    "or 'shortwave radiation', and solar radiation as 'longwave radiation'."
                ),
            },
            {
                "id": "cat5",
                "code": "Cat 5",
                "shortLabel": "Place Impacts & Mechanics",
                "label": "Infer Place-Specific Impacts, Factors or Strategy Mechanics",
                "subparts": 10,
                "pctSubparts": 22.7,
                "marks": 36,
                "pctMarks": 22.2,
                "typicalMarks": "3–5 marks",
                "color": "#047857",
                "whatHkeaaAsks": (
                    "Translate maps, photos, and profiles into local consequences or strategy mechanics: short- vs long-term meltwater "
                    "on Swiss farms (2012PP), Arctic pros/cons (2015/2025), coral bleaching & solar suitability in Australia (2021), "
                    "and Pacific Island economic losses + Measure X wave-breaking engineering & constraints (2026)."
                ),
                "examinerPitfalls": (
                    "Naming a photo activity ('canoeing') without explaining income/tourism loss, confusing coastal grass/soil (Measure X) "
                    "for stormwater infiltration, or importing irrelevant table rows into engineering challenges."
                ),
            },
            {
                "id": "cat6",
                "code": "Cat 6",
                "shortLabel": "Data-Anchored Evaluation",
                "label": "Data-Anchored Evaluation & Policy Judgement",
                "subparts": 8,
                "pctSubparts": 18.2,
                "marks": 32,
                "pctMarks": 19.8,
                "typicalMarks": "4 marks (fixed)",
                "color": "#b45309",
                "whatHkeaaAsks": (
                    "Deliver a balanced 4-mark judgement with a clear stance ('Comment on', 'Evaluate', 'Discuss whether', 'Discuss effectiveness'), "
                    "either Stimulus-Bound (China coal mix, EU vs Global, P/Q/R, AU solar, HK green buildings) or Semi-Open Policy "
                    "(MDC vs LDC equity, Paris 1.5°C, NZ resettlement)."
                ),
                "examinerPitfalls": (
                    "Merely describing the graph without arguments (0 marks in 2015 4(c)), ignoring anonymised country profiles "
                    "(2019 P/Q/R), failing to state a stance, or overlooking host capacity/development gaps (2026 NZ)."
                ),
            },
        ],
        "papers": [
            {
                "id": "2012PP-Q4",
                "module": "CP7",
                "year": "2012PP",
                "yearSort": 2011,
                "qNum": "Q4",
                "caseAnchor": "Swiss Alps & China",
                "totalMarks": 18,
                "introFrame": (
                    "4. Photographs in Figure 4a were taken in Switzerland in three different years. "
                    "Figure 4b shows the energy consumption in China from 1990 to 2009."
                ),
                "narrativeArc": "Local glacier retreat (Fig 4a) → farming hydrology → China coal surge (Fig 4b) → energy budget → Chinese mitigation",
                "designNotes": (
                    "A bold trans-continental pairing: China's post-2002 coal kink (Fig 4b) teleconnected via the atmospheric energy budget "
                    "to Swiss Alpine glacier retreat (Fig 4a). Unequal photo intervals (1948 → 2002 → 2006) visually signal accelerating melt, "
                    "while 4(a)(ii) tests temporal opposition (short-term meltwater floods vs long-term irrigation deficit)."
                ),
                "stimuli": [
                    {
                        "id": "2012PP_Q4_Fig4a",
                        "label": "Figure 4a",
                        "caption": "Tri-year photographs of a Swiss glacier in 1948, 2002, and 2006 showing rapid tongue retreat and moraine/bedrock exposure",
                        "img": "dbq/assets/cp7/2012PP_Q4_Fig4a.webp",
                        "kind": "Photo",
                        "modalities": ["photo"],
                        "credit": "HKEAA HKDSE Geography 2012 Practice Paper (Paper 1 Q4)",
                    },
                    {
                        "id": "2012PP_Q4_Fig4b",
                        "label": "Figure 4b",
                        "caption": "Energy consumption in China from 1990 to 2009 by fuel type (million tonnes coal equivalent), highlighting coal dominance and post-2002 acceleration",
                        "img": "dbq/assets/cp7/2012PP_Q4_Fig4b.webp",
                        "kind": "Diagram",
                        "modalities": ["time_series"],
                        "credit": "HKEAA HKDSE Geography 2012 Practice Paper (Paper 1 Q4)",
                    },
                ],
                "subparts": [
                    {
                        "part": "4(a)(i)",
                        "command": "Describe",
                        "stem": "Refer to Figure 4a. Describe the changes of the natural environment.",
                        "marks": 2,
                        "anchors": ["Figure 4a"],
                        "category": "cat1",
                        "demand": "Decode diachronic photo retreat (glacier/ice shrinkage, bare rock & moraine exposure, accelerating 2002–2006).",
                        "trapNote": "State visible physical changes over the 3 years rather than jumping straight to causes.",
                    },
                    {
                        "part": "4(a)(ii)",
                        "command": "Account for",
                        "stem": "Account for the short-term and long-term impact on the farming community nearby brought by the changes in the natural environment.",
                        "marks": 5,
                        "anchors": ["Figure 4a"],
                        "category": "cat5",
                        "demand": "Infer temporal hydrological shift: short-term meltwater surge/flooding/landslides vs long-term dry-season water shortage & crop yield drop.",
                        "trapNote": "Must address BOTH short-term and long-term impacts explicitly.",
                    },
                    {
                        "part": "4(b)(i)",
                        "command": "Describe",
                        "stem": "Refer to Figure 4b. Describe the trend of the energy consumption in China since 1990.",
                        "marks": 2,
                        "anchors": ["Figure 4b"],
                        "category": "cat2",
                        "demand": "Read overall rise, post-2002 steepening in coal, and overwhelming dominance of coal over oil, gas & HEP/nuclear/wind.",
                        "trapNote": "Note the clear inflection point around 2001–2002 rather than describing a uniform straight line.",
                    },
                    {
                        "part": "4(b)(ii)",
                        "command": "Explain (how does ... associate with)",
                        "stem": "In terms of the atmospheric energy budget, how does the trend of energy consumption in China associate with the changes of the natural environment in Switzerland?",
                        "marks": 5,
                        "anchors": ["Figure 4b", "Figure 4a"],
                        "category": "cat3",
                        "demand": "Chain fossil-fuel combustion → CO2 emission → absorption of terrestrial longwave radiation & counter-radiation → global warming → Swiss glacier melting.",
                        "trapNote": "Must explicitly frame the mechanism via the atmospheric energy budget (longwave trapping), not vague 'heat rises'.",
                    },
                    {
                        "part": "4(b)(iii)",
                        "command": "Comment on",
                        "stem": "Comment on the strategies of energy consumption that the Chinese government could adopt to slow down the changes described in (a)(i).",
                        "marks": 4,
                        "anchors": ["Figure 4b"],
                        "category": "cat6",
                        "demand": "Propose and evaluate strategies relative to China's coal-heavy mix (renewables, nuclear, energy efficiency) against capital cost, grid/industrial inertia & energy security.",
                        "trapNote": "Comment means evaluate pros/feasibility/limits, not merely list clean energy types.",
                    },
                ],
            },
            {
                "id": "2012-Q4",
                "module": "CP7",
                "year": "2012",
                "yearSort": 2012,
                "qNum": "Q4",
                "caseAnchor": "Global (1500–2100)",
                "totalMarks": 18,
                "introFrame": (
                    "4. Figure 4a shows the changes in atmospheric concentration of two greenhouse gases. "
                    "Figure 4b shows the changes in global mean surface temperature. "
                    "Figure 4c shows the predicted global surface warming under emission scenarios X and Y."
                ),
                "narrativeArc": "Post-1900 CO2 & N2O surge (Fig 4a) → +0.5°C temp anomaly (Fig 4b) → Scenario X vs Y bifurcation (Fig 4c) → cooperation hurdles",
                "designNotes": (
                    "Classic IPCC-style global trilogy. Figure 4a places CO2 (ppm) and N2O (ppb) on identical 250–400 y-axes—a 1,000x scale "
                    "difference hidden in the units—and Q4(a)(i) uses 'respectively' to force separate human sources for each gas. "
                    "Figure 4c embeds causal driver boxes directly into the projection chart."
                ),
                "stimuli": [
                    {
                        "id": "2012_Q4_Fig4a",
                        "label": "Figure 4a",
                        "caption": "Dual-axis time series (1500–2000) of atmospheric CO2 (ppm, left) and N2O (ppb, right) concentrations",
                        "img": "dbq/assets/cp7/2012_Q4_Fig4a.webp",
                        "kind": "Diagram",
                        "modalities": ["time_series"],
                        "credit": "HKEAA HKDSE Geography 2012 Paper 1 Q4",
                    },
                    {
                        "id": "2012_Q4_Fig4b",
                        "label": "Figure 4b",
                        "caption": "Global mean surface temperature difference from 1961–1990 average (°C, 1850–2000+) with annual dots and shaded uncertainty range",
                        "img": "dbq/assets/cp7/2012_Q4_Fig4b.webp",
                        "kind": "Diagram",
                        "modalities": ["time_series"],
                        "credit": "HKEAA HKDSE Geography 2012 Paper 1 Q4",
                    },
                    {
                        "id": "2012_Q4_Fig4c",
                        "label": "Figure 4c",
                        "caption": "Predicted global surface warming (1900–2100) under Emission Scenario X (fossil-fuel intensive) vs Scenario Y (clean/efficient tech)",
                        "img": "dbq/assets/cp7/2012_Q4_Fig4c.webp",
                        "kind": "Diagram",
                        "modalities": ["scenario"],
                        "credit": "HKEAA HKDSE Geography 2012 Paper 1 Q4",
                    },
                ],
                "subparts": [
                    {
                        "part": "4(a)(i)",
                        "command": "Explain",
                        "stem": "Refer to Figure 4a. Explain the changes in concentration of two greenhouse gases respectively after 1900.",
                        "marks": 4,
                        "anchors": ["Figure 4a"],
                        "category": "cat3",
                        "demand": "Note sharp post-1900 increase for both gases and give distinct human drivers for CO2 (fossil fuels, deforestation) vs N2O (nitrogen fertilisers, livestock/industry).",
                        "trapNote": "Watch 'respectively' and dual units (CO2 in ppm vs N2O in ppb).",
                    },
                    {
                        "part": "4(a)(ii)",
                        "command": "Account for",
                        "stem": "Account for the relationship between the above changes and the changes in global mean surface temperature as shown in Figure 4b.",
                        "marks": 4,
                        "anchors": ["Figure 4a", "Figure 4b"],
                        "category": "cat3",
                        "demand": "Connect post-1900 GHG acceleration to rising temperature anomaly (-0.5°C to +0.5°C) via enhanced greenhouse longwave trapping.",
                        "trapNote": "Reference the 1961–1990 baseline anomaly rather than calling +0.5°C an absolute global temperature.",
                    },
                    {
                        "part": "4(b)(i)",
                        "command": "Describe and explain",
                        "stem": "Refer to Figure 4c. Describe and explain the different results of global surface warming brought by emission scenarios X and Y.",
                        "marks": 2,
                        "anchors": ["Figure 4c"],
                        "category": "cat3",
                        "demand": "Contrast X (~+3.5°C steep rise from rapid growth + fossil fuels) vs Y (~+0.4°C levelling off from stable growth + clean/efficient tech).",
                        "trapNote": "Quote the embedded callout driver boxes directly to earn the explanation mark.",
                    },
                    {
                        "part": "4(b)(ii)",
                        "command": "Explain (how could)",
                        "stem": "How could inter-governmental cooperation help to achieve emission scenario Y?",
                        "marks": 4,
                        "anchors": ["Figure 4c"],
                        "category": "cat5",
                        "demand": "Map international mechanisms (binding emission targets, green tech transfer, climate finance, carbon trading) onto Scenario Y's clean-tech pathway.",
                        "trapNote": "Link cooperation tools specifically to clean energy and efficiency in Scenario Y.",
                    },
                    {
                        "part": "4(b)(iii)",
                        "command": "Account for",
                        "stem": "Account for the factors which may affect the effectiveness of inter-governmental cooperation in (b)(ii).",
                        "marks": 4,
                        "anchors": ["Figure 4c"],
                        "category": "cat5",
                        "demand": "Analyse MDC vs LDC equity disputes, economic growth priorities, high abatement cost, weak enforcement/free-riding, and political shifts.",
                        "trapNote": "Only CP7 DBQ ending with an analytical 'Account for factors' prompt rather than 'Discuss whether'.",
                    },
                ],
            },
            {
                "id": "2015-Q4",
                "module": "CP7",
                "year": "2015",
                "yearSort": 2015,
                "qNum": "Q4",
                "caseAnchor": "Arctic Region & Global / EU",
                "totalMarks": 18,
                "introFrame": (
                    "4. Figure 4a shows some information of the Arctic region and the surrounding areas. "
                    "Figure 4b shows the amount of carbon dioxide emission from 1979 to 2012 and international efforts to combat climate change."
                ),
                "narrativeArc": "Arctic sea-ice map arithmetic (Fig 4a) → CO2–melt mechanism (Fig 4b+4a) → Arctic pros/cons → climate summit evaluation",
                "designNotes": (
                    "The only CP7 DBQ featuring direct map-area measurement (accepted MS range: 4.3M–5.2M km², -27.8% to -40.3%). "
                    "Figure 4b pioneers HKEAA's policy-timeline overlay—placing Rio, Kyoto, and Bali boxes above a rising global CO2 curve "
                    "contrasted against a flat EU curve."
                ),
                "stimuli": [
                    {
                        "id": "2015_Q4_Fig4a",
                        "label": "Figure 4a",
                        "caption": "Polar projection Arctic map showing 1979 vs 2011 sea ice extent, polar bear habitats, potential oil reserves, settlements, and map scale (1 cm to 430 km)",
                        "img": "dbq/assets/cp7/2015_Q4_Fig4a.webp",
                        "kind": "Map",
                        "modalities": ["map"],
                        "credit": "HKEAA HKDSE Geography 2015 Paper 1 Q4",
                    },
                    {
                        "id": "2015_Q4_Fig4b",
                        "label": "Figure 4b",
                        "caption": "Global vs European Union CO2 emissions (1979–2012) annotated with Rio Earth Summit, Kyoto Summit/Protocol, and Bali Conference",
                        "img": "dbq/assets/cp7/2015_Q4_Fig4b.webp",
                        "kind": "Diagram",
                        "modalities": ["time_series"],
                        "credit": "HKEAA HKDSE Geography 2015 Paper 1 Q4",
                    },
                ],
                "subparts": [
                    {
                        "part": "4(a)(i)",
                        "command": "Calculate",
                        "stem": "Refer to Figure 4a. The sea ice extent of the Arctic Ocean in 1979 is approximately 7 200 000 km² in the figure. Calculate the area of sea ice extent in 2011.",
                        "marks": 2,
                        "anchors": ["Figure 4a"],
                        "category": "cat1",
                        "demand": "Estimate 2011 sea-ice area from the map scale / polygon proportion (MS range: 4 300 000 – 5 200 000 km²).",
                        "trapNote": "2015 MS explicitly docks 1 of 2 marks if km² unit is missing.",
                    },
                    {
                        "part": "4(a)(ii)",
                        "command": "Find out",
                        "stem": "Find out the percentage change in sea ice extent between 1979 and 2011.",
                        "marks": 1,
                        "anchors": ["Figure 4a"],
                        "category": "cat1",
                        "demand": "Compute relative shrinkage ((2011 - 1979) / 1979 × 100%, MS range: -27.8% to -40.3%).",
                        "trapNote": "Include the minus sign or state 'decreased by ...%'.",
                    },
                    {
                        "part": "4(b)(i)",
                        "command": "Explain (how did)",
                        "stem": "Refer to Figures 4a and 4b. How did the change in the amount of carbon dioxide emission lead to the areal change of sea ice extent?",
                        "marks": 6,
                        "anchors": ["Figure 4a", "Figure 4b"],
                        "category": "cat3",
                        "demand": "Link rising global CO2 (~19.5→34.5 Gt) → blocks/absorbs terrestrial longwave radiation → trapped heat / counter-radiation → global warming → sea-ice melt.",
                        "trapNote": "2015 MS strictly zero-marks claiming CO2 absorbs solar radiation or blaming glacier/ice-cap melt instead of sea ice.",
                    },
                    {
                        "part": "4(b)(ii)",
                        "command": "Discuss (how might ... both positive and negative)",
                        "stem": "How might the areal change of sea ice extent you found out in (a)(ii) bring about both positive and negative impact to the Arctic region?",
                        "marks": 5,
                        "anchors": ["Figure 4a"],
                        "category": "cat5",
                        "demand": "Positive: shorter sea transport routes, offshore oil exploitation, fishing. Negative: polar bear habitat loss, native hunting disruption, drifting ice hazards, disrupted ice transport.",
                        "trapNote": "Use map symbols carefully—2015 MS distinguishes offshore oil access vs land reserves.",
                    },
                    {
                        "part": "4(c)",
                        "command": "Evaluate",
                        "stem": "Refer to Figure 4b. Evaluate the effectiveness of international cooperation in controlling global carbon dioxide emission.",
                        "marks": 4,
                        "anchors": ["Figure 4b"],
                        "category": "cat6",
                        "demand": "Contrast EU stabilisation (~4 Gt) with relentless global surge (~23→34.5 Gt) across Rio/Kyoto/Bali and argue LDC/MDC non-cooperation vs partial EU/tech success.",
                        "trapNote": "2015 MS warns: describing the curves alone without follow-up analytical arguments scores 0 marks.",
                    },
                ],
            },
            {
                "id": "2017-Q4",
                "module": "CP7",
                "year": "2017",
                "yearSort": 2017,
                "qNum": "Q4",
                "caseAnchor": "Global + USA, UK, China, India",
                "totalMarks": 18,
                "introFrame": (
                    "4. Figure 4a shows the radiation activities in the atmosphere. Table 4b shows the data related to global temperature "
                    "anomalies from 1990 to 2015. Table 4c shows the carbon dioxide emissions of four countries in 1994, 2004 and 2014."
                ),
                "narrativeArc": "Decode P/Q/R radiation (Fig 4a) → human drivers in Table 4b → total vs per-capita cuts (Table 4c) → MDC vs LDC responsibility",
                "designNotes": (
                    "Masterclass in structured table design: Table 4b orders the four causal steps left-to-right (forest loss + fossil fuels → "
                    "CO2 ppm → +0.9°C anomaly), while Table 4c splits USA/UK/China/India across Total vs Per Capita emissions to engineer a "
                    "textbook climate-justice dilemma in 4(c)(ii)."
                ),
                "stimuli": [
                    {
                        "id": "2017_Q4_Fig4a",
                        "label": "Figure 4a",
                        "caption": "Schematic atmospheric radiation diagram with masked labels P (incoming solar), Q (outgoing longwave), and R (counter-radiation)",
                        "img": "dbq/assets/cp7/2017_Q4_Fig4a.webp",
                        "kind": "Diagram",
                        "modalities": ["diagram"],
                        "credit": "HKEAA HKDSE Geography 2017 Paper 1 Q4",
                    },
                    {
                        "id": "2017_Q4_Table4b",
                        "label": "Table 4b",
                        "caption": "Global forest area, fossil fuel consumption, mean atmospheric CO2 concentration, and temperature anomalies (1990–2015)",
                        "img": "dbq/assets/cp7/2017_Q4_Table4b.webp",
                        "kind": "Table",
                        "modalities": ["table"],
                        "credit": "HKEAA HKDSE Geography 2017 Paper 1 Q4",
                    },
                    {
                        "id": "2017_Q4_Table4c",
                        "label": "Table 4c",
                        "caption": "Total (million tonnes) vs per capita (tonnes) CO2 emissions for USA, UK, China, and India in 1994, 2004, and 2014",
                        "img": "dbq/assets/cp7/2017_Q4_Table4c.webp",
                        "kind": "Table",
                        "modalities": ["table"],
                        "credit": "HKEAA HKDSE Geography 2017 Paper 1 Q4",
                    },
                ],
                "subparts": [
                    {
                        "part": "4(a)(i)",
                        "command": "Identify",
                        "stem": "Refer to Figure 4a. Identify the atmospheric radiation represented by P, Q and R.",
                        "marks": 3,
                        "anchors": ["Figure 4a"],
                        "category": "cat1",
                        "demand": "Name P (incoming solar / shortwave radiation), Q (outgoing terrestrial / longwave radiation), and R (counter-radiation / re-emitted longwave).",
                        "trapNote": "Note that Q appears twice (to cloud and escaping to space) — both represent terrestrial longwave radiation.",
                    },
                    {
                        "part": "4(a)(ii)",
                        "command": "Explain",
                        "stem": "Explain how the radiation activities shown in Figure 4a maintain the atmospheric temperature.",
                        "marks": 3,
                        "anchors": ["Figure 4a"],
                        "category": "cat3",
                        "demand": "Explain the natural greenhouse balance: ground absorbs shortwave P, emits longwave Q, GHGs/clouds absorb Q and emit R back to warm the lower atmosphere.",
                        "trapNote": "Focus on normal thermal equilibrium here before introducing human intensification in 4(b).",
                    },
                    {
                        "part": "4(b)",
                        "command": "Account for",
                        "stem": "Refer to Figure 4a and Table 4b. Account for the relationship between human activities and global warming.",
                        "marks": 4,
                        "anchors": ["Figure 4a", "Table 4b"],
                        "category": "cat3",
                        "demand": "Cite deforestation (-129M ha) and rising fossil fuels (+3,400 Mtoe) → CO2 rises (354→399 ppm) → greater absorption of Q & stronger R → +0.9°C anomaly.",
                        "trapNote": "Must weave BOTH Table 4b human indicators AND Figure 4a processes (Q/R) together.",
                    },
                    {
                        "part": "4(c)(i)",
                        "command": "Compare",
                        "stem": "Refer to Table 4c. Compare the effectiveness of reducing carbon dioxide emissions among different countries.",
                        "marks": 4,
                        "anchors": ["Table 4c"],
                        "category": "cat2",
                        "demand": "Compare UK (consistent total & per-capita cuts), USA (post-2004 drop yet highest per-capita 16.5 t), China (total tripled; per-capita 7.6 t > UK), and India (total tripled; lowest per-capita 1.8 t).",
                        "trapNote": "Evaluate BOTH Total and Per Capita columns—a single-metric comparison loses half the nuance.",
                    },
                    {
                        "part": "4(c)(ii)",
                        "command": "Discuss whether",
                        "stem": "Discuss whether the more developed countries or less developed countries should bear a greater responsibility to alleviate global warming.",
                        "marks": 4,
                        "anchors": ["Table 4c"],
                        "category": "cat6",
                        "demand": "Weigh MDC historical cumulative & per-capita emissions + capital/tech capacity (USA/UK) against LDC rapid total growth (China/India) and shared global obligation.",
                        "trapNote": "Anchor arguments in Table 4c disparities and state a clear stance.",
                    },
                ],
            },
            {
                "id": "2019-Q5",
                "module": "CP7",
                "year": "2019",
                "yearSort": 2019,
                "qNum": "Q5",
                "caseAnchor": "Global + Anonymised Countries P, Q, R, S",
                "totalMarks": 18,
                "popularity": "37%",
                "introFrame": (
                    "5. Table 5a shows some data in relation to global mean temperature anomalies from 1995 to 2015. "
                    "Figure 5b shows the GDP per capita, carbon dioxide emissions per capita and energy consumption in some countries in 1995 and 2015."
                ),
                "narrativeArc": "Table 5a CO2 drivers → candidate draws radiation diagram → wire Table 5a into diagram → GDP–CO2 link (S) → cooperation across P, Q, R",
                "designNotes": (
                    "Two major HKEAA innovations: (1) Q5(a)(ii) strips away the diagram given in 2017 and forces candidates to draw and annotate "
                    "radiation processes themselves; (2) Figure 5b fuses a world locator map with a 9-column table of four anonymised archetypes: "
                    "P (UK, wealthy decarboniser), Q (oil-rich Gulf state with rising CO2/capita & tiny falling renewables), R (India, rapid low-income growth), and S (Brazil)."
                ),
                "stimuli": [
                    {
                        "id": "2019_Q5_Table5a",
                        "label": "Table 5a",
                        "caption": "Global atmospheric CO2, fossil fuel energy consumption, forest cover, and global mean temperature anomalies (1995, 2005, 2015)",
                        "img": "dbq/assets/cp7/2019_Q5_Table5a.webp",
                        "kind": "Table",
                        "modalities": ["table"],
                        "credit": "HKEAA HKDSE Geography 2019 Paper 1 Q5",
                    },
                    {
                        "id": "2019_Q5_Fig5b",
                        "label": "Figure 5b",
                        "caption": "Composite world locator map and multi-indicator table (GDP per capita, CO2 per capita, fossil vs renewable energy) for anonymised countries P, Q, R, and S (1995 & 2015)",
                        "img": "dbq/assets/cp7/2019_Q5_Fig5b.webp",
                        "kind": "Map",
                        "modalities": ["map", "table"],
                        "credit": "HKEAA HKDSE Geography 2019 Paper 1 Q5",
                    },
                ],
                "subparts": [
                    {
                        "part": "5(a)(i)",
                        "command": "Describe and explain",
                        "stem": "Refer to Table 5a. Describe and explain the trend of the change in the amount of atmospheric carbon dioxide from 1995 to 2015.",
                        "marks": 4,
                        "anchors": ["Table 5a"],
                        "category": "cat3",
                        "demand": "Describe continuous rise (23,083 → 36,019 Mt) and explain via surging fossil fuel consumption (+51%) and shrinking forest cover (-928,023 km² reducing carbon sink).",
                        "trapNote": "2019 Performance Report (p.57): many candidates forgot to explain how shrinking forest cover raises CO2.",
                    },
                    {
                        "part": "5(a)(ii)",
                        "command": "Draw an annotated diagram",
                        "stem": "Draw an annotated diagram to illustrate the radiation activities in the atmosphere.",
                        "marks": 3,
                        "anchors": [],
                        "category": "cat4",
                        "demand": "Construct a labelled schematic showing Sun → incoming shortwave solar radiation → surface warming → outgoing longwave terrestrial radiation → GHG absorption & counter-radiation.",
                        "trapNote": "2019 MS p.57: candidates lost marks by swapping shortwave solar radiation with longwave terrestrial radiation.",
                    },
                    {
                        "part": "5(a)(iii)",
                        "command": "Explain",
                        "stem": "Explain how the trend of change mentioned in (a)(i) affects global mean temperatures with reference to the annotated diagram drawn in (a)(ii).",
                        "marks": 3,
                        "anchors": ["Table 5a", "Student diagram (a)(ii)"],
                        "category": "cat3",
                        "demand": "Link higher CO2 (+0.43°C → +0.99°C) directly to enhanced longwave absorption and stronger counter-radiation in the candidate's own diagram.",
                        "trapNote": "Avoid false claims like 'CO2 absorbs more solar radiation' or 'thickening atmosphere blocks heat physically'.",
                    },
                    {
                        "part": "5(b)(i)",
                        "command": "Account for",
                        "stem": "Refer to Figure 5b. Account for the relationship between the changes in GDP per capita and carbon dioxide emissions per capita in country S.",
                        "marks": 4,
                        "anchors": ["Figure 5b"],
                        "category": "cat3",
                        "demand": "Note positive relationship in S (GDP $4,740→$8,750, CO2 1.6→2.6 t) driven by industrialisation, urbanisation, rising transport/electricity demand & near-doubled fossil fuel use.",
                        "trapNote": "Explain *how* higher GDP drives fossil energy consumption rather than merely restating both numbers rose.",
                    },
                    {
                        "part": "5(b)(ii)",
                        "command": "Discuss whether",
                        "stem": "Discuss whether it is feasible to reduce the carbon dioxide emissions by international cooperation according to the situations in countries P, Q and R shown in Figure 5b.",
                        "marks": 4,
                        "anchors": ["Figure 5b"],
                        "category": "cat6",
                        "demand": "Address P (wealthy, cutting fossil/growing renewables → tech & finance transfer), Q (rich oil exporter, surging CO2/capita & tiny falling renewables → fossil lock-in), and R (low GDP $1,606, rapid fossil surge → poverty/development priority).",
                        "trapNote": "2019 Performance Report (p.57): rated 'Poor' because candidates gave generic textbook points without diagnosing P, Q, and R.",
                    },
                ],
            },
            {
                "id": "2021-Q5",
                "module": "CP7",
                "year": "2021",
                "yearSort": 2021,
                "qNum": "Q5",
                "caseAnchor": "Australia & Area X (Great Barrier Reef)",
                "totalMarks": 18,
                "introFrame": (
                    "5. Figure 5a shows the total carbon dioxide emissions and mean temperature anomalies in Australia from 1961 to 2018. "
                    "Table 5b shows some information related to temperature anomalies in Australia from 1976 to 2016. "
                    "Figure 5c shows some information of Australia and the location of area X. "
                    "Figure 5d shows the changes to the marine ecosystem in area X between 1976 and 2016."
                ),
                "narrativeArc": "AU CO2 trend & fossil growth (Fig 5a+Table 5b) → temp anomaly link → coral bleaching in Area X (Fig 5c+5d) → solar suitability vs coal lock-in",
                "designNotes": (
                    "The most stimulus-dense CP7 DBQ (4 numbered figures/tables). Figure 5c hides multi-purpose spatial clues: 23.5°S + vast desert "
                    "(insolation & space for solar in 5(c)(i)), eastern major coal mines (economic lock-in barrier in 5(c)(ii)), and SE major cities "
                    "(demand & grid distance). Figure 5d proves coral bleaching visually without printing the word 'coral'."
                ),
                "stimuli": [
                    {
                        "id": "2021_Q5_Fig5a",
                        "label": "Figure 5a",
                        "caption": "Dual-axis time series (1961–2018) of Australia's total CO2 emissions (million tonnes) and temperature anomalies (°C vs 1961–1990)",
                        "img": "dbq/assets/cp7/2021_Q5_Fig5a.webp",
                        "kind": "Diagram",
                        "modalities": ["time_series"],
                        "credit": "HKEAA HKDSE Geography 2021 Paper 1 Q5",
                    },
                    {
                        "id": "2021_Q5_Table5b",
                        "label": "Table 5b",
                        "caption": "Australia seawater temperature anomalies, GDP per capita (AUD), and energy consumption by coal, oil, natural gas, and solar (1976, 1996, 2016)",
                        "img": "dbq/assets/cp7/2021_Q5_Table5b.webp",
                        "kind": "Table",
                        "modalities": ["table"],
                        "credit": "HKEAA HKDSE Geography 2021 Paper 1 Q5",
                    },
                    {
                        "id": "2021_Q5_Fig5c",
                        "label": "Figure 5c",
                        "caption": "Thematic map of Australia showing Area X (Great Barrier Reef), Tropic of Capricorn (23.5°S), major cities, desert regions, and major coal mines",
                        "img": "dbq/assets/cp7/2021_Q5_Fig5c.webp",
                        "kind": "Map",
                        "modalities": ["map"],
                        "credit": "HKEAA HKDSE Geography 2021 Paper 1 Q5",
                    },
                    {
                        "id": "2021_Q5_Fig5d",
                        "label": "Figure 5d",
                        "caption": "Diachronic underwater photographs of coral reef ecosystem in Area X in 1976 (diverse/living) vs 2016 (severely bleached)",
                        "img": "dbq/assets/cp7/2021_Q5_Fig5d.webp",
                        "kind": "Photo",
                        "modalities": ["photo"],
                        "credit": "HKEAA HKDSE Geography 2021 Paper 1 Q5",
                    },
                ],
                "subparts": [
                    {
                        "part": "5(a)(i)",
                        "command": "Describe and explain",
                        "stem": "Refer to Figure 5a and Table 5b. Describe and explain the trend of total carbon dioxide emissions in Australia from 1961 to 2018.",
                        "marks": 4,
                        "anchors": ["Figure 5a", "Table 5b"],
                        "category": "cat3",
                        "demand": "Trace upward trend (~95→420 Mt, slower/levelling after ~2009) and explain via Table 5b GDP doubling and rising coal, oil & natural gas consumption.",
                        "trapNote": "Note the post-2009 moderation alongside rising natural gas and solar share.",
                    },
                    {
                        "part": "5(a)(ii)",
                        "command": "Account for",
                        "stem": "Account for the relationship between total carbon dioxide emissions and temperature anomalies.",
                        "marks": 4,
                        "anchors": ["Figure 5a", "Table 5b"],
                        "category": "cat3",
                        "demand": "Explain long-term positive correlation despite inter-annual fluctuations via intensified greenhouse trapping of longwave radiation.",
                        "trapNote": "Address both the overall positive trend and annual variability.",
                    },
                    {
                        "part": "5(b)",
                        "command": "Explain (what may be)",
                        "stem": "Refer to Figure 5a, Table 5b and Figure 5d. What may be the adverse ecological and economic impact of temperature anomalies on area X in Figure 5c?",
                        "marks": 3,
                        "anchors": ["Figure 5a", "Table 5b", "Figure 5c", "Figure 5d"],
                        "category": "cat5",
                        "demand": "Synthesise all 4 stimuli: seawater warming (-0.07→+0.78°C) → coral bleaching & marine biodiversity loss (Fig 5d) → fisheries decline & eco-tourism revenue loss.",
                        "trapNote": "Must explicitly separate ecological impacts and economic impacts.",
                    },
                    {
                        "part": "5(c)(i)",
                        "command": "Account for",
                        "stem": "Refer to Table 5b and Figure 5c. Account for the favourable factors for Australia to develop solar energy.",
                        "marks": 3,
                        "anchors": ["Table 5b", "Figure 5c"],
                        "category": "cat5",
                        "demand": "Extract low-latitude/subtropical aridity (23.5°S + vast interior desert → intense/abundant sunshine & cheap flat land) plus high GDP per capita (AUD 71,723 → capital & tech).",
                        "trapNote": "Read latitude 23.5°S and the desert shading directly from Figure 5c.",
                    },
                    {
                        "part": "5(c)(ii)",
                        "command": "Discuss whether",
                        "stem": "Discuss whether Australia may develop solar energy to alleviate the adverse impact brought about by temperature anomalies.",
                        "marks": 4,
                        "anchors": ["Table 5b", "Figure 5c"],
                        "category": "cat6",
                        "demand": "Weigh fast solar growth (0.3→44.8 MJ) and desert potential against tiny current share vs coal/oil, abundant domestic coal mines (Fig 5c), grid distance from deserts to SE cities, and global (non-local) nature of CO2.",
                        "trapNote": "Solar in Australia cuts emissions, not local warming alone—global cooperation is still decisive.",
                    },
                ],
            },
            {
                "id": "2022-Q5",
                "module": "CP7",
                "year": "2022",
                "yearSort": 2022,
                "qNum": "Q5",
                "caseAnchor": "World vs Hong Kong (UHI Hybrid)",
                "totalMarks": 18,
                "introFrame": (
                    "5. Figure 5a shows the temperature anomalies of the world and Hong Kong from 1950 to 2020. "
                    "Figure 5b shows two urban landscapes in Hong Kong. "
                    "Figure 5c shows some environmentally friendly building designs in a city."
                ),
                "narrativeArc": "Global warming trend (Fig 5a) → HK vs World anomaly gap → unlabelled UHI photos (Fig 5b) → green building evaluation (Fig 5c)",
                "designNotes": (
                    "A CP7 + CP4 cross-module hybrid driven by completely unlabelled photographs. Figure 5b supplies zero text cues—candidates must "
                    "visually extract street-canyon geometry, dark concrete/asphalt, glass glare, traffic waste heat, and wall-effect high-rises. "
                    "Figure 5c likewise demands reading terraced sky-gardens, vertical greening, and stepped permeability directly off photos."
                ),
                "stimuli": [
                    {
                        "id": "2022_Q5_Fig5a",
                        "label": "Figure 5a",
                        "caption": "Comparative temperature anomalies (1950–2020, vs 1901–2000 mean) showing World (solid) vs Hong Kong (dotted) curves",
                        "img": "dbq/assets/cp7/2022_Q5_Fig5a.webp",
                        "kind": "Diagram",
                        "modalities": ["time_series"],
                        "credit": "HKEAA HKDSE Geography 2022 Paper 1 Q5",
                    },
                    {
                        "id": "2022_Q5_Fig5b",
                        "label": "Figure 5b",
                        "caption": "Unlabelled pair of Hong Kong high-density urban landscapes (narrow commercial street canyon vs dense waterfront high-rise wall buildings)",
                        "img": "dbq/assets/cp7/2022_Q5_Fig5b.webp",
                        "kind": "Photo",
                        "modalities": ["photo"],
                        "credit": "HKEAA HKDSE Geography 2022 Paper 1 Q5",
                    },
                    {
                        "id": "2022_Q5_Fig5c",
                        "label": "Figure 5c",
                        "caption": "Unlabelled photographs of environmentally friendly green building designs featuring terraced sky-gardens, vertical greening, and shaded setbacks",
                        "img": "dbq/assets/cp7/2022_Q5_Fig5c.webp",
                        "kind": "Photo",
                        "modalities": ["photo"],
                        "credit": "HKEAA HKDSE Geography 2022 Paper 1 Q5",
                    },
                ],
                "subparts": [
                    {
                        "part": "5(a)",
                        "command": "Describe and explain",
                        "stem": "Refer to Figure 5a. Describe and explain the overall trend of temperature changes of the world from 1950 to 2020.",
                        "marks": 6,
                        "anchors": ["Figure 5a"],
                        "category": "cat3",
                        "demand": "Trace global upward trend (~0°C to +1.0°C, accelerating post-1980 with minor dips) and explain via human GHG emissions (fossil fuels, deforestation, agriculture) & intensified greenhouse effect.",
                        "trapNote": "6 marks require both accurate time-series description and complete radiation-budget mechanism.",
                    },
                    {
                        "part": "5(b)(i)",
                        "command": "Compare (how is ... different from)",
                        "stem": "Refer to Figures 5a and 5b. How is the magnitude of temperature changes in Hong Kong different from that of the world?",
                        "marks": 2,
                        "anchors": ["Figure 5a", "Figure 5b"],
                        "category": "cat2",
                        "demand": "Identify HK's faster/larger overall increase (~-0.5°C to ~+1.9°C vs World 0 to +1.0°C) and much wider inter-annual fluctuation.",
                        "trapNote": "State BOTH the larger net warming and larger fluctuation/range.",
                    },
                    {
                        "part": "5(b)(ii)",
                        "command": "Explain",
                        "stem": "Explain the above difference.",
                        "marks": 6,
                        "anchors": ["Figure 5a", "Figure 5b"],
                        "category": "cat3",
                        "demand": "Link Figure 5b urban morphology to Urban Heat Island intensification: high-rise canyon trapping radiation, blocked sea breeze (wall buildings), low-albedo concrete/asphalt, low vegetation, and traffic/AC waste heat.",
                        "trapNote": "Must anchor UHI mechanisms in visual evidence from Figure 5b rather than reciting generic textbook lists.",
                    },
                    {
                        "part": "5(c)",
                        "command": "Discuss whether",
                        "stem": "Refer to Figures 5a, 5b and 5c. Discuss whether Hong Kong should adopt the building designs shown in Figure 5c as a measure to tackle local temperature changes.",
                        "marks": 4,
                        "anchors": ["Figure 5a", "Figure 5b", "Figure 5c"],
                        "category": "cat6",
                        "demand": "Weigh Figure 5c cooling benefits (evapotranspiration, shading, albedo, ventilation gaps) against HK's acute land scarcity, old-building retrofitting limits, construction/maintenance cost & humid climate constraints.",
                        "trapNote": "Evaluate feasibility within the dense HK built context shown in Figure 5b.",
                    },
                ],
            },
            {
                "id": "2025-Q5",
                "module": "CP7",
                "year": "2025",
                "yearSort": 2025,
                "qNum": "Q5",
                "caseAnchor": "Global, Arctic & 4 World Regions",
                "totalMarks": 18,
                "introFrame": (
                    "5. Figure 5a shows the information about the atmospheric carbon dioxide concentration and the global temperature anomaly "
                    "between 1979 and 2019, as well as indicating the years in which some major international climatic conferences were held. "
                    "Figure 5b shows the information about countries in the Arctic. "
                    "Table 5c shows the information about some regions in 2019."
                ),
                "narrativeArc": "CO2 vs temp comparison (Fig 5a) → ice-albedo positive feedback (Fig 5b→5a) → Arctic impacts → Paris 1.5°C feasibility (Table 5c)",
                "designNotes": (
                    "Direct 10-year evolution of 2015 Q4: HKEAA removed the map calculation, upgraded the Arctic map (2019 extent + Northern Sea Route), "
                    "and reversed the causal arrow in 5(b) to test the ice-albedo positive feedback loop. Figure 5a updates the summit overlay to Kyoto/Doha/Paris, "
                    "paired with Table 5c's stark North–South renewable investment gap."
                ),
                "stimuli": [
                    {
                        "id": "2025_Q5_Fig5a",
                        "label": "Figure 5a",
                        "caption": "Dual-axis time series (1979–2019) of CO2 (ppm) and global temperature anomaly (°C vs 1951–1980 base 14°C) marked with Kyoto (1997), Doha (2012), and Paris (2015)",
                        "img": "dbq/assets/cp7/2025_Q5_Fig5a.webp",
                        "kind": "Diagram",
                        "modalities": ["time_series"],
                        "credit": "HKEAA HKDSE Geography 2025 Paper 1 Q5",
                    },
                    {
                        "id": "2025_Q5_Fig5b",
                        "label": "Figure 5b",
                        "caption": "Polar projection Arctic map comparing 1979 vs 2019 sea ice extent alongside the Northern Sea Route and potential oil reserves",
                        "img": "dbq/assets/cp7/2025_Q5_Fig5b.webp",
                        "kind": "Map",
                        "modalities": ["map"],
                        "credit": "HKEAA HKDSE Geography 2025 Paper 1 Q5",
                    },
                    {
                        "id": "2025_Q5_Table5c",
                        "label": "Table 5c",
                        "caption": "2019 regional GDP per capita (USD) vs investment in renewable energy (USD billion) across Africa, Europe, Latin America & Caribbean, and North America",
                        "img": "dbq/assets/cp7/2025_Q5_Table5c.webp",
                        "kind": "Table",
                        "modalities": ["table"],
                        "credit": "HKEAA HKDSE Geography 2025 Paper 1 Q5",
                    },
                ],
                "subparts": [
                    {
                        "part": "5(a)(i)",
                        "command": "Compare",
                        "stem": "Refer to Figure 5a. Compare the trends of atmospheric carbon dioxide concentration and the global temperature anomaly between 1979 and 2019.",
                        "marks": 2,
                        "anchors": ["Figure 5a"],
                        "category": "cat2",
                        "demand": "Similarity: both show an overall upward trend (~338→410 ppm; ~+0.15→+0.98°C). Difference: CO2 rises steadily/smoothly whereas temperature anomaly fluctuates noticeably.",
                        "trapNote": "A 2-mark 'Compare' always requires one similarity and one difference.",
                    },
                    {
                        "part": "5(a)(ii)",
                        "command": "Explain",
                        "stem": "Explain the relationship between the trends of atmospheric carbon dioxide concentration and the global temperature anomaly between 1979 and 2019.",
                        "marks": 4,
                        "anchors": ["Figure 5a"],
                        "category": "cat3",
                        "demand": "Explain positive greenhouse link (more CO2 absorbs longwave terrestrial radiation → counter-radiation warms air) plus natural climate variability (e.g. ENSO/volcanic aerosols) causing annual temperature dips.",
                        "trapNote": "Don't forget to explain *why* the temperature curve fluctuates while CO2 rises steadily.",
                    },
                    {
                        "part": "5(b)",
                        "command": "Explain (how does)",
                        "stem": "Refer to Figures 5a and 5b. How does the change in the extent of Arctic sea ice lead to the global temperature anomaly?",
                        "marks": 5,
                        "anchors": ["Figure 5a", "Figure 5b"],
                        "category": "cat3",
                        "demand": "Ice-albedo positive feedback: 1979→2019 sea-ice retreat exposes darker ocean water → lower surface albedo → less solar radiation reflected & more absorbed → warmer ocean heats atmosphere → amplified warming.",
                        "trapNote": "Causal direction is Sea Ice Loss → Warming (feedback), NOT Warming → Sea Ice Loss as in 2015!",
                    },
                    {
                        "part": "5(c)",
                        "command": "Explain",
                        "stem": "Refer to Figure 5b. Explain the possible adverse impacts on the countries in the Arctic brought about by the change in the extent of Arctic sea ice.",
                        "marks": 3,
                        "anchors": ["Figure 5b"],
                        "category": "cat5",
                        "demand": "Explain adverse effects across Arctic nations (Russia, Canada, Alaska, Greenland, Nordics): coastal erosion from bigger waves, thawing permafrost damaging roads/pipelines, ecosystem/indigenous hunting disruption, drifting sea-ice hazards.",
                        "trapNote": "Only *adverse* impacts are asked (unlike 2015 4(b)(ii) which asked both positive and negative).",
                    },
                    {
                        "part": "5(d)",
                        "command": "Discuss whether",
                        "stem": "The Paris Agreement's main goal is to keep the increase in global average temperature to below 1.5°C above pre-industrial levels until 2100. Refer to Figure 5a, Figure 5b and Table 5c. Discuss whether it is feasible to reach this goal through international cooperation.",
                        "marks": 4,
                        "anchors": ["Figure 5a", "Figure 5b", "Table 5c"],
                        "category": "cat6",
                        "demand": "Weigh Figure 5a rising CO2 post-Kyoto/Paris + Figure 5b Arctic oil rush & ice-albedo amplification + Table 5c North–South funding gap ($9B Africa vs $58.4B Europe / $56B NA) against Paris climate finance/tech pledges.",
                        "trapNote": "Must integrate evidence from all three stimuli (5a, 5b, and 5c) to justify feasibility stance.",
                    },
                ],
            },
            {
                "id": "2026-Q5",
                "module": "CP7",
                "year": "2026",
                "yearSort": 2026,
                "qNum": "Q5",
                "caseAnchor": "Global, Pacific Islands & New Zealand",
                "totalMarks": 18,
                "popularity": "56%",
                "introFrame": (
                    "5. Table 5a shows the information related to the global mean sea level change from 2013 to 2023. "
                    "Figure 5b shows some information about the Pacific Island countries and New Zealand. "
                    "Figure 5c shows the information about measure X, which is funded by an international organisation to cope with global sea level change."
                ),
                "narrativeArc": "CO2–SST–sea-level mechanism (Table 5a) → Pacific Island economic losses (Fig 5b) → Measure X coastal defence & limits (Fig 5c) → NZ resettlement",
                "designNotes": (
                    "Peak composite-stimulus design (56% popularity). Table 5a embeds SST anomalies as the bridge to thermal expansion. "
                    "Figure 5b stacks a map, GDP/languages mini-table, and 2 economic photos—requiring selective routing (official languages 16 vs 3 "
                    "belongs to NZ integration in 5(d), NOT coastal Measure X in 5(c)(ii)!). Figure 5c pairs a field photo with a cross-section."
                ),
                "stimuli": [
                    {
                        "id": "2026_Q5_Table5a",
                        "label": "Table 5a",
                        "caption": "Global GDP per capita, atmospheric CO2 concentration (ppm), SST anomalies (°C vs 1991–2020), and global mean sea level change (mm vs 1993–2008) in 2013, 2017, and 2023",
                        "img": "dbq/assets/cp7/2026_Q5_Table5a.webp",
                        "kind": "Table",
                        "modalities": ["table"],
                        "credit": "HKEAA HKDSE Geography 2026 Paper 1 Q5",
                    },
                    {
                        "id": "2026_Q5_Fig5b",
                        "label": "Figure 5b",
                        "caption": "Composite Pacific Island (11 countries) & New Zealand map, 2023 GDP per capita & official languages mini-table, and photos of coconut farming and coastal kayaking",
                        "img": "dbq/assets/cp7/2026_Q5_Fig5b.webp",
                        "kind": "Map",
                        "modalities": ["map", "table", "photo"],
                        "credit": "HKEAA HKDSE Geography 2026 Paper 1 Q5",
                    },
                    {
                        "id": "2026_Q5_Fig5c",
                        "label": "Figure 5c",
                        "caption": "Annotated photo and cross-section diagram of Measure X (mangroves, boulders, and grass-topped earthen/stone embankment)",
                        "img": "dbq/assets/cp7/2026_Q5_Fig5c.webp",
                        "kind": "Diagram",
                        "modalities": ["photo", "diagram"],
                        "credit": "HKEAA HKDSE Geography 2026 Paper 1 Q5",
                    },
                ],
                "subparts": [
                    {
                        "part": "5(a)",
                        "command": "Describe and explain",
                        "stem": "Refer to Table 5a. Describe and explain the relationship between the changes in atmospheric carbon dioxide concentration and the global mean sea level.",
                        "marks": 5,
                        "anchors": ["Table 5a"],
                        "category": "cat3",
                        "demand": "State positive relationship (396→419 ppm; +49→+85 mm) → CO2 traps longwave radiation → intensified greenhouse warming → thermal expansion of seawater + melting of land glaciers.",
                        "trapNote": "2026 MS p.39: full 5/5 marks strictly require thermal expansion of seawater/glacier melt (sea-ice melt is wrong!).",
                    },
                    {
                        "part": "5(b)",
                        "command": "Explain",
                        "stem": "Refer to Figure 5b. Explain the possible adverse economic impacts on Pacific Island countries brought about by the global mean sea level change mentioned in (a).",
                        "marks": 3,
                        "anchors": ["Figure 5b"],
                        "category": "cat5",
                        "demand": "Link coastal inundation, habitat destruction & saltwater intrusion to reduced coconut/crop yields, ruined coastal resorts/kayaking eco-tourism, and lost jobs/income.",
                        "trapNote": "2026 Performance p.57: merely naming 'canoeing' or farming without explaining income/job loss drops marks.",
                    },
                    {
                        "part": "5(c)(i)",
                        "command": "Explain (how)",
                        "stem": "Refer to Figures 5b and 5c. Explain how measure X helps the Pacific Island countries cope with the future sea level change.",
                        "marks": 3,
                        "anchors": ["Figure 5b", "Figure 5c"],
                        "category": "cat5",
                        "demand": "Explain how mangroves + boulder seawall + vegetated embankment break waves offshore, absorb wave energy, trap sediment, reduce coastal erosion, and prevent flooding.",
                        "trapNote": "2026 Performance p.57: do NOT confuse the grass/soil top with stormwater infiltration—it is a coastal wave defence.",
                    },
                    {
                        "part": "5(c)(ii)",
                        "command": "Explain (what are)",
                        "stem": "What are the major challenges faced by the countries when adopting the measure?",
                        "marks": 3,
                        "anchors": ["Figure 5b", "Figure 5c"],
                        "category": "cat5",
                        "demand": "Combine long scattered archipelagic coastlines (11 island states), high construction/maintenance cost vs low GDP ($4,174), ongoing sea-level rise overtopping crest height, and severe tropical cyclones.",
                        "trapNote": "2026 Performance p.57: do NOT drag '16 official languages' into 5(c)(ii)—save it for NZ resettlement in 5(d)!",
                    },
                    {
                        "part": "5(d)",
                        "command": "Discuss",
                        "stem": "To cope with the impacts brought about by the future sea level change, Pacific Island countries have made an agreement with New Zealand to let their citizens resettle in New Zealand. Refer to Table 5a, Figure 5b and Figure 5c. Discuss the effectiveness of the above agreement.",
                        "marks": 4,
                        "anchors": ["Table 5a", "Figure 5b", "Figure 5c"],
                        "category": "cat6",
                        "demand": "Weigh NZ's higher adaptive capacity (GDP $49,076, stronger tech/livelihoods, global responsibility) against cultural/linguistic integration hurdles (16 vs 3 languages), host capacity strain, sovereignty loss, and failure to curb global emissions (Table 5a).",
                        "trapNote": "2026 Performance p.57: rated 'Poor'—candidates ignored NZ's high GDP capacity and shifted focus to migrants' personal hardships instead of evaluating the *agreement*.",
                    },
                ],
            },
        ],
    }


def main():
    OUT_ASSET_DIR.mkdir(parents=True, exist_ok=True)
    payload = build_payload()

    converted = 0
    total_bytes = 0
    for paper in payload["papers"]:
        for stim in paper["stimuli"]:
            src_png = SRC_CROPS / f"{stim['id']}.png"
            if not src_png.exists():
                raise FileNotFoundError(f"Missing source crop PNG: {src_png}")
            out_webp = ROOT / stim["img"]
            out_webp.parent.mkdir(parents=True, exist_ok=True)
            with Image.open(src_png) as im:
                rgb = im.convert("RGB")
                if rgb.width > MAX_WIDTH:
                    new_h = max(1, int(round(rgb.height * (MAX_WIDTH / rgb.width))))
                    rgb = rgb.resize((MAX_WIDTH, new_h), Image.Resampling.LANCZOS)
                rgb.save(out_webp, format="WEBP", quality=WEBP_QUALITY, method=6)
            sz = out_webp.stat().st_size
            total_bytes += sz
            converted += 1
            print(f"Converted {stim['id']}.webp ({rgb.width}x{rgb.height}, {sz // 1024} KB)")

    # Validate mathematical consistency
    papers = payload["papers"]
    assert len(papers) == 9, f"Expected 9 papers, got {len(papers)}"
    mod_ids = {m["id"] for m in payload["modalities"]}
    cat_map = {c["id"]: c for c in payload["categories"]}

    total_stimuli = 0
    total_subparts = 0
    total_marks = 0
    cat_counts = {cid: {"subparts": 0, "marks": 0} for cid in cat_map}

    for p in papers:
        p_marks = sum(sp["marks"] for sp in p["subparts"])
        assert p_marks == p["totalMarks"] == 18, f"{p['id']} marks={p_marks}"
        total_stimuli += len(p["stimuli"])
        total_subparts += len(p["subparts"])
        total_marks += p_marks
        for s in p["stimuli"]:
            assert (ROOT / s["img"]).exists() and (ROOT / s["img"]).stat().st_size > 0
            for mid in s["modalities"]:
                assert mid in mod_ids, f"Unknown modality {mid} in {s['id']}"
        for sp in p["subparts"]:
            cid = sp["category"]
            assert cid in cat_map, f"Unknown category {cid} in {p['id']} {sp['part']}"
            cat_counts[cid]["subparts"] += 1
            cat_counts[cid]["marks"] += sp["marks"]

    for cid, cobj in cat_map.items():
        assert cat_counts[cid]["subparts"] == cobj["subparts"], (
            f"{cid} subpart mismatch: {cat_counts[cid]['subparts']} != {cobj['subparts']}"
        )
        assert cat_counts[cid]["marks"] == cobj["marks"], (
            f"{cid} marks mismatch: {cat_counts[cid]['marks']} != {cobj['marks']}"
        )

    assert total_stimuli == 25, f"Expected 25 stimuli, got {total_stimuli}"
    assert total_subparts == 44, f"Expected 44 subparts, got {total_subparts}"
    assert total_marks == 162, f"Expected 162 marks, got {total_marks}"

    OUT_JSON_PATH.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT_JSON_PATH, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)

    print(
        f"\nOK: {converted} WebP crops ({total_bytes / 1024 / 1024:.2f} MB) + "
        f"wrote {OUT_JSON_PATH} ({total_subparts} sub-parts, {total_marks} marks)"
    )


if __name__ == "__main__":
    main()
