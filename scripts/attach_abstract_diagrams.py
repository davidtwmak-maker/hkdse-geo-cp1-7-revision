#!/usr/bin/env python3
"""Attach the 17 new abstract-concept SVG diagrams to notes/modules/*.json, notes/index.json & notes/README.md (idempotent)."""

import json
import re
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
NOTES_DIR = REPO / "notes"
MODULES_DIR = NOTES_DIR / "modules"

ATTACHMENTS = {
    "cp1": {
        "cp1-2-internal-forces": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp1/svg-folding-faulting-forces.svg",
                "caption": "Internal forces (compression, tension and shearing) producing folds (anticline/syncline), normal faults (horst & graben), reverse faults and transform faults.",
                "credit": "CP1 Core Syllabus Diagram",
            }
        ],
        "cp1-3-landforms": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp1/svg-folding-faulting-forces.svg",
                "caption": "How compressional, tensional and shearing stresses generate fold mountains, rift valleys, fault scarps and offset rivers.",
                "credit": "CP1 Core Syllabus Diagram",
            }
        ],
    },
    "cp2": {
        "cp2-overview": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp2/svg-coastal-waves-headland-sequence.svg",
                "caption": "Constructive vs. destructive waves, wave refraction concentrating energy on headlands, and the crack → cave → arch → stack → stump sequence.",
                "credit": "CP2 Coastal Syllabus Diagram",
            }
        ],
        "cp2-1-2-river-energy": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp2/svg-river-transport-erosion-hydraulic.svg",
                "caption": "Hydraulic radius (R = A / P) channel efficiency, four modes of river transportation, and four fluvial erosion processes.",
                "credit": "CP2 Core Syllabus Diagram",
            }
        ],
        "cp2-1-3-river-processes": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp2/svg-river-transport-erosion-hydraulic.svg",
                "caption": "Visual guide to hydraulic action, abrasion, attrition and solution alongside traction, saltation, suspension and solution transport.",
                "credit": "CP2 Core Syllabus Diagram",
            }
        ],
        "cp2-1-4-fluvial-landforms": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp2/svg-fluvial-landforms-mechanics.svg",
                "caption": "Formation mechanics of waterfalls & gorges, asymmetric meander bends (helicoidal flow, river cliff vs. point bar), oxbow lake cut-offs, and natural levees.",
                "credit": "CP2 Core Syllabus Diagram",
            }
        ],
        "cp2-2-5-coastal-management": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp2/svg-coastal-waves-headland-sequence.svg",
                "caption": "Constructive vs. destructive waves, wave refraction and headland erosion mechanics underlying coastal protection choices.",
                "credit": "CP2 Coastal Syllabus Diagram",
            }
        ],
    },
    "cp3": {
        "cp3-1-4-agglomeration": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp3/svg-cumulative-causation-agglomeration.svg",
                "caption": "Cumulative causation loop generating external agglomeration economies, followed by the overcrowding tipping point, diseconomies and industrial decentralisation.",
                "credit": "CP3 Core Syllabus Diagram",
            }
        ],
        "cp3-1-6-deindustrialisation": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp3/svg-deindustrialisation-restructuring.svg",
                "caption": "Deindustrialisation factor-flipping chain (HK → PRD relocation), sectoral employment shift curve, and short-run vs. long-run restructuring impacts.",
                "credit": "CP3 Core Syllabus Diagram",
            }
        ],
    },
    "cp4": {
        "cp4-4-1-sustainable-dev": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp4/svg-sustainable-pillars-conflicts.svg",
                "caption": "Three interlocking pillars of sustainable development (WCED 1987) and Hong Kong planning trade-offs across conservation, renewal and feasibility.",
                "credit": "CP4 Core Syllabus Diagram",
            }
        ],
        "cp4-4-6-challenges": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp4/svg-sustainable-pillars-conflicts.svg",
                "caption": "Three pillars of sustainable development and Hong Kong stakeholder conflict matrix (brownfields vs. country parks, gentrification vs. renewal, cost vs. NIMBYism).",
                "credit": "CP4 Core Syllabus Diagram",
            }
        ],
    },
    "cp5": {
        "cp5-5-3-socal": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp5/svg-soil-water-balance-pe-ea.svg",
                "caption": "Seasonal soil water balance curve (P, Ep, Ea — surplus, utilisation, deficit & recharge) and natural saline soil vs. irrigation-induced salinisation.",
                "credit": "CP5 Core Syllabus Diagram",
            }
        ],
        "cp5-5-4-famine": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp5/svg-famine-interaction-vicious-cycle.svg",
                "caption": "Famine interaction model separating physical triggers from human root causes, the dryland degradation vicious cycle, and how relief vs. long-term strategies break the loop.",
                "credit": "CP5 Core Syllabus Diagram",
            }
        ],
        "cp5-5-5-solutions": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp5/svg-famine-interaction-vicious-cycle.svg",
                "caption": "Where short-term emergency food relief vs. long-term soil/water conservation intervene in the famine vicious cycle.",
                "credit": "CP5 Core Syllabus Diagram",
            }
        ],
        "cp5-common-mistakes": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp5/svg-soil-water-balance-pe-ea.svg",
                "caption": "Reading P / Ep / Ea soil water balance graphs (always Ea ≤ Ep) and separating natural saline soil from human-induced salinisation.",
                "credit": "CP5 Common Mistakes Diagram",
            }
        ],
    },
    "cp6": {
        "cp6-6-4-energy-flow": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp6/svg-rainforest-energy-pyramid.svg",
                "caption": "One-way trophic energy flow (10% transfer rule, ~90% lost as respiration heat) contrasted with cyclic nutrient flow and dynamic ecological equilibrium.",
                "credit": "CP6 Core Syllabus Diagram",
            }
        ],
        "cp6-6-8-carbon-cycle": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp6/svg-carbon-sink-vs-source-sequestration.svg",
                "caption": "Intact rainforest (net carbon sink) vs. deforestation double impact (direct carbon release + lost CO₂ absorption) and sequestration distinctions.",
                "credit": "CP6 & CP7 Core Syllabus Diagram",
            }
        ],
        "cp6-6-10-livelihood": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp6/svg-shifting-cultivation-fallow-cycle.svg",
                "caption": "Traditional long-fallow shifting cultivation (15–30 yr full fertility recovery) contrasted with shortened-fallow (<5 yr) ratchet soil degradation.",
                "credit": "CP6 Core Syllabus Diagram",
            }
        ],
    },
    "cp7": {
        "cp7-7-5-ghgs": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp7/svg-ghg-potency-sources.svg",
                "caption": "Comparing major greenhouse gases (CO₂, CH₄, N₂O, CFCs/HFCs) by total warming share, GWP-100 per-molecule potency, lifetime and human sources.",
                "credit": "IPCC AR6 / CP7 Core Syllabus Diagram",
            }
        ],
        "cp7-7-6-human": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp7/svg-ghg-potency-sources.svg",
                "caption": "Linking human activities (fossil power, livestock, fertilisers, coolants) to each greenhouse gas's share, potency and policy lever.",
                "credit": "IPCC AR6 / CP7 Core Syllabus Diagram",
            }
        ],
        "cp7-7-19-sequestration": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp6/svg-carbon-sink-vs-source-sequestration.svg",
                "caption": "Forest carbon sink vs. source mechanics and the critical three-way distinction between emission avoidance, carbon removal, and long-term storage.",
                "credit": "CP6 & CP7 Core Syllabus Diagram",
            }
        ],
        "cp7-7-20-need-adapt": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp7/svg-climate-inertia-mitigation-adaptation.svg",
                "caption": "Ocean thermal inertia and committed warming showing why adaptation is unavoidable and why mitigation and adaptation are complements.",
                "credit": "IPCC AR6 / CP7 Core Syllabus Diagram",
            }
        ],
        "cp7-7-21-adaptation": [
            {
                "kind": "diagram",
                "src": "notes/assets/cp7/svg-climate-inertia-mitigation-adaptation.svg",
                "caption": "How mitigation avoids unmanageable long-term warming while adaptation manages unavoidable locked-in impacts (e.g. Hong Kong seawalls, drainage tunnels, HKHI).",
                "credit": "IPCC AR6 / CP7 Core Syllabus Diagram",
            }
        ],
    },
    "ep1": {
        "ep1-3-3-faults": [
            {
                "kind": "diagram",
                "src": "notes/assets/ep1/svg-fault-weakness-and-badland-erosion.svg",
                "caption": "Fault zones as structural planes of weakness guiding Hong Kong NE–SW valleys and tunnel seepage, plus bare-slope water erosion progression.",
                "credit": "EP1 Dynamic Earth Syllabus Diagram",
            }
        ],
        "ep1-4-2-erosion": [
            {
                "kind": "diagram",
                "src": "notes/assets/ep1/svg-fault-weakness-and-badland-erosion.svg",
                "caption": "Water erosion progression on bare weathered Hong Kong granite (rainsplash → sheetwash → rills → gullies → badlands) and fault-controlled valleys.",
                "credit": "EP1 Dynamic Earth Syllabus Diagram",
            }
        ],
        "ep1-5-1-granite": [
            {
                "kind": "diagram",
                "src": "notes/assets/ep1/svg-tor-and-hexagonal-columns-formation.svg",
                "caption": "Two-stage granite tor formation (subsurface spheroidal hydrolysis along joints → regolith stripping & exhumation) contrasted with volcanic columnar jointing.",
                "credit": "EP1 Dynamic Earth Syllabus Diagram",
            }
        ],
        "ep1-5-2-volcanic": [
            {
                "kind": "diagram",
                "src": "notes/assets/ep1/svg-tor-and-hexagonal-columns-formation.svg",
                "caption": "Cooling contraction jointing (120° hexagonal cracks in acidic volcanic tuff at Sai Kung / High Island) alongside two-stage granite tor formation.",
                "credit": "EP1 Dynamic Earth Syllabus Diagram",
            }
        ],
    },
    "maps_gis": {
        "m2-scale": [
            {
                "kind": "diagram",
                "src": "notes/assets/maps_gis/svg-slope-gradient-intervisibility-ve.svg",
                "caption": "Hong Kong 1:20,000 and 1:5,000 scale conversions, slope gradient (VI ÷ HE), vertical exaggeration (VE = VS ÷ HS) and intervisibility profiles.",
                "credit": "HKDSE Map Reading Syllabus Diagram",
            }
        ],
        "m3-contours": [
            {
                "kind": "diagram",
                "src": "notes/assets/maps_gis/svg-slope-gradient-intervisibility-ve.svg",
                "caption": "Convex vs. concave slope contour spacing, line-of-sight intervisibility (dead ground), slope gradient (1:n) and vertical exaggeration (VE).",
                "credit": "HKDSE Map Reading Syllabus Diagram",
            }
        ],
    },
    "fieldwork": {
        "fw-geo-skills": [
            {
                "kind": "diagram",
                "src": "notes/assets/maps_gis/svg-slope-gradient-intervisibility-ve.svg",
                "caption": "Visual reference for slope profiles, intervisibility (convex dead ground vs. concave clear sight), gradient, vertical exaggeration and HK map scales.",
                "credit": "HKDSE Map & Fieldwork Skills Diagram",
            }
        ],
    },
}


def main():
    index_path = NOTES_DIR / "index.json"
    idx = json.loads(index_path.read_text(encoding="utf-8"))
    mod_by_code = {m["code"].lower(): m for m in idx["modules"]}

    added_total = 0
    for mod_key, note_map in ATTACHMENTS.items():
        mod_path = MODULES_DIR / f"{mod_key}.json"
        mod_data = json.loads(mod_path.read_text(encoding="utf-8"))
        notes_by_id = {n["id"]: n for n in mod_data["notes"]}
        idx_mod = mod_by_code[mod_key]
        idx_notes_by_id = {n["id"]: n for n in idx_mod["notes"]}

        for nid, items in note_map.items():
            assert nid in notes_by_id, f"Unknown note id {nid} in {mod_key}"
            note = notes_by_id[nid]
            idx_note = idx_notes_by_id[nid]
            existing_srcs = {g["src"] for g in note["gallery"]}

            # Prepend newly added teaching diagrams so students see the focused concept visual first
            to_insert = []
            for item in items:
                asset_path = REPO / item["src"]
                assert asset_path.is_file(), f"Missing asset file: {asset_path}"
                if item["src"] not in existing_srcs:
                    to_insert.append(item)
                    existing_srcs.add(item["src"])

            if to_insert:
                note["gallery"] = to_insert + note["gallery"]
                for item in to_insert:
                    kind = item["kind"]
                    note["counts"][kind] = note["counts"].get(kind, 0) + 1
                    idx_note["counts"][kind] = idx_note["counts"].get(kind, 0) + 1
                    idx_mod["figureCount"] += 1
                    idx["totalFigures"] += 1
                    added_total += 1

        mod_path.write_text(json.dumps(mod_data, ensure_ascii=False), encoding="utf-8")

    index_path.write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")

    # Sync notes/README.md counts cleanly without dropping any lines
    readme_path = NOTES_DIR / "README.md"
    readme = readme_path.read_text(encoding="utf-8")
    for m in idx["modules"]:
        code = m["code"]
        pattern = rf"(- \*\*{re.escape(code)} — [^*]+\*\*: \d+ notes, )\d+( visual figures)"
        readme = re.sub(pattern, rf"\g<1>{m['figureCount']}\g<2>", readme)
    readme = re.sub(
        r"(\*\*Total:\*\* \d+ study notes across \d+ modules, illustrated with )\d+( diagrams, maps, and real-world photographs\.)",
        rf"\g<1>{idx['totalFigures']}\g<2>",
        readme,
    )
    readme_path.write_text(readme, encoding="utf-8")

    # Sanity check every referenced asset in all modules exists on disk
    all_refs = 0
    for m in idx["modules"]:
        mp = MODULES_DIR / f"{m['code'].lower()}.json"
        md = json.loads(mp.read_text(encoding="utf-8"))
        for n in md["notes"]:
            for g in n["gallery"]:
                assert (REPO / g["src"]).is_file(), f"Broken gallery asset: {g['src']}"
                all_refs += 1
            for src in re.findall(r'src="([^"]+)"', n["html"]):
                if src.startswith("notes/"):
                    assert (REPO / src).is_file(), f"Broken inline asset: {src}"
                    all_refs += 1

    print(f"Attached {added_total} new diagram placements. Total figures: {idx['totalFigures']} (verified {all_refs} asset links on disk).")


if __name__ == "__main__":
    main()
