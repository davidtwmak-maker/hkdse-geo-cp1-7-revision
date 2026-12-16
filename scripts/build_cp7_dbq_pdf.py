#!/usr/bin/env python3
"""
Build script for HKDSE Geography Revision Hub — CP7 DBQ Data Lab Printable PDF.

Reads dbq/dbq-lab.json and dbq/assets/cp7/*.webp cleanly from the repository,
optimizes embedded figures onto crisp white RGB JPEG streams (4:4:4 subsampling
for line graphs, tables, maps & diagrams; standard 85q JPEG for photos) so file
size stays compact (<10 MB) with razor-sharp axes and cells, and exports an A4
printable PDF via headless Chromium (Playwright) to:
    dbq/CP7_DBQ_Data_Lab_Guide.pdf
"""

from __future__ import annotations

import base64
import html
import io
import json
import re
from pathlib import Path
from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent.parent
DBQ_JSON = ROOT / "dbq" / "dbq-lab.json"
OUT_PDF = ROOT / "dbq" / "CP7_DBQ_Data_Lab_Guide.pdf"

# Per-paper layout profiles tuned for A4 portrait (210mm x 297mm, usable height ~272mm)
# Layout modes:
#   "stack"        : stack all Page A stimuli full-width vertically
#   "top2_bottom1" : 2-column top row (first 2 Page A stimuli), full-width 3rd below
#   "top2_stack2"  : 2-column top row (stims 0 & 3 for 2021), then full-width stim 1, stim 2
PAPER_LAYOUTS = {
    "2012PP-Q4": {
        "mode": "stack",
        "heights": {"2012PP_Q4_Fig4a": 92, "2012PP_Q4_Fig4b": 92},
        "page_b_stim": None,
        "compact_b": False,
    },
    "2012-Q4": {
        "mode": "top2_bottom1",
        "heights": {"2012_Q4_Fig4a": 62, "2012_Q4_Fig4b": 62, "2012_Q4_Fig4c": 106},
        "page_b_stim": None,
        "compact_b": False,
    },
    "2015-Q4": {
        "mode": "stack",
        "heights": {"2015_Q4_Fig4a": 112, "2015_Q4_Fig4b": 84},
        "page_b_stim": None,
        "compact_b": False,
    },
    "2017-Q4": {
        "mode": "stack",
        "heights": {"2017_Q4_Fig4a": 62, "2017_Q4_Table4b": 58, "2017_Q4_Table4c": 62},
        "page_b_stim": None,
        "compact_b": False,
    },
    "2019-Q5": {
        "mode": "stack",
        "heights": {"2019_Q5_Table5a": 54, "2019_Q5_Fig5b": 144},
        "page_b_stim": None,
        "compact_b": False,
    },
    "2021-Q5": {
        "mode": "top2_stack2",
        "top_pair": ["2021_Q5_Fig5a", "2021_Q5_Fig5d"],
        "stack_order": ["2021_Q5_Table5b", "2021_Q5_Fig5c"],
        "heights": {
            "2021_Q5_Fig5a": 55,
            "2021_Q5_Fig5d": 55,
            "2021_Q5_Table5b": 56,
            "2021_Q5_Fig5c": 73,
        },
        "page_b_stim": None,
        "compact_b": False,
    },
    "2022-Q5": {
        "mode": "stack",
        "heights": {"2022_Q5_Fig5a": 61, "2022_Q5_Fig5b": 62, "2022_Q5_Fig5c": 62},
        "page_b_stim": None,
        "compact_b": False,
    },
    "2025-Q5": {
        "mode": "stack",
        "heights": {"2025_Q5_Fig5a": 62, "2025_Q5_Fig5b": 72, "2025_Q5_Table5c": 48},
        "page_b_stim": None,
        "compact_b": False,
    },
    "2026-Q5": {
        "mode": "stack",
        "heights": {"2026_Q5_Table5a": 54, "2026_Q5_Fig5b": 148, "2026_Q5_Fig5c": 58},
        "page_b_stim": "2026_Q5_Fig5c",
        "compact_b": True,
    },
}


def esc(text: object) -> str:
    return html.escape("" if text is None else str(text), quote=True)


def fmt_text(text: object) -> str:
    """Escape HTML and render *word* emphasis spans cleanly without touching asterisks like *1961."""
    s = esc(text)
    return re.sub(r"\*([A-Za-z][A-Za-z0-9 \-]{0,28}[A-Za-z0-9])\*(?!\S*Base)", r"<em>\1</em>", s)


def encode_stimulus_data_uri(img_rel: str, kind: str) -> str:
    """Convert repo WebP image onto pure white RGB JPEG base64 data URI."""
    src_path = ROOT / img_rel
    if not src_path.exists():
        raise FileNotFoundError(f"Missing stimulus asset: {src_path}")

    with Image.open(src_path) as im:
        if im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info):
            rgba = im.convert("RGBA")
            bg = Image.new("RGB", rgba.size, (255, 255, 255))
            bg.paste(rgba, mask=rgba.split()[3])
            rgb = bg
        else:
            rgb = im.convert("RGB")

        buf = io.BytesIO()
        if kind == "Photo":
            rgb.save(buf, format="JPEG", quality=85, optimize=True)
        else:
            # 4:4:4 chroma subsampling keeps fine axis text, gridlines & map labels razor-sharp
            rgb.save(buf, format="JPEG", quality=88, subsampling=0, optimize=True)

    b64 = base64.b64encode(buf.getvalue()).decode("ascii")
    return f"data:image/jpeg;base64,{b64}"


def build_stimulus_card(stim: dict, data_uri: str, max_h_mm: int, mod_map: dict[str, str], compact: bool = False) -> str:
    kind = stim.get("kind", "Diagram")
    mod_badges = "".join(
        f'<span class="tag-mod">{esc(mod_map.get(mid, mid))}</span>'
        for mid in stim.get("modalities", [])
    )
    cap_cls = "stim-card compact" if compact else "stim-card"
    return f"""
    <figure class="{cap_cls}">
      <figcaption class="stim-cap">
        <div class="stim-cap-left">
          <span class="stim-label">{esc(stim['label'])}</span>
          <span class="kind-pill kind-{esc(kind.lower())}">{esc(kind)}</span>
          {mod_badges}
        </div>
        <div class="stim-caption-text">{esc(stim['caption'])}</div>
      </figcaption>
      <div class="stim-img-box" style="max-height:{max_h_mm}mm">
        <img src="{data_uri}" alt="{esc(stim['label'])}" style="max-height:{max_h_mm - 2}mm" />
      </div>
    </figure>
    """


def build_html(data: dict) -> str:
    mod_map = {m["id"]: m["label"] for m in data["modalities"]}
    mod_short = {
        "time_series": "Time-Series Graph",
        "scenario": "Scenario Projection",
        "table": "Comparative Table",
        "map": "Spatial / Thematic Map",
        "photo": "Photograph",
        "diagram": "Conceptual Diagram",
    }
    cat_map = {c["id"]: c for c in data["categories"]}
    summary = data["summary"]
    papers = data["papers"]

    # Pre-encode all 25 WebP images as optimized JPEG data URIs
    img_uris: dict[str, str] = {}
    for p in papers:
        for s in p["stimuli"]:
            img_uris[s["id"]] = encode_stimulus_data_uri(s["img"], s.get("kind", "Diagram"))

    # --- PAGE 1: COVER + HOW TO USE + KPIs + 9-PAPER INDEX ---
    index_rows = []
    for p in papers:
        stim_summary = ", ".join(s["label"].replace("Figure ", "Fig ").replace("Table ", "Tbl ") for s in p["stimuli"])
        pop_badge = f' <span class="pop-tag">{esc(p["popularity"])} chose</span>' if p.get("popularity") else ""
        index_rows.append(
            f"""
            <tr>
              <td class="col-paper"><strong>{esc(p['year'])}</strong> &middot; {esc(p['qNum'])}{pop_badge}</td>
              <td><strong>{esc(p['caseAnchor'])}</strong></td>
              <td class="col-stims">{esc(stim_summary)}<br><span class="muted">{len(p['stimuli'])} stimuli &middot; {len(p['subparts'])} parts ({p['totalMarks']}m)</span></td>
              <td>{esc(p['narrativeArc'])}</td>
            </tr>
            """
        )

    page1_html = f"""
    <section class="cover-page">
      <div class="masthead-banner">
        <div class="masthead-eyebrow">F6 HKDSE GEOGRAPHY &mdash; PAPER 1 SECTION B/C DBQ AUDIT &amp; TEACHING NOTES</div>
        <h1>CP7 DBQ DATA LAB &mdash; STIMULUS &amp; DATA-HANDLING GUIDE</h1>
        <p class="masthead-sub">Po Leung Kuk Ngan Po Ling College &nbsp;|&nbsp; All 9 Official HKEAA CP7 DBQs (2012PP&ndash;2026) &bull; 25 Cropped Stimuli &bull; 44 Verbatim Sub-Parts (162 Marks)</p>
      </div>

      <div class="howto-box">
        <strong>How to Use This Printable Guide (Teachers &amp; F6 Students):</strong>
        (1) Review <strong>Part 1 (p. 2)</strong> to see how HKEAA engineers data stimuli, dual-axis scales, and composite layouts &rarr;
        (2) Master <strong>Part 2 (pp. 3&ndash;5)</strong> so you know which cognitive level every command word demands (<strong>{summary['higherOrderPct']}% higher-order</strong> vs <strong>{summary['literalPct']}% literal read-off</strong>) &rarr;
        (3) Practise systematically through the <strong>9 Annotated Paper Dossiers (pp. 6&ndash;23)</strong>: study Page A's cropped figures/tables first, then attempt Page B's verbatim sub-parts before checking the Examiner Trap notes.
      </div>

      <div class="kpi-grid">
        <div class="kpi-card">
          <div class="kpi-val">{summary['totalPapers']} DBQs</div>
          <div class="kpi-lbl">Official CP7 Paper 1 sittings<br>(18 marks each = <strong>{summary['totalMarks']} marks</strong>)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-val">{summary['totalStimuli']} Stimuli</div>
          <div class="kpi-lbl">High-clarity cropped HKEAA visuals<br>(containing <strong>{summary['embeddedPanels']} embedded panels</strong>)</div>
        </div>
        <div class="kpi-card">
          <div class="kpi-val">{summary['totalSubparts']} Sub-Parts</div>
          <div class="kpi-lbl">Every prompt verbatim-coded<br>(Parts 4(a)&ndash;(c) / 5(a)&ndash;(d))</div>
        </div>
        <div class="kpi-card kpi-accent">
          <div class="kpi-val">{summary['higherOrderPct']}%</div>
          <div class="kpi-lbl">Marks requiring explanation, inference,<br>diagrams or evaluation (vs {summary['literalPct']}% literal)</div>
        </div>
      </div>

      <h2 class="sub-head">CP7 Official Paper 1 DBQ Corpus Index (2012PP&ndash;2026)</h2>
      <table class="data-table index-table">
        <thead>
          <tr>
            <th style="width:17%">Sitting &amp; Q#</th>
            <th style="width:22%">Place / Case Anchor</th>
            <th style="width:24%">Provided Stimuli</th>
            <th style="width:37%">4-Step Narrative &amp; Causal Arc</th>
          </tr>
        </thead>
        <tbody>
          {"".join(index_rows)}
        </tbody>
      </table>

      <div class="scope-note">
        <strong>Exam Alternation &amp; Corpus Boundary:</strong> CP7 appears in HKDSE Paper 1 every single year, strictly alternating between <strong>DBQ</strong> (these 9 sittings) and <strong>Section C Essay</strong> (2013, 2014, 2016, 2018, 2020, 2023, 2024). {esc(data['boundaryNote'])}
      </div>
    </section>
    """

    # --- PAGE 2: PART 1 — HOW HKEAA BRINGS DATA ---
    mod_rows = []
    for m in data["modalities"]:
        occ_chips = ", ".join(m["occurrences"])
        total_occ = m["numberedCount"] + m["embeddedCount"]
        count_str = f"<strong>{m['numberedCount']}</strong> standalone"
        if m["embeddedCount"]:
            count_str += f"<br>+ <strong>{m['embeddedCount']}</strong> embedded"
        count_str += f"<br><span class=\"muted\">({total_occ} total)</span>"
        mod_rows.append(
            f"""
            <tr>
              <td><strong>{esc(m['label'])}</strong></td>
              <td class="col-center">{count_str}</td>
              <td class="col-occ">{esc(occ_chips)}</td>
              <td>{esc(m['designFeatures'])}</td>
            </tr>
            """
        )

    rung_cards = []
    rung_colors = ["#0369A1", "#1B365D", "#047857", "#B45309"]
    for idx, r in enumerate(data["narrativeLadder"]):
        col = rung_colors[idx % len(rung_colors)]
        arrow_html = '<div class="ladder-arrow" aria-hidden="true">&rarr;</div>' if idx < len(data["narrativeLadder"]) - 1 else ""
        rung_cards.append(
            f"""
            <div class="rung-card" style="border-top-color:{col}">
              <div class="rung-badge" style="color:{col}">Rung {r['rung']}</div>
              <div class="rung-title">{esc(r['title'])}</div>
              <div class="rung-desc">{esc(r['description'])}</div>
              <div class="rung-ex">{esc(r['examples'])}</div>
            </div>
            {arrow_html}
            """
        )

    move_cards = []
    for mv in data["designMoves"]:
        move_cards.append(
            f"""
            <div class="move-card">
              <div class="move-title">{esc(mv['title'])}</div>
              <p class="move-body">{esc(mv['summary'])}</p>
              <div class="move-ex"><strong>Exam Alert:</strong> {esc(mv['examples'])}</div>
            </div>
            """
        )

    page2_html = f"""
    <section class="page-break">
      <div class="cp7-banner">
        <span class="cp7-banner-tag">PART 1</span>
        <h2>HOW HKEAA BRINGS DATA TO CANDIDATES (STIMULUS DESIGN TAXONOMY)</h2>
      </div>

      <h3 class="mini-head">1A. Six Official Stimulus Modalities Across 25 Numbered Figures/Tables (22 Standalone + 3 Composite)</h3>
      <table class="data-table mod-table">
        <thead>
          <tr>
            <th style="width:20%">Stimulus Format</th>
            <th style="width:13%;text-align:center">Count</th>
            <th style="width:27%">Official Occurrences (2012PP&ndash;2026)</th>
            <th style="width:40%">Signature HKEAA Design Features</th>
          </tr>
        </thead>
        <tbody>
          {"".join(mod_rows)}
        </tbody>
      </table>

      <h3 class="mini-head" style="margin-top:2.5mm">1B. The Universal 4-Rung CP7 DBQ Narrative Ladder</h3>
      <div class="ladder-row">
        {"".join(rung_cards)}
      </div>

      <h3 class="mini-head" style="margin-top:2.5mm">1C. Four Signature HKEAA Data-Engineering Moves &amp; Candidate Traps</h3>
      <div class="moves-grid">
        {"".join(move_cards)}
      </div>
    </section>
    """

    # --- PAGE 3: PART 2A — COGNITIVE TAXONOMY ---
    weight_segs = []
    legend_items = []
    for c in data["categories"]:
        if c["pctMarks"] >= 15:
            lbl = f"{c['code']} ({c['pctMarks']}%)"
        elif c["pctMarks"] >= 4.0:
            lbl = f"{c['pctMarks']}%"
        else:
            lbl = ""
        weight_segs.append(
            f'<div class="weight-seg" style="width:{c["pctMarks"]}%;background:{c["color"]}" title="{esc(c["code"])} {c["pctMarks"]}%">{lbl}</div>'
        )
        legend_items.append(
            f'<span class="legend-item"><span class="legend-dot" style="background:{c["color"]}"></span><strong>{esc(c["code"])}:</strong> {esc(c["shortLabel"])} ({c["marks"]}m &middot; {c["pctMarks"]}%)</span>'
        )

    cat_rows = []
    for c in data["categories"]:
        cat_rows.append(
            f"""
            <tr>
              <td>
                <span class="cat-pill" style="background:{c['color']}">{esc(c['code'])}</span>
                <div class="cat-name">{esc(c['label'])}</div>
              </td>
              <td class="col-center">
                <strong>{c['subparts']} / 44</strong><br><span class="muted">({c['pctSubparts']}%)</span><br>
                <strong>{c['marks']} / 162m</strong><br><span class="muted">({c['pctMarks']}%)</span>
              </td>
              <td class="col-center"><strong>{esc(c['typicalMarks'])}</strong></td>
              <td>{fmt_text(c['whatHkeaaAsks'])}</td>
              <td class="pitfall-cell">{fmt_text(c['examinerPitfalls'])}</td>
            </tr>
            """
        )

    page3_html = f"""
    <section class="page-break">
      <div class="cp7-banner">
        <span class="cp7-banner-tag">PART 2A</span>
        <h2>HOW HKEAA TESTS DATA HANDLING (6-CATEGORY COGNITIVE TAXONOMY)</h2>
      </div>

      <div class="weight-box">
        <div class="weight-top">
          <strong>Mark Distribution Across All 162 CP7 DBQ Marks (2012PP&ndash;2026)</strong>
          <span class="split-pill"><strong>{summary['higherOrderPct']}% Higher-Order</strong> (Cat 3&ndash;6: 144m) vs <strong>{summary['literalPct']}% Literal Read-Off</strong> (Cat 1&ndash;2: 18m)</span>
        </div>
        <div class="weight-bar">
          {"".join(weight_segs)}
        </div>
        <div class="weight-legend">
          {"".join(legend_items)}
        </div>
      </div>

      <table class="data-table cat-table">
        <thead>
          <tr>
            <th style="width:17%">Cognitive Category</th>
            <th style="width:12%;text-align:center">Sub-Parts &amp; Marks</th>
            <th style="width:9%;text-align:center">Per Part</th>
            <th style="width:32%">What HKEAA Asks Candidates To Do</th>
            <th style="width:30%">Official Examiner Pitfalls &amp; Zero-Mark Traps</th>
          </tr>
        </thead>
        <tbody>
          {"".join(cat_rows)}
        </tbody>
      </table>

      <div class="exam-rule-box">
        <strong>Golden CP7 DBQ Exam-Hall Rule:</strong> Only <strong>11.1%</strong> of marks (18/162) reward reading or calculating numbers off a page. Nearly half (<strong>45.1%</strong>) require wiring data into <strong>atmospheric physics &amp; human drivers</strong> (Cat 3), <strong>22.2%</strong> require translating spatial/visual clues into <strong>place-specific impacts or engineering mechanics</strong> (Cat 5), and every paper closes with a <strong>4-mark evaluative judgement (Cat 6, 19.8%)</strong> requiring a clear stance plus data-backed pros, cons, and constraints.
      </div>
    </section>
    """

    # --- PAGES 4–5: PART 2B — COMPLETE 44-SUBPART MASTER MATRIX ---
    matrix_rows = []
    for p in papers:
        for idx, sp in enumerate(p["subparts"]):
            c = cat_map[sp["category"]]
            anchor_str = ", ".join(sp["anchors"]) if sp["anchors"] else "From memory"
            row_cls = "paper-start" if idx == 0 else ""
            matrix_rows.append(
                f"""
                <tr class="{row_cls}">
                  <td><strong>{esc(p['year'])}</strong> {esc(sp['part'])}</td>
                  <td>{esc(sp['command'])}</td>
                  <td class="col-center"><strong>{sp['marks']}</strong></td>
                  <td><span class="anchor-text">{esc(anchor_str)}</span></td>
                  <td><span class="cat-badge" style="background:{c['color']}">{esc(c['code'])}</span> <span class="muted">{esc(c['shortLabel'])}</span></td>
                  <td>{fmt_text(sp['demand'])}</td>
                </tr>
                """
            )

    page4_5_html = f"""
    <section class="page-break">
      <div class="cp7-banner" style="margin-bottom:4px;padding:5px 9px">
        <span class="cp7-banner-tag">PART 2B</span>
        <h2>COMPLETE 44-SUB-PART COGNITIVE MASTER MATRIX (2012PP&ndash;2026 &middot; 162 MARKS)</h2>
      </div>

      <table class="data-table matrix-table">
        <thead>
          <tr>
            <th style="width:11%">Paper &amp; Part</th>
            <th style="width:13%">Command Word</th>
            <th style="width:4%;text-align:center">M</th>
            <th style="width:15%">Data Anchor(s)</th>
            <th style="width:16%">Cognitive Category</th>
            <th style="width:41%">Exact Data-Handling Demand</th>
          </tr>
        </thead>
        <tbody>
          {"".join(matrix_rows)}
        </tbody>
      </table>
    </section>
    """

    # --- PART 3: YEAR-BY-YEAR 2-PAGE PAPER DOSSIERS (Pages 6–23) ---
    dossier_sections = []
    for idx_p, p in enumerate(papers):
        cfg = PAPER_LAYOUTS[p["id"]]
        heights = cfg["heights"]
        page_b_stim_id = cfg["page_b_stim"]
        stims_by_id = {s["id"]: s for s in p["stimuli"]}

        page_a_stims = [s for s in p["stimuli"] if s["id"] != page_b_stim_id]
        mode = cfg["mode"]

        if mode == "stack":
            stim_grid_html = f'<div class="stim-stack">{"".join(build_stimulus_card(s, img_uris[s["id"]], heights[s["id"]], mod_short) for s in page_a_stims)}</div>'
        elif mode == "top2_bottom1":
            s0, s1, s2 = page_a_stims[0], page_a_stims[1], page_a_stims[2]
            stim_grid_html = f"""
            <div class="stim-stack">
              <div class="stim-grid-2">
                {build_stimulus_card(s0, img_uris[s0["id"]], heights[s0["id"]], mod_short)}
                {build_stimulus_card(s1, img_uris[s1["id"]], heights[s1["id"]], mod_short)}
              </div>
              {build_stimulus_card(s2, img_uris[s2["id"]], heights[s2["id"]], mod_short)}
            </div>
            """
        elif mode == "top2_stack2":
            t0 = stims_by_id[cfg["top_pair"][0]]
            t1 = stims_by_id[cfg["top_pair"][1]]
            s_mid = stims_by_id[cfg["stack_order"][0]]
            s_bot = stims_by_id[cfg["stack_order"][1]]
            stim_grid_html = f"""
            <div class="stim-stack">
              <div class="stim-grid-2">
                {build_stimulus_card(t0, img_uris[t0["id"]], heights[t0["id"]], mod_short)}
                {build_stimulus_card(t1, img_uris[t1["id"]], heights[t1["id"]], mod_short)}
              </div>
              {build_stimulus_card(s_mid, img_uris[s_mid["id"]], heights[s_mid["id"]], mod_short)}
              {build_stimulus_card(s_bot, img_uris[s_bot["id"]], heights[s_bot["id"]], mod_short)}
            </div>
            """
        else:
            raise ValueError(f"Unknown layout mode {mode}")

        pop_html = f'<span class="paper-pop">{esc(p["popularity"])} popularity</span>' if p.get("popularity") else ""
        part3_banner = (
            '<div class="part3-strip">PART 3 &mdash; CHRONOLOGICAL CROPPED STIMULUS &amp; QUESTION DOSSIERS (2012PP&ndash;2026)</div>'
            if idx_p == 0
            else ""
        )
        b_note_extra = " (continued &mdash; Figure 5c + Question Analysis)" if page_b_stim_id else " &mdash; Examiner Design Analysis, Verbatim Sub-Parts &amp; Traps"

        page_b_extra_stim = ""
        if page_b_stim_id:
            sb = stims_by_id[page_b_stim_id]
            page_b_extra_stim = build_stimulus_card(sb, img_uris[sb["id"]], heights[sb["id"]], mod_short, compact=True)

        subpart_cards = []
        for sp in p["subparts"]:
            cat = cat_map[sp["category"]]
            anchors_html = " &middot; ".join(esc(a) for a in sp["anchors"]) if sp["anchors"] else "Diagram from memory"
            sp_cls = "sp-card compact" if cfg["compact_b"] else "sp-card"
            subpart_cards.append(
                f"""
                <div class="{sp_cls}">
                  <div class="sp-head">
                    <div class="sp-head-left">
                      <span class="sp-part">{esc(sp['part'])}</span>
                      <span class="sp-marks">{sp['marks']}m</span>
                      <span class="cat-badge" style="background:{cat['color']}">{esc(cat['code'])}: {esc(cat['shortLabel'])}</span>
                    </div>
                    <div class="sp-anchors"><strong>Anchor:</strong> {anchors_html}</div>
                  </div>
                  <div class="sp-stem">{esc(sp['stem'])}</div>
                  <div class="sp-demand"><strong>Data-Handling Demand ({esc(sp['command'])}):</strong> {fmt_text(sp['demand'])}</div>
                  <div class="sp-trap"><strong>Examiner Tip / Trap:</strong> {fmt_text(sp['trapNote'])}</div>
                </div>
                """
            )

        dossier_sections.append(
            f"""
            <!-- === {esc(p['id'])} PAGE A: STIMULI === -->
            <section class="page-break">
              {part3_banner}
              <div class="paper-head">
                <div class="paper-head-left">
                  <span class="year-pill">{esc(p['year'])}</span>
                  <span class="q-pill">{esc(p['qNum'])}</span>
                  <h2>{esc(p['caseAnchor'])}</h2>
                </div>
                <div class="paper-head-right">
                  {pop_html}
                  <span class="marks-pill">{p['totalMarks']} Marks</span>
                </div>
              </div>

              <div class="intro-box">
                <div class="intro-stem"><strong>Official Stimulus Preamble:</strong> &ldquo;{esc(p['introFrame'])}&rdquo;</div>
                <div class="intro-arc"><strong>Narrative Arc:</strong> {esc(p['narrativeArc'])}</div>
              </div>

              {stim_grid_html}
            </section>

            <!-- === {esc(p['id'])} PAGE B: QUESTIONS & TRAPS === -->
            <section class="page-break">
              <div class="paper-head paper-head-b">
                <div class="paper-head-left">
                  <span class="year-pill">{esc(p['year'])}</span>
                  <span class="q-pill">{esc(p['qNum'])}</span>
                  <h2>{esc(p['caseAnchor'])}{b_note_extra}</h2>
                </div>
                <div class="paper-head-right">
                  <span class="marks-pill">{len(p['subparts'])} Sub-Parts &middot; {p['totalMarks']} Marks</span>
                </div>
              </div>

              {page_b_extra_stim}

              <div class="design-note-box {'compact' if cfg['compact_b'] else ''}">
                <strong>HKEAA Stimulus Design Analysis:</strong> {fmt_text(p['designNotes'])}
              </div>

              <div class="sp-list {'compact' if cfg['compact_b'] else ''}">
                {"".join(subpart_cards)}
              </div>
            </section>
            """
        )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8" />
<title>CP7 DBQ Data Lab — HKEAA Stimulus &amp; Data-Handling Guide (2012PP–2026)</title>
<style>
  @page {{
    size: A4 portrait;
    margin: 9.5mm 10mm 13mm 10mm;
  }}
  * {{
    box-sizing: border-box;
    -webkit-print-color-adjust: exact !important;
    print-color-adjust: exact !important;
  }}
  body {{
    margin: 0;
    padding: 0;
    font-family: "DejaVu Sans", "Liberation Sans", Arial, sans-serif;
    font-size: 8.2pt;
    line-height: 1.34;
    color: #0f172a;
    background: #ffffff;
  }}
  .page-break {{
    page-break-before: always;
    break-before: page;
  }}
  h1, h2, h3, p {{
    margin: 0;
  }}
  .muted {{
    color: #475569;
    font-size: 7.3pt;
  }}

  /* Cover Masthead */
  .masthead-banner {{
    background: #13233a;
    color: #ffffff;
    border-radius: 5px;
    padding: 9px 13px 10px;
    margin-bottom: 7px;
  }}
  .masthead-eyebrow {{
    font-size: 7pt;
    letter-spacing: 0.08em;
    font-weight: 700;
    color: #93c5fd;
    margin-bottom: 2px;
  }}
  .masthead-banner h1 {{
    font-size: 13.8pt;
    font-weight: 800;
    letter-spacing: 0.01em;
    margin-bottom: 3px;
  }}
  .masthead-sub {{
    font-size: 8pt;
    color: #e2e8f0;
  }}

  .howto-box {{
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 4px solid #0369a1;
    border-radius: 4px;
    padding: 7px 10px;
    font-size: 7.9pt;
    line-height: 1.38;
    margin-bottom: 8px;
  }}

  .kpi-grid {{
    display: grid;
    grid-template-columns: repeat(4, minmax(0, 1fr));
    gap: 7px;
    margin-bottom: 9px;
  }}
  .kpi-card {{
    border: 1px solid #cbd5e1;
    border-top: 3px solid #1b365d;
    border-radius: 4px;
    padding: 6px 8px;
    background: #f8fafc;
  }}
  .kpi-card.kpi-accent {{
    border-top-color: #b45309;
    background: #fffbeb;
  }}
  .kpi-val {{
    font-size: 13pt;
    font-weight: 800;
    color: #0f172a;
    line-height: 1.15;
    margin-bottom: 2px;
  }}
  .kpi-lbl {{
    font-size: 7.1pt;
    color: #334155;
    line-height: 1.28;
  }}

  .sub-head {{
    font-size: 9.5pt;
    font-weight: 800;
    color: #0369a1;
    text-transform: uppercase;
    letter-spacing: 0.03em;
    margin-bottom: 4px;
  }}
  .mini-head {{
    font-size: 8.6pt;
    font-weight: 800;
    color: #1b365d;
    margin-bottom: 4px;
  }}

  /* Tables */
  .data-table {{
    width: 100%;
    border-collapse: collapse;
    font-size: 7.55pt;
    line-height: 1.3;
  }}
  .data-table thead {{
    display: table-header-group;
  }}
  .data-table th {{
    background: #e2e8f0;
    color: #0f172a;
    font-weight: 800;
    text-align: left;
    padding: 4.5px 6px;
    border: 1px solid #cbd5e1;
    font-size: 7.4pt;
  }}
  .data-table td {{
    padding: 4.5px 6px;
    border: 1px solid #cbd5e1;
    vertical-align: top;
  }}
  .data-table tbody tr:nth-child(even) td {{
    background: #f8fafc;
  }}
  .data-table tr {{
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .col-center {{
    text-align: center !important;
  }}
  .index-table td {{
    padding: 5px 6px;
  }}
  .pop-tag {{
    display: inline-block;
    font-size: 6.5pt;
    font-weight: 700;
    background: #dbeafe;
    color: #1e40af;
    padding: 1px 4px;
    border-radius: 3px;
    margin-left: 3px;
  }}

  .scope-note {{
    margin-top: 8px;
    background: #f1f5f9;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 6px 9px;
    font-size: 7.5pt;
    color: #1e293b;
    line-height: 1.36;
  }}

  /* Section Banners */
  .cp7-banner {{
    background: #0369a1;
    color: #ffffff;
    border-radius: 4px;
    padding: 6px 10px;
    display: flex;
    align-items: center;
    gap: 8px;
    margin-bottom: 7px;
  }}
  .cp7-banner-tag {{
    background: #0f172a;
    color: #ffffff;
    font-size: 7pt;
    font-weight: 800;
    padding: 2px 6px;
    border-radius: 3px;
    letter-spacing: 0.04em;
    flex-shrink: 0;
  }}
  .cp7-banner h2 {{
    font-size: 9.8pt;
    font-weight: 800;
    letter-spacing: 0.01em;
  }}

  /* Narrative Ladder */
  .mod-table {{
    font-size: 7.1pt;
    line-height: 1.24;
  }}
  .mod-table th {{
    padding: 3.5px 5px;
  }}
  .mod-table td {{
    padding: 3.3px 5px;
  }}
  .ladder-row {{
    display: flex;
    align-items: stretch;
    gap: 3px;
  }}
  .rung-card {{
    flex: 1;
    border: 1px solid #cbd5e1;
    border-top-width: 3.5px;
    border-radius: 4px;
    padding: 4px 5.5px;
    background: #f8fafc;
  }}
  .rung-badge {{
    font-size: 6.6pt;
    font-weight: 800;
    text-transform: uppercase;
    letter-spacing: 0.04em;
    margin-bottom: 1px;
  }}
  .rung-title {{
    font-size: 7.5pt;
    font-weight: 800;
    color: #0f172a;
    margin-bottom: 2px;
    line-height: 1.18;
  }}
  .rung-desc {{
    font-size: 6.8pt;
    color: #334155;
    line-height: 1.22;
    margin-bottom: 2.5px;
  }}
  .rung-ex {{
    font-size: 6.4pt;
    color: #475569;
    border-top: 1px dashed #cbd5e1;
    padding-top: 2px;
    line-height: 1.2;
  }}
  .ladder-arrow {{
    display: flex;
    align-items: center;
    font-size: 10.5pt;
    font-weight: 800;
    color: #64748b;
    padding: 0 1px;
  }}

  /* 4 Signature Design Moves */
  .moves-grid {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 5px;
  }}
  .move-card {{
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #1b365d;
    border-radius: 4px;
    padding: 4.5px 7px;
    background: #ffffff;
  }}
  .move-title {{
    font-size: 7.55pt;
    font-weight: 800;
    color: #1b365d;
    margin-bottom: 2px;
  }}
  .move-body {{
    font-size: 6.9pt;
    color: #1e293b;
    line-height: 1.25;
    margin-bottom: 2.5px;
  }}
  .move-ex {{
    font-size: 6.7pt;
    color: #9a3412;
    background: #fff7ed;
    border-radius: 3px;
    padding: 2.5px 5px;
    line-height: 1.22;
  }}

  /* Weight Bar */
  .weight-box {{
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 7px 9px;
    background: #f8fafc;
    margin-bottom: 7px;
  }}
  .weight-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 6px;
    font-size: 8pt;
    margin-bottom: 5px;
  }}
  .split-pill {{
    font-size: 7.3pt;
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    color: #1e3a8a;
    padding: 2px 7px;
    border-radius: 99px;
  }}
  .weight-bar {{
    display: flex;
    height: 18px;
    border-radius: 4px;
    overflow: hidden;
    border: 1px solid #94a3b8;
    margin-bottom: 5px;
  }}
  .weight-seg {{
    color: #ffffff;
    font-size: 6.7pt;
    font-weight: 800;
    display: flex;
    align-items: center;
    justify-content: center;
    white-space: nowrap;
    overflow: hidden;
  }}
  .weight-legend {{
    display: flex;
    flex-wrap: wrap;
    gap: 4px 10px;
    font-size: 7pt;
    color: #334155;
  }}
  .legend-item {{
    display: inline-flex;
    align-items: center;
    gap: 4px;
  }}
  .legend-dot {{
    width: 8px;
    height: 8px;
    border-radius: 99px;
    display: inline-block;
  }}

  .cat-pill, .cat-badge {{
    display: inline-block;
    color: #ffffff;
    font-size: 6.6pt;
    font-weight: 800;
    padding: 1px 4.5px;
    border-radius: 3px;
    white-space: nowrap;
  }}
  .cat-name {{
    font-weight: 700;
    color: #0f172a;
    margin-top: 2px;
    font-size: 7.35pt;
    line-height: 1.25;
  }}
  .cat-table td {{
    padding: 5.5px 6px;
    font-size: 7.4pt;
    line-height: 1.32;
  }}
  .pitfall-cell {{
    background: #fffaf5 !important;
    color: #7c2d12;
  }}
  .exam-rule-box {{
    margin-top: 7px;
    background: #fef3c7;
    border: 1px solid #fcd34d;
    border-left: 4px solid #b45309;
    border-radius: 4px;
    padding: 6px 9px;
    font-size: 7.55pt;
    line-height: 1.35;
    color: #451a03;
  }}

  /* Master Matrix */
  .matrix-table {{
    font-size: 6.7pt;
    line-height: 1.18;
  }}
  .matrix-table th {{
    padding: 3px 4.5px;
    font-size: 6.9pt;
  }}
  .matrix-table td {{
    padding: 2px 4.5px;
  }}
  .matrix-table .muted {{
    font-size: 6.45pt;
  }}
  .matrix-table tr.paper-start td {{
    border-top: 1.6px solid #64748b;
  }}
  .anchor-text {{
    font-weight: 600;
    color: #1e293b;
  }}

  /* Part 3 Dossiers */
  .part3-strip {{
    background: #0369a1;
    color: #ffffff;
    font-size: 8pt;
    font-weight: 800;
    letter-spacing: 0.03em;
    padding: 3.5px 9px;
    border-radius: 4px;
    margin-bottom: 5px;
  }}
  .paper-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    background: #13233a;
    color: #ffffff;
    padding: 5px 10px;
    border-radius: 4px;
    margin-bottom: 5px;
  }}
  .paper-head.paper-head-b {{
    background: #1e3a5f;
    margin-bottom: 6px;
  }}
  .paper-head-left {{
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .paper-head h2 {{
    font-size: 9.8pt;
    font-weight: 800;
  }}
  .year-pill {{
    background: #0369a1;
    color: #ffffff;
    font-size: 7.8pt;
    font-weight: 800;
    padding: 1.5px 6px;
    border-radius: 3px;
  }}
  .q-pill {{
    background: #f8fafc;
    color: #0f172a;
    font-size: 7.5pt;
    font-weight: 800;
    padding: 1.5px 5px;
    border-radius: 3px;
  }}
  .paper-head-right {{
    display: flex;
    align-items: center;
    gap: 6px;
  }}
  .paper-pop {{
    font-size: 7pt;
    background: #fef3c7;
    color: #92400e;
    font-weight: 700;
    padding: 1.5px 5px;
    border-radius: 3px;
  }}
  .marks-pill {{
    font-size: 7.5pt;
    font-weight: 800;
    background: #334155;
    color: #ffffff;
    padding: 2px 7px;
    border-radius: 99px;
  }}

  .intro-box {{
    background: #f8fafc;
    border: 1px solid #cbd5e1;
    border-left: 3.5px solid #0369a1;
    border-radius: 4px;
    padding: 4.5px 8px;
    margin-bottom: 5.5px;
  }}
  .intro-stem {{
    font-size: 7.45pt;
    color: #0f172a;
    line-height: 1.3;
  }}
  .intro-arc {{
    font-size: 7.1pt;
    color: #0369a1;
    margin-top: 2px;
  }}

  /* Stimuli Frames */
  .stim-stack {{
    display: flex;
    flex-direction: column;
    gap: 5px;
  }}
  .stim-grid-2 {{
    display: grid;
    grid-template-columns: repeat(2, minmax(0, 1fr));
    gap: 5px;
  }}
  figure.stim-card {{
    margin: 0;
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    background: #ffffff;
    overflow: hidden;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  figure.stim-card.compact {{
    margin-bottom: 4.5px;
  }}
  .stim-cap {{
    background: #f1f5f9;
    border-bottom: 1px solid #cbd5e1;
    padding: 3px 7px;
  }}
  .stim-cap-left {{
    display: flex;
    align-items: center;
    flex-wrap: wrap;
    gap: 4px;
    margin-bottom: 1px;
  }}
  .stim-label {{
    font-size: 7.6pt;
    font-weight: 800;
    color: #0f172a;
  }}
  .kind-pill {{
    font-size: 6.4pt;
    font-weight: 800;
    text-transform: uppercase;
    padding: 1px 4px;
    border-radius: 3px;
    background: #dbeafe;
    color: #1e40af;
  }}
  .kind-pill.kind-table {{ background: #e0f2fe; color: #0369a1; }}
  .kind-pill.kind-map {{ background: #dcfce7; color: #166534; }}
  .kind-pill.kind-photo {{ background: #fef3c7; color: #92400e; }}
  .tag-mod {{
    font-size: 6.4pt;
    padding: 1px 4px;
    border-radius: 3px;
    background: #ffffff;
    border: 1px solid #cbd5e1;
    color: #475569;
  }}
  .stim-caption-text {{
    font-size: 6.95pt;
    color: #334155;
    line-height: 1.24;
  }}
  .stim-img-box {{
    padding: 2.5px 4px;
    background: #ffffff;
    display: flex;
    align-items: center;
    justify-content: center;
    overflow: hidden;
  }}
  .stim-img-box img {{
    max-width: 100%;
    width: auto;
    height: auto;
    object-fit: contain;
    display: block;
  }}

  /* Page B: Design Notes & Sub-Parts */
  .design-note-box {{
    background: #eff6ff;
    border: 1px solid #bfdbfe;
    border-left: 4px solid #0369a1;
    border-radius: 4px;
    padding: 5.5px 9px;
    font-size: 7.55pt;
    line-height: 1.34;
    color: #0f172a;
    margin-bottom: 6px;
  }}
  .design-note-box.compact {{
    padding: 4px 7px;
    font-size: 7.1pt;
    line-height: 1.26;
    margin-bottom: 4.5px;
  }}
  .sp-list {{
    display: flex;
    flex-direction: column;
    gap: 5.5px;
  }}
  .sp-list.compact {{
    gap: 3.5px;
  }}
  .sp-card {{
    border: 1px solid #cbd5e1;
    border-radius: 4px;
    padding: 5px 8px;
    background: #ffffff;
    break-inside: avoid;
    page-break-inside: avoid;
  }}
  .sp-card.compact {{
    padding: 3.5px 7px;
  }}
  .sp-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    flex-wrap: wrap;
    gap: 4px;
    margin-bottom: 3px;
  }}
  .sp-card.compact .sp-head {{
    margin-bottom: 2px;
  }}
  .sp-head-left {{
    display: flex;
    align-items: center;
    gap: 5px;
  }}
  .sp-part {{
    font-size: 8.2pt;
    font-weight: 800;
    color: #0f172a;
  }}
  .sp-marks {{
    font-size: 6.9pt;
    font-weight: 800;
    background: #e2e8f0;
    color: #0f172a;
    padding: 1px 5px;
    border-radius: 99px;
  }}
  .sp-anchors {{
    font-size: 6.9pt;
    color: #475569;
  }}
  .sp-stem {{
    font-size: 7.65pt;
    font-weight: 700;
    color: #0f172a;
    background: #f8fafc;
    border-left: 2.5px solid #94a3b8;
    padding: 3px 6px;
    margin-bottom: 3.5px;
    line-height: 1.3;
  }}
  .sp-card.compact .sp-stem {{
    font-size: 7.1pt;
    padding: 2px 5px;
    margin-bottom: 2px;
    line-height: 1.24;
  }}
  .sp-demand {{
    font-size: 7.25pt;
    color: #1e293b;
    line-height: 1.3;
    margin-bottom: 3px;
  }}
  .sp-card.compact .sp-demand {{
    font-size: 6.85pt;
    line-height: 1.22;
    margin-bottom: 2px;
  }}
  .sp-trap {{
    font-size: 7.1pt;
    color: #7c2d12;
    background: #fff7ed;
    border-left: 2.5px solid #c2410c;
    padding: 2.5px 6px;
    border-radius: 2px;
    line-height: 1.28;
  }}
  .sp-card.compact .sp-trap {{
    font-size: 6.75pt;
    padding: 2px 5px;
    line-height: 1.2;
  }}
</style>
</head>
<body>
  {page1_html}
  {page2_html}
  {page3_html}
  {page4_5_html}
  {"".join(dossier_sections)}
</body>
</html>
"""


def render_pdf(html_str: str, out_pdf: Path) -> None:
    tmp_html = ROOT / "dbq" / "_cp7_dbq_pdf_build.html"
    tmp_html.write_text(html_str, encoding="utf-8")

    footer_tpl = """
    <div style="width:100%;font-family:'DejaVu Sans',Arial,sans-serif;font-size:7pt;color:#64748b;
                padding:0 10mm;border-top:0.5px solid #cbd5e1;margin-top:2px;
                display:flex;justify-content:space-between;align-items:center;">
      <span>PLK Ngan Po Ling College &mdash; F6 HKDSE Geography CP7 DBQ Data Lab &amp; Stimulus Guide (2012PP&ndash;2026)</span>
      <span>Page <span class="pageNumber"></span> / <span class="totalPages"></span></span>
    </div>
    """

    try:
        with sync_playwright() as p:
            try:
                browser = p.chromium.launch(headless=True)
            except Exception:
                browser = p.chromium.launch(executable_path="/usr/bin/google-chrome", headless=True)
            page = browser.new_page()
            page.goto(tmp_html.as_uri(), wait_until="load")
            page.pdf(
                path=str(out_pdf),
                format="A4",
                print_background=True,
                prefer_css_page_size=True,
                display_header_footer=True,
                header_template="<div></div>",
                footer_template=footer_tpl,
            )
            browser.close()
    finally:
        if tmp_html.exists():
            tmp_html.unlink()


def main() -> None:
    if not DBQ_JSON.exists():
        raise FileNotFoundError(f"Missing dataset: {DBQ_JSON}. Run scripts/build_cp7_dbq_lab.py first.")
    data = json.loads(DBQ_JSON.read_text(encoding="utf-8"))
    html_str = build_html(data)
    OUT_PDF.parent.mkdir(parents=True, exist_ok=True)
    render_pdf(html_str, OUT_PDF)
    sz_mb = OUT_PDF.stat().st_size / (1024 * 1024)
    print(f"OK: Generated {OUT_PDF} ({sz_mb:.2f} MB)")


if __name__ == "__main__":
    main()
