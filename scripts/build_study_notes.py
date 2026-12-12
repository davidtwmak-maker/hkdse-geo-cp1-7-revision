#!/usr/bin/env python3
"""Build illustrated HKDSE Geography Study Notes (JSON + GitHub README) from curated Obsidian vault notes."""

import json
import re
from html import escape
from pathlib import Path

VAULT = Path("/Users/maktakwaidavidschool/Library/Mobile Documents/iCloud~md~obsidian/Documents/MakGeography/DSE Geography")
REPO = Path("/Users/maktakwaidavidschool/.gemini/antigravity/brain/d830f643-3fb6-4f39-93cc-b04dc4aa4245/scratch/hkdse-geo-cp1-7-revision")
NOTES_DIR = REPO / "notes"
MODULES_DIR = NOTES_DIR / "modules"
ASSETS_DIR = NOTES_DIR / "assets"

PHOTO_CREDITS = json.loads((ASSETS_DIR / "photo_credits.json").read_text(encoding="utf-8"))

# Explicit curated module + file manifest (NO test papers, mark schemes, answer keys, or publish:false drafts)
MODULES = [
    {
        "code": "CP1",
        "name": "Opportunities & Risks",
        "short": "Tectonics",
        "color": "#991B1B",
        "desc": "Earth structure, plate boundaries, volcanism, earthquakes, tsunamis & living in hazard-prone areas.",
        "files": [
            ("cp1-overview", "CP1/Concepts/CP1 Opportunities and Risks. Is it rational to live..md", "CP1 Overview: Opportunities & Risks"),
            ("cp1-1-earth-structure", "CP1/Concepts/1. Earth Structure Basics.md", "1. Earth Structure & Plate Driving Forces"),
            ("cp1-2-internal-forces", "CP1/Concepts/2. Internal forces and processes.md", "2. Internal Forces: Folding & Faulting"),
            ("cp1-2-3-volcanism", "CP1/Concepts/2.2.3 Volcanism.md", "2.3 Volcanism: Intrusive & Extrusive Features"),
            ("cp1-3-landforms", "CP1/Concepts/3. Tectonic landforms and features.md", "3. Tectonic Landforms Overview"),
            ("cp1-3-1-convergent", "CP1/Concepts/3.1 Convergent Plate Boundaries.md", "3.1 Convergent (Destructive) Plate Boundaries"),
            ("cp1-3-2-divergent", "CP1/Concepts/3.2 Divergent Plate Boundaries.md", "3.2 Divergent (Constructive) Plate Boundaries"),
            ("cp1-3-3-transform", "CP1/Concepts/3.3 Transform Plate Boundary.md", "3.3 Transform (Conservative) Plate Boundaries"),
            ("cp1-3-4-hotspot", "CP1/Concepts/3.4 Intraplate Volcanism- Hot Spot & Mantle Plume.md", "3.4 Intraplate Volcanism: Hotspots & Mantle Plumes"),
            ("cp1-4-hazards", "CP1/Concepts/4. Tectonic Hazards.md", "4. Tectonic Hazards & Mitigation Overview"),
            ("cp1-4-1-volcanoes", "CP1/Concepts/4.1 VOLCANIC ERUPTIONS.md", "4.1 Volcanic Eruptions: Products, Benefits & Measures"),
            ("cp1-4-2-earthquakes", "CP1/Concepts/4.2 EARTHQUAKES.md", "4.2 Earthquakes: Mechanics, Impacts & Measures"),
            ("cp1-4-3-tsunamis", "CP1/Concepts/4.3 TSUNAMIS.md", "4.3 Tsunamis: Formation & Coastal Protection"),
        ],
    },
    {
        "code": "CP2",
        "name": "River & Coastal Environments",
        "short": "Rivers & Coasts",
        "color": "#1D4ED8",
        "desc": "Fluvial systems, energy & landforms, Hong Kong river revitalisation, wave processes & coastal management.",
        "files": [
            ("cp2-overview", "CP2/Concepts/1.0 River & Coastal environment.md", "CP2 Overview: River & Coastal Environments"),
            ("cp2-1-1-river-system", "CP2/Concepts/1.1 River System.md", "1.1 The River System & Hydrological Cycle"),
            ("cp2-1-2-river-energy", "CP2/Concepts/1.2 River energy.md", "1.2 River Energy & Discharge Controls"),
            ("cp2-1-3-river-processes", "CP2/Concepts/1.3 River processes.md", "1.3 River Erosion, Transportation & Deposition"),
            ("cp2-1-4-fluvial-landforms", "CP2/Concepts/1.4 Fluvial Landforms.md", "1.4 Fluvial Landforms (Upper, Middle & Lower Course)"),
            ("cp2-1-5-river-management", "CP2/Concepts/1.5 River management.md", "1.5 River Management: Hard vs. Blue-Green Engineering"),
            ("cp2-2-5-coastal-management", "CP2/Concepts/2.5 Managing coastal environment.md", "2.5 Coastal Management & CEDD 4-Tier Strategy"),
            ("cp2-hk-coastal-cases", "CP2 HK Coastal Cases 2024-2026 (DBQ prep).md", "Hong Kong Coastal Cases (2024–2026)"),
            ("cp2-deep-bay-landsat", "Satellite data - Deep Bay 1993 vs 2026 (Landsat record).md", "Deep Bay Coastal Change: 1993 vs. 2026 Landsat Record"),
            ("cp2-river-fieldtrip-tai-chung-hau", "CP2/River Field Trip Record - Tai Chung Hau (12 Dec 2026).md", "River Fieldwork Record: Tai Chung Hau, Sai Kung (Dec 2026)"),
        ],
    },
    {
        "code": "CP3",
        "name": "Changing Industrial Location",
        "short": "Industry",
        "color": "#6D28D9",
        "desc": "Industrial location factors, China iron & steel shifts, Silicon Valley IT clustering, TNCs & deindustrialisation.",
        "files": [
            ("cp3-detailed", "CP3_Industrial_Location_Detailed_Notes.md", "CP3 Master Synthesis: Industrial Location"),
            ("cp3-1-1-factors", "CP3/Concepts/1.1 Industrial Location Factors (F6 Revision).md", "1.1 Industrial Location Factors & Inertia"),
            ("cp3-1-2-china", "CP3/Concepts/1.2 Industrial Development in China (F6 Revision).md", "1.2 Industrial Development in China & Steel Shifts"),
            ("cp3-1-3-silicon-valley", "CP3/Concepts/1.3 Silicon Valley Global IT Centre (F6 Revision).md", "1.3 Silicon Valley & Global IT Centres"),
            ("cp3-1-4-agglomeration", "CP3/Concepts/1.4 Industrial Agglomeration (F6 Revision).md", "1.4 Agglomeration Economies & Diseconomies"),
            ("cp3-1-5-tncs", "CP3/Concepts/1.5 Transnational Corporations TNCs (F6 Revision).md", "1.5 Transnational Corporations & Multi-Point Production"),
            ("cp3-1-6-deindustrialisation", "CP3/Concepts/1.6 Deindustrialization (F6 Revision).md", "1.6 Deindustrialisation & Post-Industrial Restructuring"),
            ("cp3-update-cases", "CP3 Update Cases 2025-2026.md", "CP3 Current World Cases (2025–2026): Green Steel & AI Hardware"),
        ],
    },
    {
        "code": "CP4",
        "name": "Building a Sustainable City",
        "short": "Urban (HK)",
        "color": "#0F766E",
        "desc": "Sustainable development, Hong Kong urban problems, RAISE PLS map skills, renewal, new towns & planning.",
        "files": [
            ("cp4-detailed", "CP4_Sustainable_City_Detailed_Notes.md", "CP4 Master Synthesis: Building a Sustainable City"),
            ("cp4-4-1-sustainable-dev", "CP4/Concepts/4.1 Sustainable Development (F6 Revision).md", "4.1 Sustainable Development & Three Pillars"),
            ("cp4-4-2-urban-problems", "CP4/Concepts/4.2 Urban Problems (F6 Revision).md", "4.2 Urban Problems: Inner-City Decay vs. Fringe Sprawl"),
            ("cp4-4-3-sustainable-city", "CP4/Concepts/4.3 Sustainable City Features (F6 Revision).md", "4.3 Sustainable City Features & Sponge City Design"),
            ("cp4-4-4-hk-cases", "CP4/Concepts/4.4 Hong Kong Case Studies (F6 Revision).md", "4.4 Hong Kong Case Studies & RAISE PLS Checklist"),
            ("cp4-4-5-planning", "CP4/Concepts/4.5 Planning Strategies (F6 Revision).md", "4.5 Urban Planning, Renewal & Land Supply Strategies"),
            ("cp4-4-6-challenges", "CP4/Concepts/4.6 Challenges of Sustainable Development (F6 Revision).md", "4.6 Challenges & Conflicts of Sustainable Development"),
        ],
    },
    {
        "code": "CP5",
        "name": "Combating Famine",
        "short": "Farming",
        "color": "#B45309",
        "desc": "Agricultural systems, soil water balance (P/Ep/Ea), Sahel vs. Southern California & sustainable farming.",
        "files": [
            ("cp5-detailed", "CP5/CP5_Combating_Famine_Detailed_Notes.md", "CP5 Master Synthesis: Combating Famine"),
            ("cp5-5-1-systems", "CP5/Concepts/5.1 Agricultural Systems (F6 Revision).md", "5.1 Agricultural Systems & Classifications"),
            ("cp5-5-2-sahel", "CP5/Concepts/5.2 Sahel Region (F6 Revision).md", "5.2 Sahel Region: Famine Causes & Low-Cost Conservation"),
            ("cp5-5-3-socal", "CP5/Concepts/5.3 Southern California (F6 Revision).md", "5.3 Southern California: Irrigation, Salinisation & Fixes"),
            ("cp5-5-4-famine", "CP5/Concepts/5.4 Famine Causes & Characteristics (F6 Revision).md", "5.4 Famine Causes & Interaction Model"),
            ("cp5-5-5-solutions", "CP5/Concepts/5.5 Combating Famine Solutions (F6 Revision).md", "5.5 Combating Famine: Relief vs. Long-Term Strategies"),
            ("cp5-5-6-sustainable", "CP5/Concepts/5.6 Sustainable Agriculture (F6 Revision).md", "5.6 Sustainable Agriculture & Context Suitability"),
            ("cp5-common-mistakes", "CP5/Common Mistakes in CP5 concepts.md", "Common Mistakes: Salinisation & Soil Water Balance (P/Ep/Ea)"),
            ("cp5-update-cases", "CP5 Update Cases 2025-2026.md", "CP5 Current World Cases (2025–2026)"),
        ],
    },
    {
        "code": "CP6",
        "name": "Disappearing Green Canopy",
        "short": "Rainforests",
        "color": "#15803D",
        "desc": "Equatorial climate, 5-layer structure, closed-to-open nutrient cycle, deforestation & rainforest management.",
        "files": [
            ("cp6-detailed", "CP6_Disappearing_Green_Canopy_Detailed_Notes.md", "CP6 Master Synthesis: Disappearing Green Canopy"),
            ("cp6-6-1-characteristics", "CP6/Concepts/6.1 Tropical Rainforest Characteristics (F6 Revision).md", "6.1 Tropical Rainforest Climate & Characteristics"),
            ("cp6-6-2-structure", "CP6/Concepts/6.2 Rainforest Structure (F6 Revision).md", "6.2 Five-Layer Vertical Structure & Adaptations"),
            ("cp6-6-3-nutrient-cycle", "CP6/Concepts/6.3 Nutrient Cycle (F6 Revision).md", "6.3 Gersmehl Nutrient Cycle"),
            ("cp6-6-4-energy-flow", "CP6/Concepts/6.4 Energy Flow and Ecological Equilibrium (F6 Revision).md", "6.4 Energy Flow & Ecological Equilibrium"),
            ("cp6-6-5-causes", "CP6/Concepts/6.5 Causes of Deforestation (F6 Revision).md", "6.5 Causes of Tropical Deforestation"),
            ("cp6-6-6-impacts", "CP6/Concepts/6.6 Impacts of Deforestation (F6 Revision).md", "6.6 Environmental & Socio-Economic Impacts"),
            ("cp6-6-7-patterns", "CP6/Concepts/6.7 Deforestation Patterns (F6 Revision).md", "6.7 Spatial Patterns of Deforestation"),
            ("cp6-6-8-carbon-cycle", "CP6/Concepts/6.8 Carbon Cycle (F6 Revision).md", "6.8 Carbon Cycle & Forest Carbon Sinks"),
            ("cp6-6-9-distribution", "CP6/Concepts/6.9 Global Distribution and Rate (F6 Revision).md", "6.9 Global Distribution & Deforestation Rates"),
            ("cp6-6-10-livelihood", "CP6/Concepts/6.10 Traditional Livelihood and Forest Dependence (F6 Revision).md", "6.10 Traditional Livelihood & Shifting Cultivation"),
            ("cp6-6-11-indigenous", "CP6/Concepts/6.11 Impacts on Indigenous Communities (F6 Revision).md", "6.11 Impacts on Indigenous Communities"),
            ("cp6-6-12-sustainable", "CP6/Concepts/6.12 Sustainable Management of Rainforests (F6 Revision).md", "6.12 Sustainable Management of Rainforests"),
            ("cp6-6-13-reforestation", "CP6/Concepts/6.13 Reforestation (F6 Revision).md", "6.13 Reforestation & Forest Restoration"),
            ("cp6-6-14-biofuels", "CP6/Concepts/6.14 Biofuels as an Alternative (F6 Revision).md", "6.14 Biofuels & Palm Oil Land-Use Trade-offs"),
            ("cp6-6-15-stakeholders", "CP6/Concepts/6.15 Roles of Different Parties (F6 Revision).md", "6.15 Roles of Different Stakeholders"),
            ("cp6-6-16-protected", "CP6/Concepts/6.16 Afforestation and Protected Areas (F6 Revision).md", "6.16 Afforestation & Protected Areas"),
            ("cp6-6-17-feedback", "CP6/Concepts/6.17 Feedback Mechanisms (F6 Revision).md", "6.17 Climate–Forest Positive Feedback Mechanisms"),
            ("cp6-6-18-climate-impacts", "CP6/Concepts/6.18 Climate Change Impacts on Forests (F6 Revision).md", "6.18 Climate Change Impacts on Rainforests"),
            ("cp6-6-19-plantations", "CP6/Concepts/6.19 Tree Plantations and the Nutrient Cycle (F6 Revision).md", "6.19 Tree Plantations & Nutrient Cycling (Closed → Open)"),
            ("cp6-update-cases", "CP6 Update Cases 2025-2026.md", "CP6 Current World Cases (2025–2026): Amazon & Indonesia"),
        ],
    },
    {
        "code": "CP7",
        "name": "Climate Change",
        "short": "Climate",
        "color": "#0369A1",
        "desc": "Earth's energy balance, enhanced greenhouse effect, evidence, UHI, mitigation, adaptation & HK Climate Action 2050.",
        "files": [
            ("cp7-detailed", "CP7_Global_Warming_Detailed_Notes.md", "CP7 Master Synthesis: Global Warming"),
            ("cp7-7-1-energy-balance", "CP7/Concepts/7.1 Earth's Energy Balance (F6 Revision).md", "7.1 Earth's Energy Balance (Shortwave vs. Longwave)"),
            ("cp7-7-2-greenhouse", "CP7/Concepts/7.2 The Greenhouse Effect (F6 Revision).md", "7.2 Natural vs. Enhanced Greenhouse Effect"),
            ("cp7-7-3-evidence", "CP7/Concepts/7.3 Evidence of Global Warming (F6 Revision).md", "7.3 Evidence of Global Warming"),
            ("cp7-7-4-scales", "CP7/Concepts/7.4 Weather, Climate & Scales (F6 Revision).md", "7.4 Weather, Climate & Spatial/Temporal Scales"),
            ("cp7-7-5-ghgs", "CP7/Concepts/7.5 Greenhouse Gases (F6 Revision).md", "7.5 Main Greenhouse Gases & Potency"),
            ("cp7-7-6-human", "CP7/Concepts/7.6 Human Activities (F6 Revision).md", "7.6 Human Sources of Emissions"),
            ("cp7-7-7-natural-vs-human", "CP7/Concepts/7.7 Natural vs Human Causes (F6 Revision).md", "7.7 Natural vs. Anthropogenic Drivers"),
            ("cp7-7-8-garbage", "CP7/Concepts/7.8 Garbage Burning & Human Activities (F6 Revision).md", "7.8 Waste Incineration, Landfills & Methane"),
            ("cp7-7-9-physical", "CP7/Concepts/7.9 Physical Impacts (F6 Revision).md", "7.9 Physical Impacts (Sea Level, Ice & Extremes)"),
            ("cp7-7-10-social", "CP7/Concepts/7.10 Social Impacts (F6 Revision).md", "7.10 Socio-Economic & Health Impacts"),
            ("cp7-7-11-regional", "CP7/Concepts/7.11 Regional Examples (F6 Revision).md", "7.11 Regional Impact Case Studies"),
            ("cp7-7-12-uhi", "CP7/Concepts/7.12 Urban Climate & Heat Island (F6 Revision).md", "7.12 Urban Climate & Urban Heat Island (UHI)"),
            ("cp7-7-13-winners-losers", "CP7/Concepts/7.13 Winners & Losers (F6 Revision).md", "7.13 Winners & Losers of Global Warming"),
            ("cp7-7-14-agreements", "CP7/Concepts/7.14 International Agreements (F6 Revision).md", "7.14 International Climate Agreements (Kyoto → Paris)"),
            ("cp7-7-15-responses", "CP7/Concepts/7.15 Countries' Responses (F6 Revision).md", "7.15 National Responses (MDCs vs. LDCs)"),
            ("cp7-7-16-challenges", "CP7/Concepts/7.16 Challenges of a Global Agreement (F6 Revision).md", "7.16 Challenges of Reaching a Global Agreement"),
            ("cp7-7-17-players", "CP7/Concepts/7.17 Conflicting Views & Key Players (F6 Revision).md", "7.17 Conflicting Views & Key Players"),
            ("cp7-7-18-emissions", "CP7/Concepts/7.18 Reducing Emissions (F6 Revision).md", "7.18 Mitigation: Reducing Emissions"),
            ("cp7-7-19-sequestration", "CP7/Concepts/7.19 Carbon Sequestration (F6 Revision).md", "7.19 Carbon Sequestration & Sinks"),
            ("cp7-7-20-need-adapt", "CP7/Concepts/7.20 The Need for Adaptation (F6 Revision).md", "7.20 Why Adaptation Is Unavoidable"),
            ("cp7-7-21-adaptation", "CP7/Concepts/7.21 Adaptation Strategies (F6 Revision).md", "7.21 Adaptation Strategies"),
            ("cp7-7-22-hk-trends", "CP7/Concepts/7.22 Observed Trends in Hong Kong (F6 Revision).md", "7.22 Observed Climate Trends in Hong Kong (HKO Data)"),
            ("cp7-7-23-hk-policy", "CP7/Concepts/7.23 Hong Kong's Policy Response (F6 Revision).md", "7.23 Hong Kong's Climate Action Plan 2050"),
            ("cp7-update-cases", "CP7 Update Cases 2025-2026.md", "CP7 Current World Cases (2025–2026)"),
        ],
    },
    {
        "code": "EP1",
        "name": "Dynamic Earth (HK)",
        "short": "EP1 Geology",
        "color": "#9A3412",
        "desc": "Hong Kong rock cycle, granite vs. volcanic tuff, marble karst, faulting, weathering, landslides & HK UNESCO Global Geopark.",
        "files": [
            ("ep1-overview", "EP1/EP1_Dynamic_Earth_HK.md", "EP1 Overview: The Building of Hong Kong"),
            ("ep1-geol-features", "EP1/EP1 Geological Features in HK (F6 Revision).md", "EP1 Master Synthesis: Geological Features in Hong Kong"),
            ("ep1-2-1-rock-types", "EP1/2.1 ROCK TYPES IN HONG KONG.md", "2.1 Igneous & Rock Types in Hong Kong"),
            ("ep1-2-2-sedimentary", "EP1/2.2 Sedimentary Rocks.md", "2.2 Sedimentary Rocks in Hong Kong"),
            ("ep1-2-3-metamorphic", "EP1/2.3 Metamorphic Rocks.md", "2.3 Metamorphic Rocks & Marble Control Zones"),
            ("ep1-3-3-faults", "EP1/3.3 Faults in Hong Kong.md", "3.3 Faults & Structural Weaknesses in Hong Kong"),
            ("ep1-4-1-weathering", "EP1/4.1 Weathering.md", "4.1 Weathering Processes vs. Forms in Hong Kong"),
            ("ep1-4-2-erosion", "EP1/4.2 Erosion.md", "4.2 Erosion, Rainsplash & Badlands"),
            ("ep1-4-3-mass-movement", "EP1/4.3 Mass Movement.md", "4.3 Mass Movement & Hong Kong Landslides"),
            ("ep1-5-1-granite", "EP1/5.1 Granite Landforms.md", "5.1 Granite Landforms & Tors"),
            ("ep1-5-2-volcanic", "EP1/5.2 Volcanic Landforms.md", "5.2 Volcanic Landforms & Hexagonal Columns"),
            ("ep1-5-3-geopark", "EP1/5.3 Hong Kong UNESCO Global Geopark.md", "5.3 Hong Kong UNESCO Global Geopark"),
            ("ep1-glossary", "EP1/EP1_Dynamic_Earth_Glossary.md", "EP1 Dynamic Earth Glossary & Exam Traps"),
            ("ep1-cases", "EP1/hk_geology_cases.md", "Hong Kong Geology & Landslide Case Bank"),
        ],
    },
    {
        "code": "MAPS_GIS",
        "name": "Map Reading & GIS",
        "short": "Map & GIS",
        "color": "#334155",
        "desc": "Conventional signs, 6-figure grid references, scale, contours, landform profiles, GIS layers & Hong Kong remote sensing.",
        "files": [
            ("m1-signs-grid", "Map and GIS/Concepts/M1 Conventional Signs and Grid Reference (F6 Revision).md", "M1 Conventional Signs & Grid Reference"),
            ("m2-scale", "Map and GIS/Concepts/M2 Scale and Map Measurement (F6 Revision).md", "M2 Scale, Distance & Area Measurement"),
            ("m3-contours", "Map and GIS/Concepts/M3 Contours and Landform Profiles (F6 Revision).md", "M3 Contours, Slope Gradient & Cross-Sections"),
            ("m4-data-handling", "Map and GIS/Concepts/M4 Map and Fieldwork Data Handling (F6 Revision).md", "M4 Map & Fieldwork Data Handling"),
            ("m5-gis-concepts", "Map and GIS/Concepts/M5 GIS Concepts (F6 Revision).md", "M5 GIS Concepts: Vector, Raster & Overlay"),
            ("m6-gis-hk", "Map and GIS/Concepts/M6 GIS and Remote Sensing in Hong Kong (F6 Revision).md", "M6 GIS & Remote Sensing in Hong Kong"),
        ],
    },
    {
        "code": "FIELDWORK",
        "name": "Fieldwork & 2027 Framework",
        "short": "Fieldwork",
        "color": "#475569",
        "desc": "Paper 1 Section B fieldwork enquiry cycle, sampling methods, qualitative urban research & 2027 HKDSE framework.",
        "files": [
            ("fw-2027-framework", "2027 HKDSE Geography Assessment Framework.md", "2027 HKDSE Geography Assessment Framework"),
            ("fw-skills-complete", "FBQ/Fieldwork_Skills_Complete.md", "Fieldwork Skills Complete Guide"),
            ("fw-geo-skills", "FBQ/Geographical_Skills_Notes.md", "Geographical Skills & Presentation Notes"),
            ("fw-fieldwork-complete", "FBQ/Geography_Fieldwork_Complete.md", "Applied Fieldwork Investigations (Rivers, Coasts, Urban, Industry)"),
            ("fw-qualitative", "FBQ/Qualitative Research Manual (Urban Geography).md", "Qualitative Research Manual (Urban Geography)"),
        ],
    },
]

# Resolve inline ![[...]] vault embeds to curated assets
INLINE_EMBED_MAP = {
    "cutaway-earth.jpg": ("diagram", "notes/assets/cp1/earth-structure-cutaway.jpg", "Internal structure of the Earth: crust, mantle (asthenosphere), outer liquid core and inner solid core.", "CP1 Teaching Diagram"),
    "z7DAeSicvTpKcStVRVhnNZ-1200-80.jpeg": ("map", "notes/assets/cp1/tectonic-plates-movement.png", "Global lithospheric plates and plate boundary movement directions.", "CP1 Teaching Map"),
    "Map_plate_tectonics_world.png": ("map", "notes/assets/cp1/world-plate-tectonics-map.png", "World map of major tectonic plates, mid-ocean ridges, ocean trenches and volcanic belts.", "USGS / Wikimedia Commons"),
    "convergent_usgs.jpg": ("diagram", "notes/assets/cp1/convergent-oo-collision.png", "Convergent plate subduction zone showing ocean trench and volcanic arc.", "CP1 Teaching Diagram"),
    "images-11.jpeg": ("diagram", "notes/assets/cp1/divergent-oo-ridge.png", "Divergent plate boundary (seafloor spreading at a mid-oceanic ridge).", "CP1 Teaching Diagram"),
    "images-12 1.jpeg": ("diagram", "notes/assets/cp1/transform-shear-zone.jpg", "Transform (conservative) plate boundary horizontal shear zone.", "CP1 Teaching Diagram"),
    "Annotated_Continental_Crust_Continental_Crust_CollisionKey_TermsContinental_collisionCrustal_folding_FoldingCompression_forceCrustal_uplift_UpliftSedimentary_layersAnticline_upward_fold_Syncline_downward_fold_Mountain_peak_SummitSnow_c_image_1.png": ("diagram", "notes/assets/cp1/convergent-cc-collision.png", "Continental–continental collision forming fold mountains (anticlines, synclines and thrust faults) without volcanism.", "CP1 Teaching Diagram"),
    "Annotated_Diagram_Oceanic_Oceanic_Collision_Ocean_Trench_Subduction_zone_Oceanic_plate_Continental_plate_Trench_axis_Deepest_point_Oceanic_lithosphere_Convergent_boundary_Steep_gradient_V_shaped_trough_Volcanic_Island_Arc_Subductio_image_1.png": ("diagram", "notes/assets/cp1/convergent-oo-collision.png", "Oceanic–oceanic subduction creating a deep V-shaped ocean trench and parallel volcanic island arc.", "CP1 Teaching Diagram"),
    "Annotated_diagramOceanic_Crust_Oceanic_Crust_Divergence_Seafloor_spreading_Forms_Mid_Oceanic_Ridge_Example_Mid_Atlantic_Ridge_East_Pacific_Rise_New_oceanic_crust_createdKey_Terms_Seafloor_spreading_Divergent_boundary_Mid_ocean_ridge__image_1.png": ("diagram", "notes/assets/cp1/divergent-oo-ridge.png", "Oceanic divergence and seafloor spreading forming a mid-ocean ridge and new basaltic crust.", "CP1 Teaching Diagram"),
    "Annotated_diagram_1_Continental_Crust_Continental_Crust_DivergenceKey_Terms_Tensional_force_Tension_Normal_faulting_Fault_line_Graben_downdropped_block_Horst_uplifted_block_Central_block_sinks_Parallel_faults_Valley_floor_Esca_image_1.png": ("diagram", "notes/assets/cp1/divergent-cc-rift.png", "Continental divergence under tension: normal faulting producing a graben (rift valley) and horst blocks.", "CP1 Teaching Diagram"),
    "transform-shear-zone-10x.jpg": ("diagram", "notes/assets/cp1/transform-shear-zone.jpg", "Transform (conservative) plate boundary horizontal shear zone generating shallow earthquakes without magma.", "CP1 Teaching Diagram"),
    "ChaitenCrossSection.jpg": ("diagram", "notes/assets/cp1/convergent-oc-chaiten.jpg", "Oceanic–continental subduction cross-section showing magma generation and explosive stratovolcanism.", "CP1 Teaching Diagram"),
    "make_the_fold_mountain_taller_image_1.png": ("diagram", "notes/assets/cp1/convergent-cc-collision.png", "Crustal compression and folding building high fold mountain belts.", "CP1 Teaching Diagram"),
    "Intraplate_Volcanism_Hot_Spot_Mantle_PlumeHawaiian_Islands_FormationProcessMantle_plume_hot_rock_rises_from_deep_mantleVolcano_forms_on_oceanic_crustPlate_moves_volcano_moves_away_from_hot_spotVolcano_becomes_extinct_new_volcano_formsChai_image_1.png": ("diagram", "notes/assets/cp1/hotspot-mantle-plume.png", "Intraplate hotspot volcanism: stationary mantle plume forms a chain of volcanic islands as the plate moves.", "CP1 Teaching Diagram"),
    "Intraplate_Volcanism_Hot_Spot_Mantle_PlumeHawaiian_Islands_FormationProcessMantle_plume_hot_rock_rises_from_deep_mantleVolcano_forms_on_oceanic_crustPlate_moves_volcano_moves_away_from_hot_spotVolcano_becomes_extinct_new_volcano_formsChai_image_1 1.png": ("diagram", "notes/assets/cp1/hotspot-mantle-plume.png", "Intraplate hotspot volcanism: stationary mantle plume forms a chain of volcanic islands as the plate moves.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_intrusive_and_extrusive_volcanic_features_in_cross_section_Include_ALL_these_elements_with_labelsEXTRUSIVE_FEATURES_Lava_flow_on_surface_Volcanic_cone_mountain_shape_volcanic_vent_Crater_bowl_shap_image_1.png": ("diagram", "notes/assets/cp1/intrusive-extrusive-volcanism.png", "Intrusive (batholith, sill, dyke) and extrusive (volcanic cone, crater, lava flow) volcanic features.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_intrusive_and_extrusive_volcanic_features_in_cross_section_Include_ALL_these_elements_with_labelsEXTRUSIVE_FEATURES_Lava_flow_on_surface_Volcanic_cone_mountain_shape_volcanic_vent_Crater_bowl_shap_image_1 1.png": ("diagram", "notes/assets/cp1/intrusive-extrusive-volcanism.png", "Intrusive and extrusive volcanic features in cross-section.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_comparing_VENT_ERUPTION_and_FISSURE_ERUPTION_side_by_side_LEFT_SIDE_VENT_ERUPTION_Single_central_volcanic_ventpipe_Volcanic_cone_shape_Show_magma_rising_through_central_pipe_Explosive_or_effusive_eruption__image_1.png": ("diagram", "notes/assets/cp1/vent-vs-fissure-eruption.png", "Comparison of central vent eruption (cone building) vs. fissure eruption (lava plateau).", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_comparing_VENT_ERUPTION_and_FISSURE_ERUPTION_side_by_side_LEFT_SIDE_VENT_ERUPTION_Single_central_volcanic_ventpipe_Volcanic_cone_shape_Show_magma_rising_through_central_pipe_Explosive_or_effusive_eruption__image_1 2.png": ("diagram", "notes/assets/cp1/vent-vs-fissure-eruption.png", "Comparison of central vent eruption vs. fissure eruption.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_THREE_TYPES_OF_VOLCANOES_in_cross_section_side_by_side_for_comparisonLEFT_SHIELD_VOLCANO_Gentle_slopes_less_than_10_degrees_Wide_flattened_dome_shape_Fluid_basaltic_lava_flowing_smoothly_Show_qui_image_1.png": ("diagram", "notes/assets/cp1/three-volcano-types.png", "Three volcano types compared: gentle shield volcano, steep explosive composite volcano, and cinder cone.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_THREE_TYPES_OF_VOLCANOES_in_cross_section_side_by_side_for_comparisonLEFT_SHIELD_VOLCANO_Broad_gentle_slopes_less_than_10_degrees_Wide_base_flattened_dome_shape_Fluid_basaltic_lava_flowing_smoothl_image_1.png": ("diagram", "notes/assets/cp1/three-volcano-types.png", "Three volcano types compared in cross-section.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_VOLCANIC_PRODUCTS_AND_THEIR_IMPACTS_BY_DISTANCE_from_the_crater_Include_this_layoutCENTER_OF_DIAGRAM_Show_a_cross_section_of_a_volcano_with_explosive_eruption_Ash_cloud_rising_high_Lava_flows_down_the_image_1.png": ("diagram", "notes/assets/cp1/volcanic-products-impacts.png", "Volcanic products and hazard zones by distance from the crater (pyroclastic flows, lava, bombs, ashfall, lahars).", "CP1 Teaching Diagram"),
    "Create_an_educational_cross_section_diagram_showing_EARTHQUAKE_FORMATION_AND_KEY_TERMS_Include_this_layoutCROSS_SECTION_VIEW_Show_underground_with_rock_layers_Show_a_FAULT_LINE_crack_in_crust_Show_PLATES_on_both_sides_of_the_faultKEY_EL_image_1.png": ("diagram", "notes/assets/cp1/earthquake-formation.png", "Earthquake formation: focus (hypocentre), epicentre, fault plane and radiating seismic waves.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_EARTHQUAKE_EARLY_WARNING_SYSTEMS_Show_how_warning_worksMAIN_DIAGRAM_Timeline_showing_P_waves_and_S_waves_Draw_a_timeline_from_left_earthquake_starts_to_right_Show_Focus_underground_P_wave_circle_image_1.png": ("diagram", "notes/assets/cp1/earthquake-early-warning.png", "Earthquake early warning: fast P-waves trigger automated shutoffs seconds before destructive S-waves arrive.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_EARTHQUAKE_EARLY_WARNING_SYSTEMS_Show_how_warning_worksMAIN_DIAGRAM_Timeline_showing_P_waves_and_S_waves_Draw_a_timeline_from_left_earthquake_starts_to_right_Show_Focus_underground_P_wave_circle_image_1 1.png": ("diagram", "notes/assets/cp1/earthquake-early-warning.png", "Earthquake early warning timeline (P-waves vs. S-waves).", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_EARTHQUAKE_ENGINEERING_SOLUTIONS_Show_4_different_technologies_in_cross_section1_BASE_ISOLATION_Show_building_with_flexible_bearingsrubber_pads_at_base_Arrows_showing_how_building_can_move_side_to_side_image_1.png": ("diagram", "notes/assets/cp1/earthquake-engineering.png", "Earthquake-resistant engineering: base isolation bearings, cross-bracing, tuned mass dampers and shear walls.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_EARTHQUAKE_PLANNING_LAND_USE_MEASURES_Show_4_different_measures1_SEISMIC_ZONING_Show_map_with_different_coloured_zones_red_high_risk_yellow_medium_green_low_Show_buildings_only_in_greenyellow__image_1.png": ("diagram", "notes/assets/cp1/earthquake-landuse-planning.png", "Earthquake land-use zoning, open evacuation spaces, height limits and setback rules.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_THREE_WAYS_TSUNAMIS_ARE_FORMED_Show_three_sectionsSECTION_1_SUBMARINE_EARTHQUAKE_Cross_section_Show_underwater_earthquake_occurring_Show_seafloor_moving_VERTICALLY_up_or_down_Show_water_being_push_image_1.png": ("diagram", "notes/assets/cp1/tsunami-formation.png", "Three mechanisms forming tsunamis: submarine vertical-displacement earthquake, submarine landslide and volcanic eruption.", "CP1 Teaching Diagram"),
    "Create_an_educational_diagram_showing_STRUCTURAL_MEASURES_TO_REDUCE_TSUNAMI_IMPACTS_Show_5_different_measures1_SEA_WALLS_Draw_coastline_with_concrete_wall_built_along_shore_Show_tsunami_wave_hitting_wall_and_being_blocked_Label_sea_wall_w_image_1.png": ("diagram", "notes/assets/cp1/tsunami-structural-measures.png", "Structural tsunami defences: seawalls, offshore breakwaters, coastal forests, floodgates and evacuation towers.", "CP1 Teaching Diagram"),
    "Kochi-tsunami-hazard-map-2048x1448.jpg": ("map", "notes/assets/cp1/kochi-tsunami-hazard-map.jpg", "Kochi (Japan) tsunami hazard inundation and evacuation zoning map.", "Kochi City / MLIT Hazard Map"),
    "China - steel plant locations by period.png": ("map", "notes/assets/cp3/map-china-steel-by-period.png", "China iron and steel plant locations across four historical periods (pre-1949, 1949–78, 1978–2000s, 2010s–2020s).", "CP3 Teaching Map"),
    "Fig 1 Technology redraws the map (2020s).png": ("diagram", "notes/assets/cp3/diagram-tech-redraws-map.png", "How 2020s technologies (EAF scrap steel, automation, high-speed networks) reshape industrial location.", "CP3 Teaching Diagram"),
    "Fig 2 Multi-point production IT industry.png": ("diagram", "notes/assets/cp3/diagram-it-multipoint-production.png", "TNC multi-point production in the global IT industry (R&D HQ in MDCs vs. hardware assembly in lower-cost hubs).", "CP3 Teaching Diagram"),
    "Fig 3 Nutrient cycle - closed and open after deforestation.png": ("diagram", "notes/assets/cp6/diagram-nutrient-cycle-closed-open.png", "Rainforest nutrient cycle: closed cycle under intact canopy (70–80% in biomass) vs. open leaky cycle after deforestation.", "CP6 Teaching Diagram"),
    "Fig 1 Deforestation rate by region 1990-2025.png": ("diagram", "notes/assets/cp6/chart-deforestation-by-region.png", "Annual deforestation rate by world region (1990–2025).", "FAO Forest Resources Assessment"),
    "Fig 2 Brazil Amazon deforestation rate 2012-2024.png": ("diagram", "notes/assets/cp6/chart-amazon-deforestation.png", "Brazilian Amazon annual deforestation trend (2012–2024).", "INPE PRODES Data"),
    "DBQ Fig1 - Deep Bay study area map.png": ("map", "notes/assets/cp2/map-deep-bay-study-area.png", "Deep Bay (Hau Hoi Wan) study area map showing Shenzhen River, Mai Po, Tsim Bei Tsui and Tin Shui Wai.", "CP2 Local Case Map"),
    "DBQ Fig3 - satellite images 1993 vs 2026.png": ("map", "notes/assets/cp2/map-deep-bay-landsat-1993-2026.png", "Landsat satellite comparison of Deep Bay / Shenzhen Bay (1993 vs. 2026) showing coastal reclamation and wetland squeeze.", "USGS/NASA Landsat Record"),
    "Source - Shap Sze Heung construction aerial Dec 2020 (Wpcpey, CC BY 4.0).jpg": ("photo", "notes/assets/cp2/photo-shap-sze-heung-2020.jpg", "Shap Sze Heung (Three Fathoms Cove) coastal construction aerial view, Dec 2020.", "Wpcpey (CC BY 4.0)"),
    "Source - Shap Sze Heung construction aerial May 2024 (十四鄉).jpg": ("photo", "notes/assets/cp2/photo-shap-sze-heung-2024.jpg", "Shap Sze Heung coastal urban development aerial view, May 2024.", "Wikimedia Commons"),
    "Source - mangrove mudflat at breakwater (Underwaterbuffalo, CC BY-SA 4.0).jpg": ("photo", "notes/assets/cp2/photo-hk-mangrove-mudflat.jpg", "Intertidal mangrove mudflat behind coastal breakwater in Hong Kong.", "Underwaterbuffalo (CC BY-SA 4.0)"),
    "EP1 Fig1 - marble belt and statutory control zones (NW New Territories).png": ("map", "notes/assets/ep1/map-hk-marble-control-zones.png", "Northwest New Territories buried marble belt and statutory Scheduled Area foundation-control zones.", "HK CEDD / GEO Reference Map"),
    "EP1 Fig2 - metamorphism, dissolution and the foundation limit (section).png": ("diagram", "notes/assets/ep1/diagram-marble-dissolution-section.png", "Cross-section of contact metamorphism, karst dissolution cavities in buried marble, and piling constraints.", "EP1 Teaching Diagram"),
    "Site Map - Tai Chung Hau (Sites A-D).jpg": ("map", "notes/assets/cp2/map-tai-chung-hau-fieldwork.jpg", "Fieldwork location map of the Tai Chung Hau / Pak Kong river system (Sai Kung) marking Sites A, B, C, and D.", "HKDSE CP2 Field Trip, 12 Dec 2026"),
    "GIS Map - Tai Chung Hau River Sites (WGS84).png": ("map", "notes/assets/cp2/map-tai-chung-hau-gis-sites.png", "GIS Site Map (WGS84) plotting Sites A–C & D with OpenStreetMap streams, 20 m DEM contours, and a zoomed z18 confluence inset for Sites B & C.", "Esri / OSM / AWS Terrarium DEM"),
    "Tai Chung Hau River Profile & Discharge Chart.svg": ("diagram", "notes/assets/cp2/svg-tai-chung-hau-fieldwork-profile.svg", "Scaled channel cross-sections and summary metrics across Sites A–C highlighting the post-confluence jump in discharge and channel capacity.", "HKDSE CP2 Fieldwork Synthesis, 12 Dec 2026"),
}


def fig(kind, src, caption, credit=""):
    return {"kind": kind, "src": src, "caption": caption, "credit": credit}


def photo_fig(key):
    info = PHOTO_CREDITS.get(key)
    if not info:
        return None
    return {
        "kind": "photo",
        "src": info["path"],
        "caption": info["caption"],
        "credit": f"{info['author']} ({info['license']})",
        "sourceUrl": info["source_url"],
    }


# Curated per-note Visual Gallery additions (ensuring every module & key note has diagrams, maps, AND real photos)
NOTE_GALLERIES = {
    "cp1-overview": [
        fig("map", "notes/assets/cp1/world-plate-tectonics-map.png", "Global distribution of tectonic plates, ocean trenches, mid-ocean ridges and active volcanoes.", "USGS / Wikimedia Commons"),
        fig("photo", "notes/assets/cp1/photo-mount-fuji-stratovolcano.jpg", PHOTO_CREDITS["cp1/photo-mount-fuji-stratovolcano.jpg"]["caption"], f"{PHOTO_CREDITS['cp1/photo-mount-fuji-stratovolcano.jpg']['author']} ({PHOTO_CREDITS['cp1/photo-mount-fuji-stratovolcano.jpg']['license']})"),
    ],
    "cp1-1-earth-structure": [
        fig("map", "notes/assets/cp1/world-plate-tectonics-map.png", "Global distribution of major tectonic plates and plate boundary types.", "USGS / Wikimedia Commons"),
    ],
    "cp1-3-1-convergent": [
        fig("photo", "notes/assets/cp1/photo-mount-fuji-stratovolcano.jpg", PHOTO_CREDITS["cp1/photo-mount-fuji-stratovolcano.jpg"]["caption"], f"{PHOTO_CREDITS['cp1/photo-mount-fuji-stratovolcano.jpg']['author']} ({PHOTO_CREDITS['cp1/photo-mount-fuji-stratovolcano.jpg']['license']})"),
    ],
    "cp1-3-3-transform": [
        fig("photo", "notes/assets/cp1/photo-san-andreas-fault.jpg", PHOTO_CREDITS["cp1/photo-san-andreas-fault.jpg"]["caption"], f"{PHOTO_CREDITS['cp1/photo-san-andreas-fault.jpg']['author']} ({PHOTO_CREDITS['cp1/photo-san-andreas-fault.jpg']['license']})"),
    ],
    "cp1-4-2-earthquakes": [
        fig("map", "notes/assets/cp1/panama-earthquake-2026-map.png", "Tectonic setting map of the 2026 Panama–Nazca–Caribbean plate-margin earthquake.", "USGS / CP1 Update Case Map"),
    ],
    "cp1-4-3-tsunamis": [
        fig("photo", "notes/assets/cp1/photo-tsunami-seawall-japan.jpg", PHOTO_CREDITS["cp1/photo-tsunami-seawall-japan.jpg"]["caption"], f"{PHOTO_CREDITS['cp1/photo-tsunami-seawall-japan.jpg']['author']} ({PHOTO_CREDITS['cp1/photo-tsunami-seawall-japan.jpg']['license']})"),
    ],
    "cp2-overview": [
        fig("diagram", "notes/assets/cp2/svg-river-long-profile.svg", "River long profile from steep upper source to wide lower-course floodplain and delta.", "CP2 Core Syllabus Diagram"),
        fig("photo", "notes/assets/cp2/photo-durdle-door-arch.jpg", "Durdle Door headland, bay and sea arch formed by differential wave erosion on a discordant coast.", "CP2 Coastal Case Photo"),
    ],
    "cp2-1-1-river-system": [
        fig("diagram", "notes/assets/cp2/diagram-storm-hydrograph.png", "Storm hydrograph comparing urbanised (short lag time, flashy peak) vs. vegetated catchments.", "CP2 Hydrograph Schematic"),
        fig("map", "notes/assets/cp2/map-kai-tak-catchment.png", "Lion Rock to Kai Tak River catchment contour map showing steep upper slopes draining into dense East Kowloon.", "HK Topographic Reference"),
    ],
    "cp2-1-2-river-energy": [
        fig("diagram", "notes/assets/cp2/svg-river-long-profile.svg", "Downstream changes in gradient, discharge, velocity and dominant fluvial processes.", "CP2 Core Syllabus Diagram"),
    ],
    "cp2-1-3-river-processes": [
        fig("diagram", "notes/assets/cp2/svg-river-long-profile.svg", "Where vertical erosion, lateral erosion, transportation and deposition dominate along the river course.", "CP2 Core Syllabus Diagram"),
    ],
    "cp2-1-4-fluvial-landforms": [
        fig("diagram", "notes/assets/cp2/svg-river-long-profile.svg", "Upper-course V-valleys/waterfalls, middle-course meanders/oxbow lakes, and lower-course floodplains/deltas.", "CP2 Core Syllabus Diagram"),
    ],
    "cp2-1-5-river-management": [
        fig("diagram", "notes/assets/cp2/svg-river-channelisation-vs-revitalisation.svg", "Concrete channelisation vs. blue-green river revitalisation paired with underground box culverts.", "HK DSD Design Principles"),
        fig("photo", "notes/assets/cp2/photo-kai-tak-river-hk.jpg", PHOTO_CREDITS["cp2/photo-kai-tak-river-hk.jpg"]["caption"], f"{PHOTO_CREDITS['cp2/photo-kai-tak-river-hk.jpg']['author']} ({PHOTO_CREDITS['cp2/photo-kai-tak-river-hk.jpg']['license']})"),
    ],
    "cp2-2-5-coastal-management": [
        fig("diagram", "notes/assets/cp2/svg-coastal-longshore-drift.svg", "Longshore drift mechanism, groyne interference (Terminal Groyne Syndrome) and CEDD 4-tier strategy.", "HK CEDD Shoreline Framework"),
        fig("photo", "notes/assets/cp2/photo-flamborough-stack.jpg", "Sea stack and wave-cut platform at Flamborough Head formed by headland erosion and cliff retreat.", "CP2 Coastal Photo"),
        fig("photo", "notes/assets/cp2/photo-cape-cod-spit.jpg", "Hooked sand spit formed by longshore drift extending across a sheltered bay.", "CP2 Coastal Photo"),
        fig("photo", "notes/assets/cp2/photo-ffrith-groyne.jpg", "Timber groyne trapping sand on the updrift side while starving the downdrift shore.", "CP2 Coastal Photo"),
        fig("photo", "notes/assets/cp2/photo-wu-chau-tombolo.jpg", "Aerial view of Wu Chau tombolo (Three Fathoms Cove, Hong Kong) formed in sheltered wave-shadow waters.", "Wpcpey (CC BY 4.0)"),
    ],
    "cp2-hk-coastal-cases": [
        fig("map", "notes/assets/cp2/map-three-fathoms-cove.png", "Three Fathoms Cove (Kei Ling Ha Hoi) coastal study map, Sai Kung West.", "CP2 Local Case Map"),
        fig("diagram", "notes/assets/cp2/diagram-tombolo-formation.png", "Wave refraction and longshore sediment accumulation behind an offshore island forming a tombolo.", "CP2 Teaching Diagram"),
        fig("diagram", "notes/assets/cp2/diagram-shore-cross-section.png", "Intertidal mudflat, mangrove belt and seawall cross-section along Deep Bay.", "CP2 Teaching Diagram"),
        fig("photo", "notes/assets/cp2/photo-hk-mangrove-mudflat.jpg", "Intertidal mangrove mudflat acting as a natural wave buffer in Hong Kong.", "Underwaterbuffalo (CC BY-SA 4.0)"),
    ],
    "cp2-deep-bay-landsat": [
        fig("map", "notes/assets/cp2/map-deep-bay-study-area.png", "Deep Bay study area showing Shenzhen River, Mai Po Ramsar wetlands and urban fringes.", "CP2 Local Case Map"),
        fig("map", "notes/assets/cp2/map-deep-bay-landsat-1993-2026.png", "Landsat satellite pair (1993 vs. 2026) revealing rapid urbanisation and coastal reclamation around Deep Bay.", "USGS/NASA Landsat"),
    ],
    "cp2-river-fieldtrip-tai-chung-hau": [
        fig("photo", "notes/assets/cp2/photo-tai-chung-hau-site-a-steps.jpg", "Site A cascading bedrock steps and moss-covered boulders in shaded woodland, explaining supersaturated dissolved oxygen (159.7%) and coolest water temperature (20.0 °C).", "CP2 Field Trip, 12 Dec 2026"),
        fig("photo", "notes/assets/cp2/photo-tai-chung-hau-site-a-channel.jpg", "Site A pool-and-riffle channel with large immobile angular boulders creating high channel roughness and slowing mean velocity (0.134 m/s).", "CP2 Field Trip, 12 Dec 2026"),
        fig("photo", "notes/assets/cp2/photo-tai-chung-hau-site-b-riffle.jpg", "Site B narrow (2.60 m), shallow (10.6 cm) cobble-and-pebble riffle beneath dense riparian canopy, sustaining brisk velocity (0.291 m/s) despite minimal discharge (0.080 m³/s).", "CP2 Field Trip, 12 Dec 2026"),
        fig("photo", "notes/assets/cp2/photo-tai-chung-hau-site-c-viaduct.jpg", "Site C wide (4.90 m), deep (49.6 cm) post-confluence channel beside the concrete Sai Kung Highway viaduct, carrying peak discharge (0.659 m³/s).", "CP2 Field Trip, 12 Dec 2026"),
    ],
    "cp3-detailed": [
        fig("diagram", "notes/assets/cp3/svg-industrial-location-factors.svg", "Industrial location synthesis: heavy weight-losing steel, high-tech agglomeration and TNC multi-point production.", "CP3 Core Syllabus"),
        fig("map", "notes/assets/cp3/map-china-steel-centres.png", "Major iron and steel production centres in China.", "CP3 Teaching Map"),
    ],
    "cp3-1-1-factors": [
        fig("diagram", "notes/assets/cp3/svg-industrial-location-factors.svg", "Dominant industrial location factors by industry orientation and industrial inertia.", "CP3 Core Syllabus"),
    ],
    "cp3-1-2-china": [
        fig("diagram", "notes/assets/cp3/chart-china-crude-steel.png", "China crude steel production trend (2021–2025).", "World Steel Association / CP3 Data"),
        fig("map", "notes/assets/cp3/map-fangchenggang-regional.png", "Fangchenggang deep-water coastal steel base regional location in Guangxi (Beibu Gulf).", "CP3 Case Map"),
        fig("map", "notes/assets/cp3/map-fangchenggang-port.png", "Fangchenggang city and deep-water bulk port layout for imported iron ore.", "CP3 Case Map"),
        fig("diagram", "notes/assets/cp3/diagram-electric-arc-furnace.png", "Electric Arc Furnace (EAF) steelmaking recycling scrap metal with much lower carbon intensity.", "CP3 Technical Diagram"),
        fig("photo", "notes/assets/cp3/photo-steelworks-blast-furnace.jpg", PHOTO_CREDITS["cp3/photo-steelworks-blast-furnace.jpg"]["caption"], f"{PHOTO_CREDITS['cp3/photo-steelworks-blast-furnace.jpg']['author']} ({PHOTO_CREDITS['cp3/photo-steelworks-blast-furnace.jpg']['license']})"),
    ],
    "cp3-1-3-silicon-valley": [
        fig("photo", "notes/assets/cp3/photo-silicon-valley-campus.jpg", PHOTO_CREDITS["cp3/photo-silicon-valley-campus.jpg"]["caption"], f"{PHOTO_CREDITS['cp3/photo-silicon-valley-campus.jpg']['author']} ({PHOTO_CREDITS['cp3/photo-silicon-valley-campus.jpg']['license']})"),
        fig("map", "notes/assets/cp3/map-ai-it-demand-2026.png", "Global AI-era IT demand centres and data-infrastructure distribution (FY2026).", "CP3 Research Map"),
    ],
    "cp3-1-4-agglomeration": [
        fig("diagram", "notes/assets/cp3/svg-industrial-location-factors.svg", "External economies of agglomeration vs. diseconomies driving decentralisation.", "CP3 Core Syllabus"),
    ],
    "cp3-1-5-tncs": [
        fig("diagram", "notes/assets/cp3/diagram-it-multipoint-production.png", "Multi-point production across MDC R&D hubs and LDC manufacturing sites.", "CP3 Teaching Diagram"),
        fig("map", "notes/assets/cp3/map-it-hardware-assembly-2026.png", "Global shift of IT hardware assembly toward Southeast Asia and India ('China + 1', FY2026).", "CP3 Research Map"),
        fig("photo", "notes/assets/cp3/photo-hk-kwai-tsing-port.jpg", PHOTO_CREDITS["cp3/photo-hk-kwai-tsing-port.jpg"]["caption"], f"{PHOTO_CREDITS['cp3/photo-hk-kwai-tsing-port.jpg']['author']} ({PHOTO_CREDITS['cp3/photo-hk-kwai-tsing-port.jpg']['license']})"),
    ],
    "cp3-update-cases": [
        fig("diagram", "notes/assets/cp3/diagram-green-blast-furnace.png", "Green blast furnace upgrades reducing coal consumption and emissions.", "CP3 Technical Diagram"),
        fig("diagram", "notes/assets/cp3/diagram-hydrogen-dri.png", "Hydrogen Direct Reduced Iron (H₂-DRI) low-carbon steelmaking pathway.", "CP3 Technical Diagram"),
    ],
    "cp4-detailed": [
        fig("diagram", "notes/assets/cp4/svg-urban-land-use-bid-rent.svg", "Bid-rent gradient and Hong Kong urban land-use zones.", "CP4 Core Syllabus"),
        fig("map", "notes/assets/cp4/svg-hk-new-towns-northern-metropolis-map.svg", "Hong Kong urban core, 9 New Towns and Northern Metropolis New Development Areas.", "HK Planning Department (Schematic)"),
    ],
    "cp4-4-1-sustainable-dev": [
        fig("diagram", "notes/assets/cp4/svg-sustainable-sponge-city.svg", "Three pillars of urban sustainability integrated into compact transit-oriented design.", "CP4 Core Syllabus"),
    ],
    "cp4-4-2-urban-problems": [
        fig("diagram", "notes/assets/cp4/svg-urban-land-use-bid-rent.svg", "Inner-city decay zone vs. rural–urban fringe encroachment along the bid-rent gradient.", "CP4 Core Syllabus"),
        fig("photo", "notes/assets/cp4/photo-mong-kok-high-density.jpg", PHOTO_CREDITS["cp4/photo-mong-kok-high-density.jpg"]["caption"], f"{PHOTO_CREDITS['cp4/photo-mong-kok-high-density.jpg']['author']} ({PHOTO_CREDITS['cp4/photo-mong-kok-high-density.jpg']['license']})"),
    ],
    "cp4-4-3-sustainable-city": [
        fig("diagram", "notes/assets/cp4/svg-sustainable-sponge-city.svg", "Compact Transit-Oriented Development (TOD), air ventilation breezeways and Sponge City features.", "CP4 Core Syllabus"),
        fig("photo", "notes/assets/cp4/photo-hk-urban-park-greening.jpg", PHOTO_CREDITS["cp4/photo-hk-urban-park-greening.jpg"]["caption"], f"{PHOTO_CREDITS['cp4/photo-hk-urban-park-greening.jpg']['author']} ({PHOTO_CREDITS['cp4/photo-hk-urban-park-greening.jpg']['license']})"),
    ],
    "cp4-4-4-hk-cases": [
        fig("map", "notes/assets/cp4/svg-hk-new-towns-northern-metropolis-map.svg", "Spatial layout of Hong Kong's urban core, New Towns (Sha Tin, Tai Po, Tung Chung) and Northern Metropolis.", "HK Planning Department (Schematic)"),
        fig("photo", "notes/assets/cp4/photo-shatin-new-town-hk.jpg", PHOTO_CREDITS["cp4/photo-shatin-new-town-hk.jpg"]["caption"], f"{PHOTO_CREDITS['cp4/photo-shatin-new-town-hk.jpg']['author']} ({PHOTO_CREDITS['cp4/photo-shatin-new-town-hk.jpg']['license']})"),
    ],
    "cp4-4-5-planning": [
        fig("map", "notes/assets/cp4/svg-hk-new-towns-northern-metropolis-map.svg", "Hong Kong decentralisation and New Development Area planning framework.", "HK Planning Department (Schematic)"),
    ],
    "cp5-detailed": [
        fig("diagram", "notes/assets/cp5/svg-farming-system-model.svg", "Agricultural open system model (inputs, processes, outputs, feedback) and soil water balance rule.", "CP5 Core Syllabus"),
    ],
    "cp5-5-1-systems": [
        fig("diagram", "notes/assets/cp5/svg-farming-system-model.svg", "Physical and cultural inputs driving farming processes and outputs.", "CP5 Core Syllabus"),
        fig("photo", "notes/assets/cp5/harvester.jpg", "Large-scale combine harvester illustrating capital-intensive, labour-saving mechanised farming.", "CP5 Teaching Photo"),
    ],
    "cp5-5-2-sahel": [
        fig("diagram", "notes/assets/cp5/svg-sahel-conservation-methods.svg", "Sahel low-cost conservation toolkit: zaï pits, contour stone lines, half-moons and subsurface sand dams.", "FAO / CP5 Section 5.2"),
        fig("photo", "notes/assets/cp5/photo-sahel-zai-bunds.jpg", PHOTO_CREDITS["cp5/photo-sahel-zai-bunds.jpg"]["caption"], f"{PHOTO_CREDITS['cp5/photo-sahel-zai-bunds.jpg']['author']} ({PHOTO_CREDITS['cp5/photo-sahel-zai-bunds.jpg']['license']})"),
    ],
    "cp5-5-3-socal": [
        fig("diagram", "notes/assets/cp5/svg-socal-irrigation-salinisation.svg", "Capillary-rise topsoil salinisation under arid flood irrigation vs. drip, canal lining and subsurface drainage.", "CP5 Section 5.3"),
        fig("photo", "notes/assets/cp5/aqueduct.jpg", "California concrete-lined aqueduct transporting water hundreds of kilometres to arid farming basins.", "CP5 Teaching Photo"),
        fig("photo", "notes/assets/cp5/photo-california-irrigated-valley.jpg", PHOTO_CREDITS["cp5/photo-california-irrigated-valley.jpg"]["caption"], f"{PHOTO_CREDITS['cp5/photo-california-irrigated-valley.jpg']['author']} ({PHOTO_CREDITS['cp5/photo-california-irrigated-valley.jpg']['license']})"),
        fig("photo", "notes/assets/cp5/photo-drip-irrigation-field.jpg", PHOTO_CREDITS["cp5/photo-drip-irrigation-field.jpg"]["caption"], f"{PHOTO_CREDITS['cp5/photo-drip-irrigation-field.jpg']['author']} ({PHOTO_CREDITS['cp5/photo-drip-irrigation-field.jpg']['license']})"),
        fig("photo", "notes/assets/cp5/salinity.jpg", "White alkaline salt crust on irrigated arid-zone topsoil reducing crop germination.", "CP5 Teaching Photo"),
    ],
    "cp5-5-5-solutions": [
        fig("photo", "notes/assets/cp5/hydro.jpg", "Controlled-environment hydroponics eliminating soil salinisation and cutting water loss.", "CP5 Teaching Photo"),
        fig("photo", "notes/assets/cp5/tissue.jpg", "Plant tissue culture and biotechnology producing drought- and pest-tolerant seedlings.", "CP5 Teaching Photo"),
    ],
    "cp5-5-6-sustainable": [
        fig("photo", "notes/assets/cp5/algal.jpg", "Eutrophication algal bloom caused by excess nitrogen/phosphorus fertiliser runoff into waterways.", "CP5 Teaching Photo"),
        fig("photo", "notes/assets/cp5/spraying.jpg", "Agrochemical spraying — raises short-term yields but risks pest resistance and biomagnification.", "CP5 Teaching Photo"),
    ],
    "cp5-common-mistakes": [
        fig("diagram", "notes/assets/cp5/svg-socal-irrigation-salinisation.svg", "Step-by-step capillary salinisation mechanism and soil water balance relationships.", "CP5 Core Syllabus"),
    ],
    "cp6-detailed": [
        fig("map", "notes/assets/cp6/svg-global-rainforest-belt-map.svg", "Global distribution of tropical rainforests (10°N–10°S) across Amazon, Congo and Southeast Asia.", "FAO / CP6 Syllabus"),
        fig("diagram", "notes/assets/cp6/svg-rainforest-vertical-layers.svg", "Five-layer tropical rainforest vertical profile and plant adaptations.", "CP6 Core Syllabus"),
    ],
    "cp6-6-1-characteristics": [
        fig("map", "notes/assets/cp6/svg-global-rainforest-belt-map.svg", "Equatorial tropical rainforest belt between 10°N and 10°S.", "FAO / CP6 Syllabus"),
        fig("photo", "notes/assets/cp6/photo-tropical-rainforest-canopy.jpg", PHOTO_CREDITS["cp6/photo-tropical-rainforest-canopy.jpg"]["caption"], f"{PHOTO_CREDITS['cp6/photo-tropical-rainforest-canopy.jpg']['author']} ({PHOTO_CREDITS['cp6/photo-tropical-rainforest-canopy.jpg']['license']})"),
    ],
    "cp6-6-2-structure": [
        fig("diagram", "notes/assets/cp6/svg-rainforest-vertical-layers.svg", "Five vertical strata (emergent, canopy, understorey, shrub, undergrowth) and adaptations.", "CP6 Section 6.2"),
        fig("photo", "notes/assets/cp6/photo-rainforest-buttress-roots.jpg", PHOTO_CREDITS["cp6/photo-rainforest-buttress-roots.jpg"]["caption"], f"{PHOTO_CREDITS['cp6/photo-rainforest-buttress-roots.jpg']['author']} ({PHOTO_CREDITS['cp6/photo-rainforest-buttress-roots.jpg']['license']})"),
    ],
    "cp6-6-3-nutrient-cycle": [
        fig("diagram", "notes/assets/cp6/diagram-nutrient-cycle-closed-open.png", "Gersmehl nutrient cycle: closed recycling in intact rainforest vs. open leaky cycle after clearing.", "CP6 Section 6.3 / 6.19"),
    ],
    "cp6-6-5-causes": [
        fig("photo", "notes/assets/cp6/photo-deforestation-oil-palm.jpg", PHOTO_CREDITS["cp6/photo-deforestation-oil-palm.jpg"]["caption"], f"{PHOTO_CREDITS['cp6/photo-deforestation-oil-palm.jpg']['author']} ({PHOTO_CREDITS['cp6/photo-deforestation-oil-palm.jpg']['license']})"),
    ],
    "cp6-6-6-impacts": [
        fig("diagram", "notes/assets/cp6/svg-deforestation-feedback-loop.svg", "How deforestation disrupts local moisture recycling and carbon storage.", "CP6 Core Syllabus"),
    ],
    "cp6-6-9-distribution": [
        fig("map", "notes/assets/cp6/svg-global-rainforest-belt-map.svg", "Major tropical rainforest basins and regional deforestation drivers.", "FAO / CP6 Syllabus"),
        fig("diagram", "notes/assets/cp6/chart-deforestation-by-region.png", "Annual forest loss rate across tropical regions (1990–2025).", "FAO Data"),
    ],
    "cp6-6-17-feedback": [
        fig("diagram", "notes/assets/cp6/svg-deforestation-feedback-loop.svg", "Deforestation → reduced evapotranspiration & carbon sink → hotter, drier droughts → more fires.", "CP6 Section 6.17"),
    ],
    "cp6-update-cases": [
        fig("map", "notes/assets/cp6/map-indonesia-land-use-2026.png", "Indonesia land use and peatland concession zones (Oct 2026).", "ESA WorldCover / CP6 Update"),
        fig("map", "notes/assets/cp6/map-indonesia-active-fires-2026.png", "NASA FIRMS VIIRS active thermal anomalies across Indonesia (Oct 2026).", "NASA FIRMS / CP6 Update"),
    ],
    "cp7-detailed": [
        fig("diagram", "notes/assets/cp7/svg-earth-energy-balance.svg", "Earth's energy budget: shortwave solar inflow, albedo reflection and longwave greenhouse re-emission.", "IPCC AR6 / CP7"),
        fig("diagram", "notes/assets/cp7/svg-hk-climate-action-2050.svg", "Hong Kong Climate Action Plan 2050 decarbonisation pillars and adaptation measures.", "HKSAR EEB"),
    ],
    "cp7-7-1-energy-balance": [
        fig("diagram", "notes/assets/cp7/svg-earth-energy-balance.svg", "First Law of Thermodynamics applied to Earth's climate system and surface energy loss channels.", "IPCC AR6 / CP7 Section 7.1"),
    ],
    "cp7-7-2-greenhouse": [
        fig("diagram", "notes/assets/cp7/svg-earth-energy-balance.svg", "How greenhouse gases absorb outgoing longwave infrared radiation and re-emit part downward.", "IPCC AR6 / CP7 Section 7.2"),
    ],
    "cp7-7-3-evidence": [
        fig("photo", "notes/assets/cp7/photo-glacier-retreat-melt.jpg", PHOTO_CREDITS["cp7/photo-glacier-retreat-melt.jpg"]["caption"], f"{PHOTO_CREDITS['cp7/photo-glacier-retreat-melt.jpg']['author']} ({PHOTO_CREDITS['cp7/photo-glacier-retreat-melt.jpg']['license']})"),
    ],
    "cp7-7-9-physical": [
        fig("diagram", "notes/assets/cp7/svg-ice-albedo-permafrost-feedback.svg", "Positive ice-albedo and permafrost-methane feedback loops accelerating warming.", "IPCC AR6 / CP7"),
        fig("photo", "notes/assets/cp7/photo-coral-bleaching.jpg", PHOTO_CREDITS["cp7/photo-coral-bleaching.jpg"]["caption"], f"{PHOTO_CREDITS['cp7/photo-coral-bleaching.jpg']['author']} ({PHOTO_CREDITS['cp7/photo-coral-bleaching.jpg']['license']})"),
    ],
    "cp7-7-12-uhi": [
        fig("diagram", "notes/assets/cp7/svg-urban-heat-island-profile.svg", "Urban Heat Island cross-section from rural New Territories to dense Kowloon urban core.", "HK Observatory / CP7"),
    ],
    "cp7-7-18-emissions": [
        fig("photo", "notes/assets/cp7/photo-solar-wind-renewables.jpg", PHOTO_CREDITS["cp7/photo-solar-wind-renewables.jpg"]["caption"], f"{PHOTO_CREDITS['cp7/photo-solar-wind-renewables.jpg']['author']} ({PHOTO_CREDITS['cp7/photo-solar-wind-renewables.jpg']['license']})"),
    ],
    "cp7-7-22-hk-trends": [
        fig("diagram", "notes/assets/cp7/svg-urban-heat-island-profile.svg", "How Hong Kong's Urban Heat Island amplifies rising regional temperatures and Hot Nights.", "HK Observatory / CP7"),
    ],
    "cp7-7-23-hk-policy": [
        fig("diagram", "notes/assets/cp7/svg-hk-climate-action-2050.svg", "Hong Kong Climate Action Plan 2050 four decarbonisation pillars + mitigation/adaptation.", "HKSAR Environment and Ecology Bureau"),
    ],
    "ep1-overview": [
        fig("diagram", "notes/assets/ep1/infographic-hk-geology.png", "Hong Kong geological overview: ~85% igneous (granite & tuff), ~15% sedimentary, <1% metamorphic.", "EP1 Teaching Infographic"),
        fig("map", "notes/assets/ep1/map-hk-rock-distribution.png", "Spatial distribution of volcanic, granitic, sedimentary and buried marble rocks across Hong Kong.", "HK CEDD Geological Map"),
    ],
    "ep1-geol-features": [
        fig("map", "notes/assets/ep1/map-hk-rock-distribution.png", "Rock distribution across Hong Kong Island, Kowloon, New Territories and Lantau.", "HK CEDD Geological Map"),
        fig("diagram", "notes/assets/ep1/svg-rock-cycle-hk.svg", "Rock cycle mapped to named Hong Kong geological formations.", "HK CEDD / EP1 Syllabus"),
    ],
    "ep1-2-1-rock-types": [
        fig("diagram", "notes/assets/ep1/svg-rock-cycle-hk.svg", "Igneous, sedimentary and metamorphic transformations in Hong Kong.", "HK CEDD / EP1 Syllabus"),
    ],
    "ep1-2-2-sedimentary": [
        fig("photo", "notes/assets/ep1/photo-hk-tung-ping-chau.jpg", PHOTO_CREDITS["ep1/photo-hk-tung-ping-chau.jpg"]["caption"], f"{PHOTO_CREDITS['ep1/photo-hk-tung-ping-chau.jpg']['author']} ({PHOTO_CREDITS['ep1/photo-hk-tung-ping-chau.jpg']['license']})"),
    ],
    "ep1-2-3-metamorphic": [
        fig("map", "notes/assets/ep1/map-hk-marble-control-zones.png", "Northwest New Territories buried marble belt and Scheduled Area foundation-control zones.", "HK CEDD / GEO"),
        fig("diagram", "notes/assets/ep1/diagram-marble-dissolution-section.png", "Buried marble karst dissolution cavities and deep-piling engineering implications.", "EP1 Teaching Diagram"),
    ],
    "ep1-4-1-weathering": [
        fig("diagram", "notes/assets/ep1/svg-granite-weathering-landslide.svg", "Spheroidal weathering along granite joints and corestone/tor formation.", "HK GEO / EP1 Syllabus"),
    ],
    "ep1-4-3-mass-movement": [
        fig("diagram", "notes/assets/ep1/svg-granite-weathering-landslide.svg", "Rain-induced pore water pressure cutting shear strength along weathered granite slopes.", "HK GEO / EP1 Syllabus"),
        fig("photo", "notes/assets/ep1/photo-hk-slope-soil-nails.jpg", PHOTO_CREDITS["ep1/photo-hk-slope-soil-nails.jpg"]["caption"], f"{PHOTO_CREDITS['ep1/photo-hk-slope-soil-nails.jpg']['author']} ({PHOTO_CREDITS['ep1/photo-hk-slope-soil-nails.jpg']['license']})"),
    ],
    "ep1-5-1-granite": [
        fig("photo", "notes/assets/ep1/photo-hk-lion-rock-granite.jpg", PHOTO_CREDITS["ep1/photo-hk-lion-rock-granite.jpg"]["caption"], f"{PHOTO_CREDITS['ep1/photo-hk-lion-rock-granite.jpg']['author']} ({PHOTO_CREDITS['ep1/photo-hk-lion-rock-granite.jpg']['license']})"),
    ],
    "ep1-5-2-volcanic": [
        fig("photo", "notes/assets/ep1/photo-hk-hexagonal-columns.jpg", PHOTO_CREDITS["ep1/photo-hk-hexagonal-columns.jpg"]["caption"], f"{PHOTO_CREDITS['ep1/photo-hk-hexagonal-columns.jpg']['author']} ({PHOTO_CREDITS['ep1/photo-hk-hexagonal-columns.jpg']['license']})"),
    ],
    "ep1-5-3-geopark": [
        fig("photo", "notes/assets/ep1/photo-hk-hexagonal-columns.jpg", PHOTO_CREDITS["ep1/photo-hk-hexagonal-columns.jpg"]["caption"], f"{PHOTO_CREDITS['ep1/photo-hk-hexagonal-columns.jpg']['author']} ({PHOTO_CREDITS['ep1/photo-hk-hexagonal-columns.jpg']['license']})"),
        fig("photo", "notes/assets/ep1/photo-hk-tung-ping-chau.jpg", PHOTO_CREDITS["ep1/photo-hk-tung-ping-chau.jpg"]["caption"], f"{PHOTO_CREDITS['ep1/photo-hk-tung-ping-chau.jpg']['author']} ({PHOTO_CREDITS['ep1/photo-hk-tung-ping-chau.jpg']['license']})"),
    ],
    "m1-signs-grid": [
        fig("diagram", "notes/assets/maps_gis/svg-grid-ref-contours.svg", "4-figure and 6-figure grid references (eastings before northings) and 1:20,000 scale.", "HKDSE Map Reading M1–M3"),
    ],
    "m3-contours": [
        fig("diagram", "notes/assets/maps_gis/svg-grid-ref-contours.svg", "Contour patterns for spurs, valleys, saddles/cols, concave and convex slopes.", "HKDSE Map Reading M1–M3"),
    ],
    "m5-gis-concepts": [
        fig("diagram", "notes/assets/maps_gis/svg-gis-layers-vector-raster.svg", "GIS spatial overlay stack and Vector (point/line/polygon) vs. Raster (pixel grid) models.", "HKDSE Map & GIS M5–M6"),
    ],
    "m6-gis-hk": [
        fig("diagram", "notes/assets/maps_gis/svg-gis-layers-vector-raster.svg", "GIS layers and Hong Kong Common Spatial Data Infrastructure (CSDI) workflows.", "HKDSE Map & GIS M5–M6"),
        fig("photo", "notes/assets/maps_gis/photo-hk-prd-satellite-nasa.jpg", PHOTO_CREDITS["maps_gis/photo-hk-prd-satellite-nasa.jpg"]["caption"], f"{PHOTO_CREDITS['maps_gis/photo-hk-prd-satellite-nasa.jpg']['author']} ({PHOTO_CREDITS['maps_gis/photo-hk-prd-satellite-nasa.jpg']['license']})"),
    ],
    "fw-2027-framework": [
        fig("diagram", "notes/assets/fieldwork/svg-enquiry-cycle-sampling.svg", "Five-stage geographical enquiry cycle and 2027 Paper 1 Section B fieldwork modules.", "HKEAA 2027 Assessment Framework"),
    ],
    "fw-skills-complete": [
        fig("diagram", "notes/assets/fieldwork/svg-enquiry-cycle-sampling.svg", "Fieldwork enquiry stages and random, systematic and stratified sampling designs.", "HKEAA / FBQ Manual"),
    ],
}

GIS_MAP_LINKS = {
    "cp2-river-fieldtrip-tai-chung-hau": ("cp2-tai-chung-hau", "Open Interactive Tai Chung Hau GIS Map", "Explore exact WGS84 Sites A–C on Esri satellite/topographic basemaps, AWS Terrarium 20 m DEM contours, OpenStreetMap streams, proportional discharge/velocity/bedload lenses & interactive river long profile."),
    "cp5-5-2-sahel": ("sahel", "Open Interactive Sahel GIS Map", "Explore WorldClim rainfall, isohyets (100–1,000 mm), exotic rivers, MODIS vegetation & 8 CP5 Sahel case anchors inside the hub's GIS Maps tab."),
    "cp5-5-3-socal": ("southern-california", "Open Interactive Southern California GIS Map", "Explore Terrarium relief (<0 m Imperial Trough), rain shadow, SWP/CVP/All-American aqueducts & W–E cross-sections inside the hub's GIS Maps tab."),
    "cp5-detailed": ("sahel", "Launch CP5 Interactive GIS Maps (Sahel & S. California)", "Compare Sahel rainfall/vegetation belts and Southern California water-transfer canals interactively."),
}

# Build lookup from note filename stem / title to note_id for wikilink cross-references
FILENAME_TO_ID = {}
for m in MODULES:
    for nid, rel_path, display_title in m["files"]:
        stem = Path(rel_path).stem
        FILENAME_TO_ID[stem.lower()] = (nid, display_title)
        FILENAME_TO_ID[display_title.lower()] = (nid, display_title)

# Links that must be stripped (past-paper questions, teacher-only files, raw tests)
STRIP_WIKILINK_RE = re.compile(
    r"^(19\d{2}|20\d{2})\b|MC examples|Predicted Grade|Answer Key|Question Bank|sa_document|Setting DSE|index\.md|F3_Geography|MC insertion",
    re.IGNORECASE,
)


def strip_frontmatter(text):
    if text.startswith("---\n"):
        end = text.find("\n---\n", 4)
        if end != -1:
            return text[end + 5:]
    return text


def format_inline(text, inline_figs):
    # Escape HTML first, then restore controlled tags
    # Extract ![[...]] embeds first
    def repl_embed(m):
        raw = m.group(1).split("|")[0].strip()
        if raw in INLINE_EMBED_MAP:
            kind, src, cap, credit = INLINE_EMBED_MAP[raw]
            inline_figs.append(fig(kind, src, cap, credit))
            return f"__FIG_PLACEHOLDER_{len(inline_figs) - 1}__"
        return ""

    text = re.sub(r"!\[\[([^\]]+)\]\]", repl_embed, text)

    # Extract [[wikilinks]]
    wikis = []

    def repl_wiki(m):
        inner = m.group(1)
        if "|" in inner:
            target, label = inner.split("|", 1)
        else:
            target, label = inner, inner
        target_clean = target.strip().replace(".md", "")
        label_clean = label.strip()
        if STRIP_WIKILINK_RE.search(target_clean):
            return ""
        hit = FILENAME_TO_ID.get(target_clean.lower())
        if hit:
            nid, _ = hit
            tok = f"__WIKI_{len(wikis)}__"
            wikis.append(f'<a class="note-xref" href="#notes/{escape(nid)}" data-note-id="{escape(nid)}">{escape(label_clean)}</a>')
            return tok
        return label_clean

    text = re.sub(r"\[\[([^\]]+)\]\]", repl_wiki, text)

    # Markdown links [label](url)
    md_links = []

    def repl_md_link(m):
        lbl, url = m.group(1), m.group(2)
        if not url.startswith(("http://", "https://")):
            return lbl
        tok = f"__MDLINK_{len(md_links)}__"
        md_links.append(f'<a href="{escape(url)}" target="_blank" rel="noopener">{escape(lbl)} &nearr;</a>')
        return tok

    text = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", repl_md_link, text)

    # Now escape remaining HTML safely
    s = escape(text)

    # Restore tokens
    for i, html_link in enumerate(wikis):
        s = s.replace(f"__WIKI_{i}__", html_link)
    for i, html_link in enumerate(md_links):
        s = s.replace(f"__MDLINK_{i}__", html_link)

    # Bare URLs
    s = re.sub(
        r"(?<![\"'>])(https?://[^\s<]+)",
        lambda m: f'<a href="{m.group(1)}" target="_blank" rel="noopener">{m.group(1)} &nearr;</a>',
        s,
    )

    # Highlights ==text==
    s = re.sub(r"==([^=\n]+)==", r"<mark>\1</mark>", s)
    # Inline code
    s = re.sub(r"`([^`\n]+)`", r"<code>\1</code>", s)
    # Bold & Italic
    s = re.sub(r"\*\*([^\*\n]+)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"(?<!\*)\*([^\*\n]+)\*(?!\*)", r"<em>\1</em>", s)
    return s


def is_table_sep(line):
    stripped = line.strip()
    if "|" not in stripped:
        return False
    cells = [c.strip() for c in stripped.strip("|").split("|")]
    return bool(cells) and all(re.match(r"^:?-{2,}:?$", c) for c in cells if c != "")


def parse_table(lines, start_idx, inline_figs):
    header_line = lines[start_idx].strip()
    headers = [c.strip() for c in header_line.strip("|").split("|")]
    idx = start_idx + 2  # skip separator
    rows = []
    while idx < len(lines) and "|" in lines[idx] and lines[idx].strip().startswith("|"):
        row_cells = [c.strip() for c in lines[idx].strip().strip("|").split("|")]
        while len(row_cells) < len(headers):
            row_cells.append("")
        rows.append(row_cells[: len(headers)])
        idx += 1

    th_html = "".join(f"<th>{format_inline(h, inline_figs)}</th>" for h in headers)
    tr_html = "".join(
        "<tr>" + "".join(f"<td>{format_inline(c, inline_figs)}</td>" for c in r) + "</tr>"
        for r in rows
    )
    html = f'<div class="note-table-wrap"><table class="note-table"><thead><tr>{th_html}</tr></thead><tbody>{tr_html}</tbody></table></div>'
    return html, idx


def render_markdown(md_text, inline_figs):
    body = strip_frontmatter(md_text)
    # Normalise non-breaking spaces used before bullet glyphs
    body = body.replace("\u00a0", " ")
    lines = body.splitlines()
    out = []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Strip standalone Obsidian hashtag lines like #platemovement
        if re.match(r"^#[A-Za-z][A-Za-z0-9_-]*(?:\s+#[A-Za-z0-9_-]+)*$", stripped):
            i += 1
            continue

        # Strip standalone horizontal/unicode rule
        if re.match(r"^([-*_])\1{2,}$", stripped) or re.match(r"^[─━]{3,}$", stripped):
            out.append("<hr />")
            i += 1
            continue

        # Drop raw Drawing Example / empty video-only boilerplate lines pointing nowhere
        if stripped.startswith("Drawing Example:") and i + 1 < n and "brightcove.net" in lines[i + 1]:
            i += 2
            continue

        # Standalone ![[embed]] line
        if re.match(r"^!\[\[[^\]]+\]\]$", stripped):
            res = format_inline(stripped, inline_figs)
            m = re.match(r"__FIG_PLACEHOLDER_(\d+)__", res.strip())
            if m:
                f = inline_figs[int(m.group(1))]
                out.append(render_figure_html(f))
            i += 1
            continue

        # Headings
        hm = re.match(r"^(#{1,6})\s*(.+)$", stripped)
        if hm:
            lvl = len(hm.group(1))
            htxt = hm.group(2).strip()
            # Skip past-paper index subheadings and their bare question-ref lines
            if re.match(r"^past\s*papers?$", htxt, re.IGNORECASE):
                i += 1
                while i < n and not re.match(r"^#{1,6}\s*", lines[i].strip()):
                    i += 1
                continue
            # Skip duplicate top H1 if first element (page header already shows title)
            if lvl == 1 and not out:
                i += 1
                continue
            tag = f"h{min(lvl + 1, 4)}" if lvl == 1 else f"h{min(lvl, 4)}"
            out.append(f"<{tag}>{format_inline(htxt, inline_figs)}</{tag}>")
            i += 1
            continue

        # Obsidian Callout or Blockquote (> ...)
        if stripped.startswith(">"):
            quote_lines = []
            while i < n and lines[i].strip().startswith(">"):
                q = re.sub(r"^>\s?", "", lines[i].lstrip())
                quote_lines.append(q)
                i += 1
            if quote_lines:
                cm = re.match(r"^\[!(\w+)\]\s*(.*)$", quote_lines[0].strip())
                if cm:
                    ctype = cm.group(1).lower()
                    ctitle = cm.group(2).strip() or ctype.capitalize()
                    inner_md = "\n".join(quote_lines[1:])
                    inner_html = render_markdown(inner_md, inline_figs) if inner_md.strip() else ""
                    out.append(
                        f'<div class="note-callout note-callout-{escape(ctype)}">'
                        f'<div class="note-callout-title">{format_inline(ctitle, inline_figs)}</div>'
                        f'<div class="note-callout-body">{inner_html}</div>'
                        f"</div>"
                    )
                else:
                    inner_html = render_markdown("\n".join(quote_lines), inline_figs)
                    out.append(f'<blockquote class="note-quote">{inner_html}</blockquote>')
            continue

        # Markdown Table
        if "|" in stripped and i + 1 < n and is_table_sep(lines[i + 1]):
            tbl_html, next_i = parse_table(lines, i, inline_figs)
            out.append(tbl_html)
            i = next_i
            continue

        # Unordered list (- , * , • )
        if re.match(r"^\s*([-*•])\s+", line):
            items = []
            while i < n and re.match(r"^\s*([-*•])\s+", lines[i]):
                item_txt = re.sub(r"^\s*([-*•])\s+", "", lines[i]).strip()
                # Check checkbox
                item_txt = re.sub(r"^\[ \]\s*", "☐ ", item_txt)
                item_txt = re.sub(r"^\[x\]\s*", "☑ ", item_txt, flags=re.IGNORECASE)
                # Strip empty wikilink-only bullets
                rendered = format_inline(item_txt, inline_figs).strip()
                if rendered:
                    items.append(f"<li>{rendered}</li>")
                i += 1
            if items:
                out.append("<ul>" + "".join(items) + "</ul>")
            continue

        # Ordered list (1. )
        if re.match(r"^\s*\d+\.\s+", line):
            items = []
            while i < n:
                cur = lines[i]
                if re.match(r"^\s*\d+\.\s+", cur):
                    item_txt = re.sub(r"^\s*\d+\.\s+", "", cur).strip()
                    sub_bullets = []
                    i += 1
                    # Consume indented sub-bullets or bullet lines belonging to this numbered item
                    while i < n and (re.match(r"^\s{2,}([-*•])\s+", lines[i]) or re.match(r"^\s*•\s+", lines[i])):
                        sub_txt = re.sub(r"^\s*[-*•]\s+", "", lines[i]).strip()
                        rsub = format_inline(sub_txt, inline_figs).strip()
                        if rsub:
                            sub_bullets.append(f"<li>{rsub}</li>")
                        i += 1
                    rendered = format_inline(item_txt, inline_figs).strip()
                    sub_html = f"<ul>{''.join(sub_bullets)}</ul>" if sub_bullets else ""
                    if rendered or sub_html:
                        items.append(f"<li>{rendered}{sub_html}</li>")
                elif not cur.strip():
                    # Look ahead: if next non-empty line is next numbered item, continue list
                    j = i + 1
                    while j < n and not lines[j].strip():
                        j += 1
                    if j < n and (re.match(r"^\s*\d+\.\s+", lines[j]) or re.match(r"^\s*[•]\s+", lines[j])):
                        i += 1
                        continue
                    break
                elif re.match(r"^\s*•\s+", cur) and items:
                    sub_txt = re.sub(r"^\s*•\s+", "", cur).strip()
                    rsub = format_inline(sub_txt, inline_figs).strip()
                    if rsub:
                        items[-1] = items[-1][:-5] + f"<ul><li>{rsub}</li></ul></li>"
                    i += 1
                else:
                    break
            if items:
                out.append("<ol>" + "".join(items) + "</ol>")
            continue

        # Paragraph
        para_lines = []
        while i < n:
            cur = lines[i]
            cs = cur.strip()
            if para_lines and (
                not cs
                or cs.startswith(("#", ">"))
                or re.match(r"^([-*_])\1{2,}$", cs)
                or re.match(r"^\s*([-*•]|\d+\.)\s+", cur)
                or ("|" in cs and i + 1 < n and is_table_sep(lines[i + 1]))
                or re.match(r"^!\[\[[^\]]+\]\]$", cs)
            ):
                break
            para_lines.append(cs)
            i += 1
        joined = " ".join(para_lines)
        rendered = format_inline(joined, inline_figs).strip()
        # Replace any inline figure placeholder inside paragraph
        rendered = re.sub(
            r"__FIG_PLACEHOLDER_(\d+)__",
            lambda m: render_figure_html(inline_figs[int(m.group(1))]),
            rendered,
        )
        if rendered:
            out.append(f"<p>{rendered}</p>")

    return "\n".join(out)


def render_figure_html(f):
    kind_label = {"diagram": "Diagram", "map": "Map", "photo": "Photo"}.get(f["kind"], "Figure")
    src = escape(f["src"])
    cap = escape(f["caption"])
    credit = escape(f.get("credit", ""))
    return (
        f'<figure class="note-figure" data-fig-kind="{escape(f["kind"])}">'
        f'<img src="{src}" alt="{cap}" loading="lazy" class="note-zoom-img" data-caption="{cap}" data-credit="{credit}" data-kind="{escape(kind_label)}" />'
        f'<figcaption><span class="fig-badge fig-badge-{escape(f["kind"])}">{escape(kind_label)}</span> {cap}'
        + (f' <span class="fig-credit">({credit})</span>' if credit else "")
        + "</figcaption></figure>"
    )


def strip_html_tags(html):
    txt = re.sub(r"<[^>]+>", " ", html)
    return " ".join(txt.split())


def main():
    NOTES_DIR.mkdir(parents=True, exist_ok=True)
    MODULES_DIR.mkdir(parents=True, exist_ok=True)

    index_modules = []
    total_notes = 0
    total_figures = 0
    readme_lines = [
        "# HKDSE Geography — Illustrated Study Notes",
        "",
        "Student-facing revision notes remade from the `MakGeography/DSE Geography` Obsidian vault with diagrams, thematic maps, and verified Creative Commons / Public Domain photographs.",
        "",
        "## Modules Included",
        "",
    ]

    for mod in MODULES:
        mod_notes = []
        index_notes = []
        mod_fig_count = 0

        for nid, rel_path, title in mod["files"]:
            src_file = VAULT / rel_path
            if not src_file.exists():
                raise FileNotFoundError(f"Missing vault note: {src_file}")

            raw_md = src_file.read_text(encoding="utf-8")
            inline_figs = []
            html = render_markdown(raw_md, inline_figs)

            # Deduplicate gallery figures against inline figures already embedded
            seen_srcs = {f["src"] for f in inline_figs}
            gallery = []
            for gf in NOTE_GALLERIES.get(nid, []):
                if gf["src"] not in seen_srcs:
                    gallery.append(gf)
                    seen_srcs.add(gf["src"])

            all_figs = inline_figs + gallery
            counts = {
                "diagram": sum(1 for x in all_figs if x["kind"] == "diagram"),
                "map": sum(1 for x in all_figs if x["kind"] == "map"),
                "photo": sum(1 for x in all_figs if x["kind"] == "photo"),
            }
            mod_fig_count += len(all_figs)
            total_figures += len(all_figs)

            plain = strip_html_tags(html)
            snippet = plain[:180] + ("..." if len(plain) > 180 else "")

            gis_info = GIS_MAP_LINKS.get(nid)
            note_full = {
                "id": nid,
                "module": mod["code"],
                "title": title,
                "html": html,
                "gallery": gallery,
                "counts": counts,
                "gisMap": {"id": gis_info[0], "label": gis_info[1], "desc": gis_info[2]} if gis_info else None,
            }
            mod_notes.append(note_full)
            index_notes.append({
                "id": nid,
                "module": mod["code"],
                "title": title,
                "counts": counts,
                "snippet": snippet,
                "search": (title + " " + plain[:2400]).lower(),
            })
            total_notes += 1

        mod_file = MODULES_DIR / f"{mod['code'].lower()}.json"
        mod_file.write_text(
            json.dumps({"code": mod["code"], "name": mod["name"], "notes": mod_notes}, ensure_ascii=False),
            encoding="utf-8",
        )
        index_modules.append({
            "code": mod["code"],
            "name": mod["name"],
            "short": mod["short"],
            "color": mod["color"],
            "desc": mod["desc"],
            "noteCount": len(index_notes),
            "figureCount": mod_fig_count,
            "notes": index_notes,
        })
        readme_lines.append(f"- **{mod['code']} — {mod['name']}**: {len(index_notes)} notes, {mod_fig_count} visual figures (`notes/modules/{mod['code'].lower()}.json`)")

    index_payload = {
        "totalNotes": total_notes,
        "totalFigures": total_figures,
        "modules": index_modules,
    }
    (NOTES_DIR / "index.json").write_text(json.dumps(index_payload, ensure_ascii=False), encoding="utf-8")

    readme_lines.extend([
        "",
        f"**Total:** {total_notes} study notes across {len(MODULES)} modules, illustrated with {total_figures} diagrams, maps, and real-world photographs.",
        "",
        "## Photograph Credits (Wikimedia Commons / NASA Public Domain)",
        "",
        "| File | Source & Author | License |",
        "|---|---|---|",
    ])
    for key in sorted(PHOTO_CREDITS):
        c = PHOTO_CREDITS[key]
        readme_lines.append(f"| `{c['path']}` | [{c['commons_title']}]({c['source_url']}) — {c['author']} | {c['license']} |")

    (NOTES_DIR / "README.md").write_text("\n".join(readme_lines) + "\n", encoding="utf-8")
    print(f"Built {total_notes} notes across {len(MODULES)} modules with {total_figures} total figure placements.")


if __name__ == "__main__":
    main()
