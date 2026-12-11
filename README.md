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
- Scouts **HK Government & Technical Sources** (`info.gov.hk`, CEDD, DSD, PlanD, URA, HKO) for `CP2, CP4, CP7` and **Global Hazard / Sustainability / Solutions Feeds** (USGS, Smithsonian GVP, Mongabay, Carbon Brief, Green Steel & Sustainable Farming) for `CP1, CP3, CP5, CP6, CP7`.
- Publishes live to the website's **Issue Scanner** tab (`issues.json`) and exports an Obsidian-ready **Weekly Teacher Digest** at `digests/LATEST_WEEKLY_DIGEST.md`.
- **Optional Gemini AI Exam Angles:** Add a repository secret named `GEMINI_API_KEY` under **Settings → Secrets and variables → Actions** to automatically generate 2-part DBQ hooks and 6-lens Merits/Limits/Conditions snapshots for the top 5 daily cases (falls back gracefully to zero-cost deterministic HKDSE exam angles if unset).
