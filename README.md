# F6 HKDSE Geography — CP1–CP7 & EP1–EP2 Interactive Revision Hub

Online active-recall revision web app for **Po Leung Kuk Ngan Po Ling College** F6 HKDSE Geography students, combining **Paper 1 (CP1–CP7)** printed booklets with **Paper 2 Electives (EP1 Dynamic Earth & EP2 Weather & Climate)**:

- **Booklet 1: Core Concepts & Processes (DBQ Parts a–b Foundation)**
- **Booklet 2: Evaluation of Measures (DBQ Part c & Essays)**

## Live Features
- **144 Interactive 3D-Flip Flashcards** (16 per topic across CP1–7, EP1 & EP2: 72 Core Concepts + 72 Evaluation of Measures) with self-rating mastery tracking (`localStorage`) & keyboard shortcuts (`Space`, `←`, `→`, `1`/`2`/`3`)
- **68 HKDSE Photo Identification Cards** (`CP1–CP7`, `EP1`, `EP2`) in Study Grid & Blind Quiz Drill modes with visual clues, exam traps & lightbox zoom
- **18 Master Reference Matrices** (CP1–CP7, EP1 & EP2 Concepts & Evaluation) responsive on phones, iPads & laptops
- **64 Compare & Distinguish Flip Cards** (digital Fold-and-Test sheets across CP1–CP7 & EP1–EP2)
- **44 Data, Diagram & Scenario Drills** with built-in scratchpads & instant model answers
- **40 Spot-the-Exam-Trap Surgery Drills**
- **20 Weak-to-Top-Band Answer Upgrade Labs**
- **12 Timed Exam Workouts** (7-min DBQ a–b & 8-min DBQ c / Essay) with live countdown timers & self-marking checklists
- **132 Illustrated Study Notes & 335 Visuals**, **5 Interactive Leaflet GIS Maps**, **70-Case Daily Issue Scanner**, **1,018-Question MC Drilling Bank**, **CP7 DBQ Data Lab (2012PP–2026)**, Global Search, 9-Topic Filter Rail & Light/Dark Reading Mode

## Live Site & Video Guide
- **Interactive Revision Hub:** https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/
- **Student Video Guide (3m 10s 1080p MP4):** Click **▶ Study Guide** inside the website header, or stream directly at https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/media/study-guide.mp4

## DBQ Data Lab (CP7 Past-Paper Stimulus & Data-Handling Corpus)
Accessible directly via the **DBQ Data Lab** tab (`#dbq`) inside the Revision Hub:
- **Cropped Data Gallery (`9` Papers · `25` HKEAA Stimuli):** High-clarity WebP crops of every figure, table, polar map, thematic map, photograph, and cross-section from all 9 CP7 Paper 1 DBQs (**2012 Practice Paper through 2026**), paired with verbatim sub-parts, mark allocations, lightboxes, and examiner-report traps.
- **How HKEAA Brings Data & Tests Data Handling:** Interactive Stimulus Presentation Taxonomy (6 modalities, 4-rung narrative ladder, signature design moves) and 6-category Cognitive Data-Handling Taxonomy mapping all **44 sub-parts / 162 marks** (`88.9%` higher-order synthesis, inference, diagram construction & evaluation vs `11.1%` literal extraction).
- **Printable A4 PDF Notes Guide (`dbq/CP7_DBQ_Data_Lab_Guide.pdf`):** 23-page self-contained booklet combining the Stimulus & Cognitive Taxonomies, 44-sub-part Master Matrix, and all 9 annotated 2-page Paper Dossiers with crisp cropped figures/tables (downloadable directly inside **DBQ Data Lab** & **Study Notes → CP7**, or at https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/dbq/CP7_DBQ_Data_Lab_Guide.pdf).
- Rebuilt reproducibly via `scripts/build_cp7_dbq_lab.py` into `dbq/dbq-lab.json` + `dbq/assets/cp7/*.webp`, and exported to PDF via `scripts/build_cp7_dbq_pdf.py`.

## Automated Daily HKDSE Issue Scanner
- Runs automatically every morning at **07:30 HKT** via GitHub Actions (`.github/workflows/daily-issue-scanner.yml`) and can also be triggered manually under **Actions → Daily HKDSE Geography Issue Scanner → Run workflow**.
- Scouts **HK Local & Technical Sources** (`info.gov.hk`, CEDD, DSD, PlanD, URA, HKO) and **Global Hazard / Industrial / Sustainability Feeds** (USGS, Smithsonian GVP, Mongabay, Carbon Brief, Iron & Steel, IT Industry & Sustainable Farming):
  - **CP2 is strictly Hong Kong local cases only** and split into **River** (DSD flood resilience, drainage tunnels, underground storage tanks, river revitalisation) and **Coast** (CEDD shoreline management, eco-shorelines, storm surges, seawalls & Tai O / Tseung Kwan O cases).
  - **CP3 is split into Iron & Steel** (green steel, coastal steel ports, EAF decarbonisation, Baowu) and **IT Industry** (Silicon Valley, San Tin Technopole, semiconductor/R&D hubs & decentralisation).
- Publishes live to the website's **Issue Scanner** tab (`issues.json`) with sub-topic filter pills and exports an Obsidian-ready **Weekly Teacher Digest** at `digests/LATEST_WEEKLY_DIGEST.md`.
- **Optional Gemini AI Exam Angles:** Add a repository secret named `GEMINI_API_KEY` under **Settings → Secrets and variables → Actions** to automatically generate 2-part DBQ hooks and 6-lens Merits/Limits/Conditions snapshots for the top 5 daily cases (falls back gracefully to zero-cost deterministic HKDSE exam angles if unset).

## CP5 Interactive GIS Maps (Sahel & Southern California)
Accessible directly via the **GIS Maps** tab inside the Revision Hub or standalone:
- **Sahel Multi-Layer Map** (`maps/sahel/`): Single interactive Leaflet map combining WorldClim v2.1 annual rainfall & isohyets (`100–1,000 mm`), Natural Earth 1:10m major rivers & lakes, NASA MODIS IGBP (2022) natural vegetation zones & cropland mosaic, seasonal nomadic herder transhumance routes (wet-season northward vs. dry-season southward corridors), country borders, 8 HKDSE CP5 case anchors (Senegal Peanut Basin, Office du Niger, Yatenga *zaï* & stone bunds, Maradi FMNR, Kano, Lake Chad, Gezira), a live cursor probe, and a synced North–South rainfall/land-cover transect (`6°N → 23°N`).
- **Southern California Farming Systems Map** (`maps/southern-california/`): Interactive GIS map demonstrating how rainfall (WorldClim 2.5 arc-min), mountain relief & below-sea-level Imperial Trough (AWS Terrarium DEM), and human water-transfer projects (SWP California Aqueduct, CVP Friant-Kern & Delta-Mendota Canals, All-American & Coachella Canals, Colorado River Aqueduct, LA & San Diego Aqueducts) shape cultivated cropland (USDA NASS CDL 2025) and 5 distinct farming systems, paired with toggleable West–East cross-sections (`32.85°N Imperial Valley` and `35.55°N San Joaquin–Sierra–Mojave`).
- Rebuilt reproducibly via `scripts/build_cp5_maps.py`.

## CP7 Interactive 5-Sphere GIS Maps (Global & Hong Kong)
Accessible via the **GIS Maps** tab (or `CP7 · Climate` filter) inside the Revision Hub or standalone:
- **Global Climate Change Impacts: 4 Spheres + Human** (`maps/cp7-impacts/`): Interactive multi-layer GIS map tracing causal cascades across Atmospheric (NASA GISTEMP v4 warming anomaly), Hydrological (NSIDC Sep 1979 vs. Sep 2025 Arctic sea-ice retreat & Natural Earth land ice sheets/glaciers), Lithological (IPA/NSIDC Northern Hemisphere permafrost zones), Biological (UNEP-WCMC coral reef bleaching zones), and Human (OWID per-capita & cumulative CO₂ emissions + 10 regional 5-sphere cases), paired with **Student Discovery Mode** (6 missions) and a synced Latitude Profile / 1880–2025 Trend chart.
- **Hong Kong Local 5-Sphere Climate Impacts** (`maps/cp7-hong-kong/`): Local-scale Hong Kong GIS map integrating 8 HKO urban vs. rural monitoring stations, LandsD `<5 m` storm-surge lowlands & 267 DSD flood sites (`37` storm-surge vs. `230` flash-flood), CEDD/LandsD `200 m` landslide susceptibility surface & extreme-rain slope cases, Hoi Ha Wan & Mai Po ecology sites, adaptation / Climate Action Plan 2050 sites, **Student Discovery Mode** (5 missions), and the HKO urban vs. rural warming rate comparison chart (CP7 Drill #16).
- Rebuilt reproducibly via `scripts/build_cp7_maps.py`.

## CP2 Interactive River Fieldwork GIS Map (Tai Chung Hau, Sai Kung)
Accessible via the **GIS Maps** tab (or `CP2 · Rivers & Coasts` filter), directly from the `CP2` River Fieldwork Study Note, or standalone at `maps/cp2-tai-chung-hau/`:
- Plots exact **WGS84 GPS locations** for **Sites A–C** (plus unmeasured estuarine **Site D** and the **Pak Kong confluence**) over **Esri World Imagery**, **Esri World Topo**, **OpenStreetMap**, and **Light/Dark GIS Canvas** basemaps.
- Integrates live **OpenStreetMap waterways & roads**, **AWS Terrarium z15 DEM** shaded relief and **20 m elevation contours**, thematic data lenses (Discharge, Velocity, Bedload Size & Roundness, Water Quality), a live cursor elevation/slope/distance readout, and a clickable **Longitudinal River Profile**.
- Rebuilt reproducibly via `scripts/build_cp2_tai_chung_hau_map.py`.

## Access Control (Passcode Gate)
- Revision data (`data.enc.json`) and the MC question bank (`mc/mc.enc.json`) are AES-256-GCM encrypted and unlocked client-side via Web Crypto (`gate.js` and `maps/map-gate.js`).
- Once unlocked, a student's browser remains signed in permanently until they click **Sign Out** (or until you rotate the passcode, which rotates the shared cryptographic salt for both `data.enc.json` and `mc/mc.enc.json` and automatically prompts everyone for the new passcode without clearing their study progress).
- To change the class passcode:
  ```bash
  node scripts/encrypt_data.mjs rotate "<old_passcode>" "<new_passcode>"
  ```
  Then commit and push the updated `data.enc.json` and `mc/mc.enc.json`.

## Illustrated Study Notes (CP1–CP7, EP1, EP2, Map & GIS, Fieldwork)
Accessible directly via the **Study Notes** tab inside the Revision Hub or browsed in Markdown at `notes/README.md`:
- **Full Student Note Coverage:** Remade from the `DSE Geography` vault across **CP1–CP7**, **EP1 Dynamic Earth (Hong Kong)**, **EP2 Weather & Climate**, **Map & GIS (M1–M6)**, and **Fieldwork & 2027 Framework** (excluding all tests, mark schemes, and teacher-only keys), including the **Tai Chung Hau, Sai Kung River Fieldwork Record (12 Dec 2026)** under `CP2`.
- **Diagrams, Maps & Field Photographs:** Pairs curated syllabus diagrams and regional/local case maps with custom facts-only SVG diagrams (`scripts/generate_notes_svgs.py`) and verified CC-licensed / Public Domain photographs (`notes/assets/photo_credits.json`), all zoomable in an interactive lightbox.
- **Interactive Cross-Links & Map Jumps:** Includes clickable cross-note links, read-progress tracking, print-friendly formatting, global search filtering, and one-click links from CP5 Sahel & Southern California notes straight into the interactive Leaflet GIS maps.
- Rebuilt via `scripts/build_study_notes.py` into `notes/index.json` and `notes/modules/*.json`.

## MC Drilling Question Bank (`1,018` Questions)
Accessible directly via the **MC Drilling** tab inside the Revision Hub:
- **Complete Migrated Bank:** **767 official HKEAA exam questions** (2005–2026 Paper 1, with original HKEAA diagrams, graphic options, candidate percentage breakdowns where available, and linked map extract PDFs for `MAP` items) plus **251 curriculum practice questions** with explanations.
- **Topic & Source Filtering:** Filter by `CP1`–`CP7`, `EP1`, or `MAP`, switch between All / Official HKEAA / Practice, and drill in **1-by-1 Focus** mode or **Show All** list mode.
- **Weak-Topic Targeting & Mistake Report:** Tracks attempted count, accuracy, and per-sub-topic error rates locally in `localStorage` so students can drill weak sub-topics or inspect their Mistake Report at any time.
