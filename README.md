# F6 HKDSE Geography — CP1–CP7 Interactive Revision Hub

Online active-recall revision web app for **Po Leung Kuk Ngan Po Ling College** F6 HKDSE Geography students, combining both Compulsory Part 1–7 booklets:

- **Booklet 1: Core Concepts & Processes (DBQ Parts a–b Foundation)**
- **Booklet 2: Evaluation of Measures (DBQ Part c & Essays)**

## Live Features
- **112 Interactive 3D-Flip Flashcards** (56 Core Concepts + 56 Evaluation of Measures) with self-rating mastery tracking (`localStorage`) & keyboard shortcuts (`Space`, `←`, `→`, `1`/`2`/`3`)
- **14 Master Reference Matrices** (CP1–CP7 Concepts & Evaluation) responsive on phones, iPads & laptops
- **48 Compare & Distinguish Flip Cards** (digital Fold-and-Test sheets)
- **32 Data, Diagram & Scenario Drills** with built-in scratchpads & instant model answers
- **28 Spot-the-Exam-Trap Surgery Drills**
- **12 Weak-to-Top-Band Answer Upgrade Labs**
- **8 Timed Exam Workouts** (7-min DBQ a–b & 8-min DBQ c / Essay) with live countdown timers & self-marking checklists
- **Global Search, CP1–CP7 Filter Rail & Light/Dark Reading Mode**

## Live Site & Video Guide
- **Interactive Revision Hub:** https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/
- **Student Video Guide (2m 18s 1080p MP4):** Click **▶ Study Guide** inside the website header, or stream directly at https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/media/study-guide.mp4

## Automated Daily HKDSE Issue Scanner
- Runs automatically every morning at **07:30 HKT** via GitHub Actions (`.github/workflows/daily-issue-scanner.yml`) and can also be triggered manually under **Actions → Daily HKDSE Geography Issue Scanner → Run workflow**.
- Scouts **HK Local & Technical Sources** (`info.gov.hk`, CEDD, DSD, PlanD, URA, HKO) and **Global Hazard / Industrial / Sustainability Feeds** (USGS, Smithsonian GVP, Mongabay, Carbon Brief, Iron & Steel, IT Industry & Sustainable Farming):
  - **CP2 is strictly Hong Kong local cases only** and split into **River** (DSD flood resilience, drainage tunnels, underground storage tanks, river revitalisation) and **Coast** (CEDD shoreline management, eco-shorelines, storm surges, seawalls & Tai O / Tseung Kwan O cases).
  - **CP3 is split into Iron & Steel** (green steel, coastal steel ports, EAF decarbonisation, Baowu) and **IT Industry** (Silicon Valley, San Tin Technopole, semiconductor/R&D hubs & decentralisation).
- Publishes live to the website's **Issue Scanner** tab (`issues.json`) with sub-topic filter pills and exports an Obsidian-ready **Weekly Teacher Digest** at `digests/LATEST_WEEKLY_DIGEST.md`.
- **Optional Gemini AI Exam Angles:** Add a repository secret named `GEMINI_API_KEY` under **Settings → Secrets and variables → Actions** to automatically generate 2-part DBQ hooks and 6-lens Merits/Limits/Conditions snapshots for the top 5 daily cases (falls back gracefully to zero-cost deterministic HKDSE exam angles if unset).

## Access Control (Passcode Gate)
- Revision data is stored in AES-256-GCM encrypted form (`data.enc.json`) and unlocked client-side via Web Crypto (`gate.js`).
- Once unlocked, a student's browser remains signed in permanently until they click **Sign Out** (or until you rotate the passcode, which changes the cryptographic salt and automatically prompts everyone for the new passcode without clearing their study progress).
- To change the class passcode:
  ```bash
  node scripts/encrypt_data.mjs rotate "<old_passcode>" "<new_passcode>"
  ```
  Then commit and push the updated `data.enc.json`.
