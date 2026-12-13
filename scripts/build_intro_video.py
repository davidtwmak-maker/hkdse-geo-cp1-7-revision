#!/usr/bin/env python3
"""
Rebuild the 1080p narrated HKDSE Geography Study Guide intro video
(`media/study-guide.mp4`) and cover poster (`media/study-guide-poster.jpg`)
showcasing both Paper 1 (CP1–CP7) and Paper 2 (EP1 & EP2) across the hub.

Usage:
    GEO_PASSCODE="<passcode>" python3 scripts/build_intro_video.py
    # or: python3 scripts/build_intro_video.py "<passcode>"
"""

import asyncio
import functools
import http.server
import json
import math
import os
import shutil
import struct
import subprocess
import sys
import threading
import time
import wave
from pathlib import Path

import edge_tts
import qrcode
from PIL import Image
from playwright.sync_api import sync_playwright

REPO_ROOT = Path(__file__).resolve().parent.parent
WORK_DIR = Path("/tmp/intro_video_build")
ASSETS_DIR = WORK_DIR / "assets"
AUDIO_DIR = WORK_DIR / "audio"
SLIDES_DIR = WORK_DIR / "slides"
FRAMES_DIR = WORK_DIR / "frames"
CLIPS_DIR = WORK_DIR / "clips"
COMP_DIR = WORK_DIR / "composited"

OUT_VIDEO = REPO_ROOT / "media" / "study-guide.mp4"
OUT_POSTER = REPO_ROOT / "media" / "study-guide-poster.jpg"

SITE_URL = "https://davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision/"
VOICE = "en-GB-RyanNeural"
VOICE_RATE = "+2%"
FPS = 30

SCENES = [
    {
        "id": "s1",
        "kind": "slide",
        "min_dur": 14.0,
        "caption": "2 printed booklets + 144 flashcards + 1,018 MCQs + 132 notes — Paper 1 & Paper 2 hub.",
        "narration": (
            "Welcome, Form Six Geography students. Your HKDSE Revision Hub now covers "
            "both Paper One, Compulsory Parts One to Seven, and Paper Two Electives: "
            "Dynamic Earth, and Weather and Climate. Paired with your two printed revision booklets, "
            "here is how to get the most out of every tool on the site."
        ),
    },
    {
        "id": "s2",
        "kind": "slide",
        "min_dur": 16.0,
        "caption": "Printed Booklets 1–2 (CP1–7): Matrices (pp. 1–8) + Cut-Out Cards + Red-Pen Maps · Unlock Online Hub once.",
        "narration": (
            "Start with your printed Booklets One and Two for Compulsory Parts One to Seven: "
            "keep sheets one to four intact as reference matrices, cut out the flashcards, "
            "and audit recall maps in blue then red pen. Then open the Online Hub, enter your class "
            "passcode from Google Classroom once, and your browser stays signed in."
        ),
    },
    {
        "id": "s3",
        "kind": "live",
        "min_dur": 17.5,
        "step_pill": "ONLINE HUB · TOPIC RAIL & FLASHCARDS",
        "headline": "Filter CP1–CP7 & EP1–EP2 · Flip 144 Active-Recall Flashcards",
        "caption": "Filter any CP or EP topic, toggle Booklets 1 & 2, flip 144 3D cards & auto-save mastery.",
        "narration": (
            "Use the top topic rail to filter any Compulsory Part, or jump straight into Electives "
            "E P 1 and E P 2. Switch between Booklet One concepts and Booklet Two evaluation, tap any "
            "of the 144 flashcards to flip it, and rate your confidence so your browser tracks mastery automatically."
        ),
    },
    {
        "id": "s4",
        "kind": "live",
        "min_dur": 17.5,
        "step_pill": "PAPER 1 & EP1 · MC DRILLING BANK",
        "headline": "Practise 1,018 MCQs (767 Official HKEAA 2005–2026 + 251 Practice)",
        "caption": "1,018 MCQs with official HKEAA diagrams, instant explanations & Mistake Report.",
        "narration": (
            "Next, sharpen Paper One multiple choice in M C Drilling, featuring 1,018 questions, "
            "including 767 official HKEAA exam items from 2005 to 2026 with original diagrams and map extracts. "
            "Answer in one-by-one focus mode, review instant explanations, and use the Mistake Report to re-drill weak sub-topics."
        ),
    },
    {
        "id": "s5",
        "kind": "live",
        "min_dur": 17.5,
        "step_pill": "VISUAL REVISION · ILLUSTRATED STUDY NOTES",
        "headline": "132 Structured Notes & 330 Diagrams, Maps & HK Field Photos",
        "caption": "132 Study Notes across CP1–7, EP1, EP2, Map & Fieldwork · Click any visual for lightbox zoom.",
        "narration": (
            "Need deeper visual revision? Study Notes brings together 132 structured notes and 330 diagrams, "
            "maps, and Hong Kong field photographs across C P 1 to C P 7, E P 1, E P 2, Map Reading, and Fieldwork. "
            "Click any figure to zoom in with the lightbox, and mark notes as read as you go."
        ),
    },
    {
        "id": "s6",
        "kind": "live",
        "min_dur": 17.5,
        "step_pill": "SPATIAL & CURRENT AFFAIRS · GIS MAPS & SCANNER",
        "headline": "5 Interactive Leaflet GIS Maps & 70 Daily Curated Exam Issues",
        "caption": "Explore 5 live GIS maps (Tai Chung Hau, Sahel, SoCal, Climate) + 07:30 HKT Daily Issue Scanner.",
        "narration": (
            "Explore real spatial data on five interactive Leaflet G I S maps covering Tai Chung Hau fieldwork, "
            "the Sahel, Southern California, and global and Hong Kong climate impacts. Then check the Daily Issue Scanner, "
            "updated every morning at seven-thirty with Hong Kong and global news linked directly to exam angles."
        ),
    },
    {
        "id": "s7",
        "kind": "live",
        "min_dur": 19.5,
        "step_pill": "EXAM SKILLS HUB · 266 TOOLS ACROSS PAPER 1 & PAPER 2",
        "headline": "68 Photo-ID Cards + Matrices, Compare Pairs, Case Drills, Traps & Upgrades",
        "caption": "Drill Photo Identification (Study/Quiz), Compare Pairs & Spot-the-Trap before checking model fixes.",
        "narration": (
            "All seven structured exam tools now live inside the Exam Skills tab. Start with Photo Identification "
            "to practise 68 photo-recognition cards across C P 1 to E P 2 in Study or Quiz mode. "
            "Then drill Reference Matrices, Compare Pairs, Case Drills, Spot-the-Trap, and Answer Upgrades, "
            "always writing your own points before checking the model answer."
        ),
    },
    {
        "id": "s8",
        "kind": "live",
        "min_dur": 18.8,
        "step_pill": "EXAM PRESSURE & PROGRESS · TIMER, 9-TOPIC RING & DARK MODE",
        "headline": "12 Timed DBQ/Essay Workouts · 9-Topic Mastery Modal · Dark Mode",
        "caption": "Run 7–8 min Timed Workouts, inspect CP1–CP7 + EP1–EP2 Mastery Ring & toggle Dark Mode.",
        "narration": (
            "When you are ready for exam pressure, launch one of twelve Timed Workouts with a live countdown timer "
            "and six-step self-marking checklist. Tap the Mastery Ring anytime to check your progress across all nine "
            "Compulsory and Elective topics, or switch to Dark Mode for late-night revision."
        ),
    },
    {
        "id": "s9",
        "kind": "slide",
        "min_dur": 14.5,
        "caption": "Scan the QR code or launch via Google Classroom: davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision",
        "narration": (
            "Scan the QR code on screen or open the link from Google Classroom to get started today. "
            "Combine your printed booklets with fifteen focused minutes a day across Paper One and Paper Two, "
            "and walk into the HKDSE Geography exam with confidence."
        ),
    },
]

DEMO_CURSOR_INIT_JS = r"""
(() => {
  if (window.__demoCursorInstalled) return;
  window.__demoCursorInstalled = true;

  function ensureOverlay() {
    if (!document.body) return null;
    let cur = document.getElementById('__demoCursor');
    if (!cur) {
      cur = document.createElement('div');
      cur.id = '__demoCursor';
      cur.style.cssText = [
        'position:fixed',
        'left:720px',
        'top:405px',
        'width:28px',
        'height:28px',
        'z-index:2147483647',
        'pointer-events:none',
        'transform:translate(-3px,-2px)',
        'transition:transform 0.08s ease-out',
        'filter:drop-shadow(0 3px 6px rgba(15,23,42,0.45))'
      ].join(';');
      cur.innerHTML = `<svg width="28" height="28" viewBox="0 0 28 28" fill="none">
        <path d="M4 3L23 13.2L14.3 15.8L10.6 24.5L4 3Z" fill="#2563EB" stroke="#FFFFFF" stroke-width="2.2" stroke-linejoin="round"/>
      </svg>`;
      document.body.appendChild(cur);
    }
    return cur;
  }

  let curX = 720, curY = 405;
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', ensureOverlay);
  } else {
    ensureOverlay();
  }

  window.__demoMoveTo = (tx, ty, durationMs = 480) => new Promise((resolve) => {
    const cur = ensureOverlay();
    if (!cur) { curX = tx; curY = ty; resolve(); return; }
    const sx = curX, sy = curY;
    const t0 = performance.now();
    function step(now) {
      const p = Math.min(1, (now - t0) / Math.max(1, durationMs));
      const e = p < 0.5 ? 2 * p * p : 1 - Math.pow(-2 * p + 2, 2) / 2;
      curX = sx + (tx - sx) * e;
      curY = sy + (ty - sy) * e;
      cur.style.left = curX + 'px';
      cur.style.top = curY + 'px';
      if (p < 1) requestAnimationFrame(step);
      else resolve();
    }
    requestAnimationFrame(step);
  });

  window.__demoRipple = (x, y) => {
    if (!document.body) return;
    const r = document.createElement('div');
    r.style.cssText = [
      'position:fixed',
      `left:${x}px`,
      `top:${y}px`,
      'width:14px',
      'height:14px',
      'border-radius:999px',
      'border:3px solid #2563EB',
      'background:rgba(37,99,235,0.22)',
      'z-index:2147483646',
      'pointer-events:none',
      'transform:translate(-50%,-50%) scale(0.8)',
      'opacity:0.95',
      'transition:transform 0.45s ease-out, opacity 0.45s ease-out'
    ].join(';');
    document.body.appendChild(r);
    requestAnimationFrame(() => {
      r.style.transform = 'translate(-50%,-50%) scale(3.4)';
      r.style.opacity = '0';
    });
    setTimeout(() => r.remove(), 480);
  };
})();
"""


def run_cmd(cmd, check=True, quiet=False):
    res = subprocess.run(cmd, capture_output=True, text=True)
    if check and res.returncode != 0:
        raise RuntimeError(
            f"Command failed ({res.returncode}): {' '.join(map(str, cmd))}\nSTDOUT:\n{res.stdout}\nSTDERR:\n{res.stderr}"
        )
    if not quiet and res.stderr.strip():
        pass
    return res


def ffprobe_duration(path: Path) -> float:
    res = run_cmd([
        "ffprobe", "-v", "error", "-show_entries", "format=duration",
        "-of", "default=noprint_wrappers=1:nokey=1", str(path)
    ])
    return float(res.stdout.strip())


async def synth_tts(text: str, out_mp3: Path):
    for attempt in range(3):
        try:
            comm = edge_tts.Communicate(text, VOICE, rate=VOICE_RATE)
            await comm.save(str(out_mp3))
            if out_mp3.exists() and out_mp3.stat().st_size > 1000:
                return
        except Exception as exc:
            if attempt == 2:
                raise exc
            await asyncio.sleep(1.5)


def ensure_directories_and_assets():
    for d in [WORK_DIR, ASSETS_DIR, AUDIO_DIR, SLIDES_DIR, FRAMES_DIR, CLIPS_DIR, COMP_DIR]:
        d.mkdir(parents=True, exist_ok=True)

    # Extract clean booklet crops from original backups if not already present
    orig_mp4 = WORK_DIR / "orig_study_guide.mp4"
    booklets_cover = ASSETS_DIR / "booklets_cover.png"
    matrices_spread = ASSETS_DIR / "matrices_spread.png"
    flashcards_spread = ASSETS_DIR / "flashcards_spread.png"
    drills_spread = ASSETS_DIR / "drills_spread.png"

    if orig_mp4.exists():
        if not booklets_cover.exists():
            run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", "2", "-i", str(orig_mp4),
                     "-frames:v", "1", "-vf", "crop=872:878:958:72", str(booklets_cover)])
        if not matrices_spread.exists():
            run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", "24", "-i", str(orig_mp4),
                     "-frames:v", "1", "-vf", "crop=1060:720:42:168", str(matrices_spread)])
        if not flashcards_spread.exists():
            run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", "42", "-i", str(orig_mp4),
                     "-frames:v", "1", "-vf", "crop=1060:720:42:168", str(flashcards_spread)])
        if not drills_spread.exists():
            run_cmd(["ffmpeg", "-y", "-v", "error", "-ss", "58", "-i", str(orig_mp4),
                     "-frames:v", "1", "-vf", "crop=1060:720:42:168", str(drills_spread)])

    # Generate high-res QR code PNG for Scene 9
    qr = qrcode.QRCode(
        version=None,
        error_correction=qrcode.constants.ERROR_CORRECT_M,
        box_size=14,
        border=2,
    )
    qr.add_data(SITE_URL)
    qr.make(fit=True)
    img = qr.make_image(fill_color="#0B1E3D", back_color="#FFFFFF")
    img.save(ASSETS_DIR / "qr_hub.png")


class QuietHandler(http.server.SimpleHTTPRequestHandler):
    def log_message(self, format, *args):
        pass


def start_local_server():
    handler = functools.partial(QuietHandler, directory=str(REPO_ROOT))
    server = http.server.ThreadingHTTPServer(("127.0.0.1", 0), handler)
    port = server.server_address[1]
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    return server, port


def file_uri(path: Path) -> str:
    return path.resolve().as_uri()


def base_slide_css() -> str:
    return """
    * { box-sizing: border-box; margin: 0; padding: 0; }
    html, body {
      width: 1920px; height: 1080px; overflow: hidden;
      font-family: "Liberation Sans", "DejaVu Sans", "Noto Sans", system-ui, sans-serif;
      background: radial-gradient(circle at 18% 20%, #153462 0%, #0B1E3D 62%, #071429 100%);
      color: #F8FAFC;
    }
    .canvas {
      position: relative; width: 1920px; height: 1080px;
      padding: 64px 82px;
      display: flex; flex-direction: column;
    }
    .pill {
      display: inline-flex; align-items: center; gap: 10px;
      padding: 10px 22px; border-radius: 999px;
      background: rgba(56, 189, 248, 0.14);
      border: 1.5px solid rgba(56, 189, 248, 0.4);
      color: #7DD3FC; font-size: 20px; font-weight: 700; letter-spacing: 0.08em;
      text-transform: uppercase; width: fit-content;
    }
    .subbar {
      position: absolute; left: 82px; right: 82px; bottom: 26px;
      height: 66px; border-radius: 16px;
      background: rgba(7, 17, 36, 0.90);
      border: 1.5px solid rgba(148, 163, 184, 0.28);
      display: flex; align-items: center; justify-content: center;
      padding: 0 36px; text-align: center;
      font-size: 24px; font-weight: 600; color: #F1F5F9;
      box-shadow: 0 12px 32px rgba(0, 0, 0, 0.45);
    }
    """


def render_html_to_png(page, html_text: str, html_name: str, out_png: Path):
    html_path = SLIDES_DIR / html_name
    html_path.write_text(html_text, encoding="utf-8")
    page.goto(html_path.resolve().as_uri(), wait_until="load")
    page.wait_for_timeout(150)
    page.screenshot(path=str(out_png), type="png")


def build_hero_html(caption: str | None) -> str:
    cover_uri = file_uri(ASSETS_DIR / "booklets_cover.png")
    preview_uri = file_uri(ASSETS_DIR / "hero_hub_preview.png")
    sub_html = f'<div class="subbar">{caption}</div>' if caption else ""
    bottom_pad = "112px" if caption else "62px"
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{base_slide_css()}
.canvas {{ padding: 54px 76px {bottom_pad} 76px; flex-direction: row; gap: 52px; align-items: stretch; }}
.left {{ flex: 0 0 760px; display: flex; flex-direction: column; justify-content: center; }}
h1 {{
  margin-top: 22px; font-size: 74px; line-height: 1.07; font-weight: 800;
  font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif;
  letter-spacing: -0.015em; color: #FFFFFF;
}}
.lead {{
  margin-top: 20px; font-size: 27px; line-height: 1.42; color: #CBD5E1; font-weight: 400;
}}
.cards {{ margin-top: 32px; display: flex; flex-direction: column; gap: 14px; }}
.card {{
  display: flex; align-items: center; gap: 18px;
  padding: 16px 22px; border-radius: 16px;
  background: rgba(255, 255, 255, 0.06);
  border: 1.5px solid rgba(148, 163, 184, 0.22);
}}
.num {{
  width: 44px; height: 44px; border-radius: 999px; flex-shrink: 0;
  display: flex; align-items: center; justify-content: center;
  font-size: 22px; font-weight: 800; color: #FFFFFF;
}}
.n1 {{ background: #2563EB; }}
.n2 {{ background: #0D9488; }}
.n3 {{ background: #7C3AED; }}
.n4 {{ background: #D97706; }}
.ctitle {{ font-size: 23px; font-weight: 700; color: #F8FAFC; }}
.cdesc {{ font-size: 18px; color: #94A3B8; margin-top: 3px; }}
.right {{
  flex: 1; border-radius: 26px; background: #F1F5F9; padding: 26px;
  display: flex; flex-direction: column; justify-content: space-between; gap: 18px;
  box-shadow: 0 28px 65px rgba(0, 0, 0, 0.5);
  position: relative; overflow: hidden;
}}
.right-top {{
  display: flex; align-items: center; justify-content: space-between; gap: 14px;
}}
.tag-paper1 {{
  background: #1D4ED8; color: #FFFFFF; padding: 8px 18px; border-radius: 999px;
  font-size: 19px; font-weight: 800; letter-spacing: 0.02em;
}}
.tag-paper2 {{
  background: #6D28D9; color: #FFFFFF; padding: 8px 18px; border-radius: 999px;
  font-size: 19px; font-weight: 800; letter-spacing: 0.02em;
}}
.collage {{
  flex: 1; position: relative; display: flex; flex-direction: column; gap: 16px;
}}
.hub-shot {{
  width: 100%; height: 472px; object-fit: cover; object-position: top center;
  border-radius: 16px; border: 2px solid #CBD5E1;
  box-shadow: 0 12px 28px rgba(15, 23, 42, 0.18);
}}
.booklet-strip {{
  display: grid; grid-template-columns: 1.05fr 1fr; gap: 16px; align-items: center;
  background: #FFFFFF; border-radius: 16px; padding: 14px 18px; border: 1.5px solid #E2E8F0;
}}
.booklet-strip img {{
  width: 100%; height: 225px; object-fit: cover; object-position: top center;
  border-radius: 10px; border: 1px solid #CBD5E1;
}}
.strip-info {{ display: flex; flex-direction: column; gap: 10px; padding-left: 6px; }}
.strip-h {{ font-size: 22px; font-weight: 800; color: #0F172A; }}
.strip-p {{ font-size: 17px; line-height: 1.45; color: #475569; }}
.badge-row {{ display: flex; flex-wrap: wrap; gap: 8px; margin-top: 2px; }}
.mbadge {{
  font-size: 15px; font-weight: 700; padding: 5px 12px; border-radius: 8px;
  background: #EFF6FF; color: #1E40AF; border: 1px solid #BFDBFE;
}}
.mbadge.ep {{ background: #F5F3FF; color: #5B21B6; border-color: #DDD6FE; }}
</style></head>
<body>
  <div class="canvas">
    <div class="left">
      <div class="pill">PLK NGAN PO LING COLLEGE &bull; F6 HKDSE GEOGRAPHY</div>
      <h1>Master Paper 1 &amp; Paper 2 for the HKDSE</h1>
      <p class="lead">Your Complete Guide to CP1–CP7, EP1–EP2 &amp; the Interactive Online Revision Hub</p>
      <div class="cards">
        <div class="card">
          <div class="num n1">1</div>
          <div>
            <div class="ctitle">144 Flashcards &amp; 1,018 MCQs</div>
            <div class="cdesc">CP1–CP7 + EP1–EP2 cards &middot; 767 official HKEAA + 251 practice</div>
          </div>
        </div>
        <div class="card">
          <div class="num n2">2</div>
          <div>
            <div class="ctitle">132 Illustrated Notes &amp; 5 GIS Maps</div>
            <div class="cdesc">330 diagrams, maps &amp; HK geology photos + 5 live Leaflet maps</div>
          </div>
        </div>
        <div class="card">
          <div class="num n3">3</div>
          <div>
            <div class="ctitle">266 Exam Skills &amp; 68 Photo-ID Cards</div>
            <div class="cdesc">Matrices, Compare Pairs, Case Drills, Traps, Upgrades &amp; Workouts</div>
          </div>
        </div>
        <div class="card">
          <div class="num n4">4</div>
          <div>
            <div class="ctitle">Daily Issue Scanner &amp; 9-Topic Tracker</div>
            <div class="cdesc">70 daily curated HK &amp; global cases + automatic browser mastery</div>
          </div>
        </div>
      </div>
    </div>
    <div class="right">
      <div class="right-top">
        <span class="tag-paper1">PAPER 1: CP1–CP7 Core Booklets + Online Hub</span>
        <span class="tag-paper2">PAPER 2: EP1 &amp; EP2 Electives</span>
      </div>
      <div class="collage">
        <img class="hub-shot" src="{preview_uri}" alt="Online Hub" />
        <div class="booklet-strip">
          <img src="{cover_uri}" alt="Printed Booklets 1 & 2" />
          <div class="strip-info">
            <div class="strip-h">Printed Booklets + Online Sync</div>
            <div class="strip-p">Keep Matrices intact on Sheets 1–4, drill cut-out flashcards &amp; red-pen recall maps, then go deeper online across all 9 topics.</div>
            <div class="badge-row">
              <span class="mbadge">CP1–CP7 Paper 1</span>
              <span class="mbadge ep">EP1 Dynamic Earth</span>
              <span class="mbadge ep">EP2 Weather &amp; Climate</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  </div>
  {sub_html}
</body></html>"""


def build_scene2_html(caption: str) -> str:
    mat_uri = file_uri(ASSETS_DIR / "matrices_spread.png")
    fc_uri = file_uri(ASSETS_DIR / "flashcards_spread.png")
    dr_uri = file_uri(ASSETS_DIR / "drills_spread.png")
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{base_slide_css()}
.canvas {{ padding: 48px 76px 110px 76px; gap: 28px; }}
.top-head {{ display: flex; justify-content: space-between; align-items: flex-end; }}
h2 {{
  margin-top: 14px; font-size: 46px; font-weight: 800;
  font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif; color: #FFFFFF;
}}
.url-pill {{
  padding: 10px 20px; border-radius: 12px; background: rgba(255,255,255,0.08);
  border: 1.5px solid rgba(148,163,184,0.3); font-size: 19px; color: #CBD5E1; font-weight: 600;
}}
.grid {{ flex: 1; display: grid; grid-template-columns: 1.32fr 0.88fr; gap: 36px; align-items: stretch; }}
.panel {{
  border-radius: 24px; background: rgba(255,255,255,0.06);
  border: 1.5px solid rgba(148,163,184,0.24); padding: 26px;
  display: flex; flex-direction: column; gap: 18px;
}}
.panel-title {{ font-size: 25px; font-weight: 800; color: #F8FAFC; display: flex; align-items: center; gap: 12px; }}
.spread-grid {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 14px; }}
.spread-box {{
  background: #F8FAFC; border-radius: 14px; padding: 10px; border: 1.5px solid #CBD5E1;
  display: flex; flex-direction: column; gap: 8px;
}}
.spread-box img {{ width: 100%; height: 220px; object-fit: cover; object-position: top center; border-radius: 8px; }}
.spread-cap {{ font-size: 16px; font-weight: 700; color: #0F172A; text-align: center; }}
.step-row {{
  display: flex; align-items: flex-start; gap: 14px;
  padding: 14px 18px; border-radius: 14px;
  background: rgba(15, 23, 42, 0.55); border: 1px solid rgba(148, 163, 184, 0.22);
}}
.sbadge {{
  padding: 5px 12px; border-radius: 8px; font-size: 16px; font-weight: 800; color: #fff; flex-shrink: 0;
}}
.sb1 {{ background: #2563EB; }}
.sb2 {{ background: #0D9488; }}
.sb3 {{ background: #DC2626; }}
.stext {{ font-size: 19px; line-height: 1.4; color: #E2E8F0; }}
.auth-card {{
  border-radius: 24px; background: #FFFFFF; color: #0F172A; padding: 34px;
  display: flex; flex-direction: column; justify-content: space-between;
  box-shadow: 0 24px 60px rgba(0, 0, 0, 0.45);
}}
.auth-brand {{ display: flex; align-items: center; gap: 16px; }}
.mark {{
  width: 60px; height: 60px; border-radius: 16px; background: #1B365D; color: #fff;
  display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 22px;
}}
.auth-title {{ font-size: 26px; font-weight: 800; color: #0F172A; }}
.auth-sub {{ font-size: 17px; color: #475569; margin-top: 2px; }}
.pass-box {{
  background: #F8FAFC; border: 2px solid #CBD5E1; border-radius: 14px; padding: 18px 22px;
  margin-top: 10px;
}}
.pass-lbl {{ font-size: 16px; font-weight: 700; color: #475569; text-transform: uppercase; letter-spacing: 0.05em; }}
.pass-dots {{
  margin-top: 10px; background: #FFFFFF; border: 2px solid #2563EB; border-radius: 12px;
  padding: 14px 18px; display: flex; align-items: center; justify-content: space-between;
  font-size: 28px; font-weight: 800; letter-spacing: 0.24em; color: #0F172A;
}}
.pass-tag {{
  letter-spacing: normal; font-size: 15px; font-weight: 700; color: #1D4ED8;
  background: #DBEAFE; padding: 6px 12px; border-radius: 8px;
}}
.unlock-btn {{
  margin-top: 14px; width: 100%; text-align: center; padding: 16px;
  border-radius: 12px; background: #1B365D; color: #FFFFFF; font-size: 21px; font-weight: 800;
}}
.tips-box {{
  background: #ECFDF5; border: 1.5px solid #A7F3D0; border-radius: 16px; padding: 18px 20px;
}}
.tips-h {{ font-size: 20px; font-weight: 800; color: #065F46; }}
.tips-p {{ font-size: 18px; line-height: 1.45; color: #047857; margin-top: 6px; }}
</style></head>
<body>
  <div class="canvas">
    <div class="top-head">
      <div>
        <div class="pill">STEP 1 &bull; PRINTED BOOKLETS + ONE-TIME ONLINE UNLOCK</div>
        <h2>Pair Printed Booklets 1–2 with Your Online Revision Hub</h2>
      </div>
      <div class="url-pill">CP1–CP7 Paper 1 &middot; EP1 &amp; EP2 Paper 2</div>
    </div>
    <div class="grid">
      <div class="panel">
        <div class="panel-title">Your 3-Step Printed Booklet System (CP1–CP7)</div>
        <div class="spread-grid">
          <div class="spread-box">
            <img src="{mat_uri}" alt="Matrices" />
            <div class="spread-cap">1. Reference Matrices (pp. 1–8)</div>
          </div>
          <div class="spread-box">
            <img src="{fc_uri}" alt="Flashcards" />
            <div class="spread-cap">2. Cut-Out Cards (pp. 9–22)</div>
          </div>
          <div class="spread-box">
            <img src="{dr_uri}" alt="Drills & Red-Pen Maps" />
            <div class="spread-cap">3. Drills &amp; Recall Maps (pp. 23–32)</div>
          </div>
        </div>
        <div class="step-row">
          <span class="sbadge sb1">SHEETS 1–4</span>
          <div class="stext"><strong>Keep Matrices intact:</strong> use Booklet 1 for DBQ (a)–(b) causal chains and Booklet 2 for DBQ (c)/Essay evaluation.</div>
        </div>
        <div class="step-row">
          <span class="sbadge sb2">SHEETS 5–11</span>
          <div class="stext"><strong>Cut &amp; drill aloud:</strong> duplex-aligned front prompts &amp; back exam traps — explain mechanisms before flipping.</div>
        </div>
        <div class="step-row">
          <span class="sbadge sb3">SHEETS 12–16</span>
          <div class="stext"><strong>Blue Pen → Red Pen audit:</strong> sketch diagrams &amp; recall maps from memory, then patch missed steps in red ink.</div>
        </div>
      </div>

      <div class="auth-card">
        <div>
          <div class="auth-brand">
            <div class="mark">DSE</div>
            <div>
              <div class="auth-title">Unlock the Online Hub Once</div>
              <div class="auth-sub">Paper 1 (CP1–7) &amp; Paper 2 (EP1–2) + 1,018 MCQs</div>
            </div>
          </div>
          <div class="pass-box">
            <div class="pass-lbl">Class Passcode (Posted on Google Classroom)</div>
            <div class="pass-dots">
              <span>&bull;&bull;&bull;&bull;&bull;&bull;&bull;</span>
              <span class="pass-tag">Saved Locally</span>
            </div>
            <div class="unlock-btn">Unlock Revision Hub &rarr;</div>
          </div>
        </div>
        <div class="tips-box">
          <div class="tips-h">One-Time Sign-In Across All Devices</div>
          <div class="tips-p">Enter the class passcode from Google Classroom once on your phone, iPad, or laptop. Your browser stays unlocked and saves your card ratings, MC mistake history, and workout notes automatically.</div>
        </div>
      </div>
    </div>
  </div>
  <div class="subbar">{caption}</div>
</body></html>"""


def build_frame_html(step_pill: str, headline: str, caption: str) -> str:
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{base_slide_css()}
.canvas {{ padding: 26px 82px; }}
.topbar {{
  display: flex; align-items: center; justify-content: space-between; height: 84px;
}}
.left-head {{ display: flex; flex-direction: column; gap: 6px; }}
.hpill {{
  display: inline-block; width: fit-content;
  padding: 5px 15px; border-radius: 999px;
  background: rgba(56, 189, 248, 0.16); border: 1.5px solid rgba(56, 189, 248, 0.45);
  color: #7DD3FC; font-size: 16px; font-weight: 800; letter-spacing: 0.06em;
}}
.htitle {{ font-size: 31px; font-weight: 800; color: #FFFFFF; letter-spacing: -0.01em; }}
.live-pill {{
  padding: 10px 20px; border-radius: 12px;
  background: rgba(15, 23, 42, 0.72); border: 1.5px solid rgba(56, 189, 248, 0.35);
  color: #E2E8F0; font-size: 18px; font-weight: 700;
}}
.bezel {{
  position: absolute; left: 232px; top: 124px; width: 1456px; height: 826px;
  border-radius: 18px;
  background: #0F172A;
  border: 8px solid #E2E8F0;
  box-shadow: 0 28px 64px rgba(0, 0, 0, 0.62);
}}
</style></head>
<body>
  <div class="canvas">
    <div class="topbar">
      <div class="left-head">
        <span class="hpill">{step_pill}</span>
        <div class="htitle">{headline}</div>
      </div>
      <div class="live-pill">LIVE HUB: davidtwmak-maker.github.io/hkdse-geo-cp1-7-revision</div>
    </div>
    <div class="bezel"></div>
  </div>
  <div class="subbar">{caption}</div>
</body></html>"""


def build_scene9_html(caption: str) -> str:
    qr_uri = file_uri(ASSETS_DIR / "qr_hub.png")
    return f"""<!DOCTYPE html>
<html><head><meta charset="utf-8"><style>
{base_slide_css()}
.canvas {{ padding: 52px 82px 112px 82px; gap: 36px; }}
.grid {{ flex: 1; display: grid; grid-template-columns: 1.35fr 0.75fr; gap: 48px; align-items: center; }}
h2 {{
  margin-top: 18px; font-size: 56px; line-height: 1.1; font-weight: 800;
  font-family: "Liberation Serif", "DejaVu Serif", Georgia, serif; color: #FFFFFF;
}}
.rows {{ margin-top: 32px; display: flex; flex-direction: column; gap: 18px; }}
.row {{
  display: flex; align-items: center; gap: 20px;
  padding: 20px 24px; border-radius: 16px;
  background: rgba(255,255,255,0.06); border: 1.5px solid rgba(148,163,184,0.24);
}}
.day {{
  width: 158px; flex-shrink: 0; text-align: center;
  padding: 10px 14px; border-radius: 10px;
  font-size: 19px; font-weight: 800; letter-spacing: 0.04em; color: #FFFFFF;
}}
.d1 {{ background: #2563EB; }}
.d2 {{ background: #0D9488; }}
.d3 {{ background: #7C3AED; }}
.d4 {{ background: #DC2626; }}
.rtext {{ font-size: 23px; font-weight: 600; color: #F1F5F9; line-height: 1.38; }}
.rsub {{ font-size: 17px; color: #94A3B8; margin-top: 3px; }}
.qr-card {{
  border-radius: 26px; background: #FFFFFF; color: #0B1E3D; padding: 36px 32px;
  display: flex; flex-direction: column; align-items: center; text-align: center;
  box-shadow: 0 28px 65px rgba(0, 0, 0, 0.55);
}}
.qr-h {{ font-size: 32px; font-weight: 800; letter-spacing: 0.02em; color: #0B1E3D; }}
.qr-sub {{ font-size: 19px; color: #475569; margin-top: 6px; margin-bottom: 22px; }}
.qr-img {{ width: 390px; height: 390px; border-radius: 14px; border: 2px solid #E2E8F0; }}
.qr-url {{
  margin-top: 22px; padding: 12px 18px; border-radius: 12px;
  background: #EFF6FF; border: 1.5px solid #BFDBFE;
  font-size: 18px; font-weight: 700; color: #1D4ED8; word-break: break-all;
}}
</style></head>
<body>
  <div class="canvas">
    <div class="grid">
      <div>
        <div class="pill">START REVISING TODAY &bull; PAPER 1 (CP1–7) &amp; PAPER 2 (EP1–2)</div>
        <h2>Your Winning HKDSE Weekly Study Routine</h2>
        <div class="rows">
          <div class="row">
            <div class="day d1">MON – TUE</div>
            <div>
              <div class="rtext">Study Notes + Matrices + 16 Flashcards per Topic</div>
              <div class="rsub">Pair 132 illustrated notes with Booklet 1–2 chains across CP1–7 &amp; EP1–2</div>
            </div>
          </div>
          <div class="row">
            <div class="day d2">WED – THU</div>
            <div>
              <div class="rtext">15–20 MCQs per Day + Photo Identification Drills</div>
              <div class="rsub">Target weak Paper 1 sub-topics &amp; drill all 68 photo-recognition cards</div>
            </div>
          </div>
          <div class="row">
            <div class="day d3">FRIDAY</div>
            <div>
              <div class="rtext">Case Drills, Spot-the-Trap, Issue Scanner &amp; GIS Maps</div>
              <div class="rsub">Practise Compare Pairs, 40 Exam Traps &amp; daily HK/global DBQ angles</div>
            </div>
          </div>
          <div class="row">
            <div class="day d4">WEEKEND</div>
            <div>
              <div class="rtext">1–2 Timed Workouts (7–8 min) + 9-Topic Mastery Ring</div>
              <div class="rsub">Rehearse exam pacing under countdown pressure &amp; audit weak topics</div>
            </div>
          </div>
        </div>
      </div>

      <div class="qr-card">
        <div class="qr-h">SCAN TO OPEN HUB</div>
        <div class="qr-sub">Works on iPhone, Android, iPad &amp; Laptop</div>
        <img class="qr-img" src="{qr_uri}" alt="QR Code" />
        <div class="qr-url">https://davidtwmak-maker.github.io/<br/>hkdse-geo-cp1-7-revision/</div>
      </div>
    </div>
  </div>
  <div class="subbar">{caption}</div>
</body></html>"""


def demo_click(page, selector: str, move_ms: int = 420, post_wait_ms: int = 400):
    loc = page.locator(selector).first
    loc.wait_for(state="visible", timeout=10000)
    loc.scroll_into_view_if_needed(timeout=5000)
    page.wait_for_timeout(120)
    box = loc.bounding_box()
    if box:
        cx = box["x"] + box["width"] / 2.0
        cy = box["y"] + box["height"] / 2.0
        page.evaluate(f"window.__demoMoveTo({cx:.1f}, {cy:.1f}, {move_ms})")
        page.wait_for_timeout(move_ms + 30)
        page.evaluate(f"window.__demoRipple({cx:.1f}, {cy:.1f})")
    loc.click()
    if post_wait_ms > 0:
        page.wait_for_timeout(post_wait_ms)


def demo_hover(page, selector: str, move_ms: int = 400, pause_ms: int = 350):
    loc = page.locator(selector).first
    loc.wait_for(state="visible", timeout=8000)
    loc.scroll_into_view_if_needed(timeout=5000)
    page.wait_for_timeout(100)
    box = loc.bounding_box()
    if box:
        cx = box["x"] + box["width"] / 2.0
        cy = box["y"] + box["height"] / 2.0
        page.evaluate(f"window.__demoMoveTo({cx:.1f}, {cy:.1f}, {move_ms})")
        page.wait_for_timeout(move_ms + pause_ms)


def demo_type(page, selector: str, text: str, delay_ms: int = 24):
    demo_click(page, selector, move_ms=340, post_wait_ms=140)
    page.locator(selector).first.type(text, delay=delay_ms)


def smooth_scroll(page, container_sel: str | None, delta_y: int, steps: int = 18, step_ms: int = 45):
    per = delta_y / steps
    for _ in range(steps):
        if container_sel:
            page.evaluate(f"document.querySelector({json.dumps(container_sel)})?.scrollBy(0, {per:.2f})")
        else:
            page.evaluate(f"window.scrollBy(0, {per:.2f})")
        page.wait_for_timeout(step_ms)


def prepare_auth_states(browser, base_url: str, passcode: str):
    ctx = browser.new_context(viewport={"width": 1440, "height": 810}, device_scale_factor=1)
    page = ctx.new_page()
    page.goto(base_url, wait_until="networkidle")
    page.wait_for_selector("#passcodeInput", state="visible", timeout=15000)
    page.fill("#passcodeInput", passcode)
    page.click("#gateSubmitBtn")
    page.wait_for_selector("#appShell:not(.hidden)", timeout=15000)
    page.wait_for_function("() => window.GEO_DATA && Array.isArray(window.GEO_DATA.flashcards)", timeout=15000)
    page.wait_for_timeout(600)

    # Save clean Hero screenshot for Scene 1 & Poster
    page.screenshot(path=str(ASSETS_DIR / "hero_hub_preview.png"), type="png")

    auth_clean = WORK_DIR / "auth_state.json"
    ctx.storage_state(path=str(auth_clean))

    # Build seeded progress for Scene 8 (mastered cards across all 9 topics + drills)
    page.evaluate("""() => {
      const key = "nplc_hkdse_geo_cp1_7_v1";
      const d = window.GEO_DATA;
      const cards = {};
      const perCpCount = { CP1: 5, CP2: 6, CP3: 4, CP4: 5, CP5: 4, CP6: 5, CP7: 6, EP1: 5, EP2: 4 };
      for (const cp of d.meta.cps) {
        const list = d.flashcards.filter(c => c.cp === cp.code);
        const n = perCpCount[cp.code] || 4;
        list.slice(0, n).forEach(c => { cards[c.uid] = "mastered"; });
        if (list[n]) cards[list[n].uid] = "learning";
      }
      const compares = {};
      d.compares.slice(0, 8).forEach(x => { compares[x.uid] = true; });
      const traps = {};
      d.traps.slice(0, 5).forEach(x => { traps[x.uid] = { text: "Revised", done: true }; });
      const drills = {};
      d.drills.slice(0, 4).forEach(x => { drills[x.uid] = { text: "Revised", done: true }; });
      const payload = {
        cards, compares, drills, traps, upgrades: {}, workouts: {},
        notesRead: { "ep1-overview": true, "ep2-overview": true },
        photoId: {},
        mc: { asked: 24, correct: 20, byTopic: {}, bySub: {}, wrongIds: [], seenIds: [] },
        theme: "light"
      };
      localStorage.setItem(key, JSON.stringify(payload));
    }""")
    auth_seeded = WORK_DIR / "auth_state_seeded.json"
    ctx.storage_state(path=str(auth_seeded))
    ctx.close()
    return auth_clean, auth_seeded


def record_live_scene(browser, base_url: str, auth_file: Path, scene_id: str, choreo_fn):
    rec_dir = CLIPS_DIR / f"raw_{scene_id}"
    if rec_dir.exists():
        shutil.rmtree(rec_dir)
    rec_dir.mkdir(parents=True, exist_ok=True)

    ctx = browser.new_context(
        storage_state=str(auth_file),
        viewport={"width": 1440, "height": 810},
        device_scale_factor=1,
        record_video_dir=str(rec_dir),
        record_video_size={"width": 1440, "height": 810},
    )
    ctx.add_init_script(DEMO_CURSOR_INIT_JS)
    page = ctx.new_page()
    t_rec_start = time.monotonic()
    page.goto(base_url, wait_until="load")
    page.wait_for_selector("#appShell:not(.hidden)", timeout=15000)
    page.wait_for_function("() => window.GEO_DATA && Array.isArray(window.GEO_DATA.flashcards)", timeout=15000)
    page.wait_for_timeout(450)
    trim_start = max(0.35, round(time.monotonic() - t_rec_start, 2))

    choreo_fn(page)

    page.wait_for_timeout(600)
    video_path = page.video.path()
    page.close()
    ctx.close()
    return Path(video_path), trim_start


def choreo_s3_flashcards(page):
    # Show All Topics (144) -> EP1 (16) -> Booklet toggle -> Flip -> Mastered -> EP2 (16) -> Flip
    page.wait_for_timeout(900)
    demo_click(page, '.cp-chip[data-cp="EP1"]', 400, 900)
    demo_click(page, '.booklet-btn[data-booklet="eval"]', 380, 800)
    demo_click(page, '.booklet-btn[data-booklet="all"]', 360, 700)
    demo_click(page, '#activeFlashcard', 400, 2000)
    demo_click(page, '.rate-btn[data-rate="mastered"]', 360, 850)
    demo_click(page, '.cp-chip[data-cp="EP2"]', 400, 900)
    demo_click(page, '#activeFlashcard', 400, 2600)


def choreo_s4_mc(page):
    demo_click(page, '.mode-tab[data-mode="mc"]', 420, 700)
    page.wait_for_selector("#mcSourceSelect", state="visible", timeout=15000)
    page.wait_for_selector(".mc-opt-btn", state="visible", timeout=15000)
    page.wait_for_timeout(1600)

    # Filter to Official HKEAA
    demo_hover(page, '#mcSourceSelect', 450, 300)
    page.select_option("#mcSourceSelect", "official")
    page.wait_for_timeout(1600)

    # Answer first official question cleanly
    demo_click(page, '.mc-opt-btn', 480, 3200)
    smooth_scroll(page, None, 220, steps=12, step_ms=40)
    page.wait_for_timeout(1400)
    smooth_scroll(page, None, -220, steps=10, step_ms=35)
    demo_click(page, '#mcNextBtn', 420, 1500)
    demo_click(page, '#mcReportToggleBtn', 460, 2600)


def choreo_s5_notes(page):
    demo_click(page, '.mode-tab[data-mode="notes"]', 420, 700)
    page.wait_for_selector('.notes-mod-pill[data-note-mod="EP1"]', state="visible", timeout=12000)
    page.wait_for_timeout(1100)
    demo_click(page, '.notes-mod-pill[data-note-mod="EP1"]', 460, 900)
    demo_click(page, '.notes-toc-item[data-note-id="ep1-4-1-weathering"]', 460, 1100)
    page.wait_for_selector('img.note-zoom-img[src*="hk-geol-proc-p05-2"]', state="visible", timeout=12000)
    page.wait_for_timeout(700)

    # Open Lightbox on Buddha's Hand Rock (Po Toi Island - sheeting by pressure release)
    demo_click(page, 'img.note-zoom-img[src*="hk-geol-proc-p05-2"]', 500, 3200)
    demo_click(page, '#closeLightboxModal', 420, 800)

    # Switch to EP2 notes and mark read
    demo_click(page, '.notes-mod-pill[data-note-mod="EP2"]', 480, 1400)
    smooth_scroll(page, None, 320, steps=16, step_ms=45)
    page.wait_for_timeout(1400)
    demo_click(page, '#toggleNoteReadBtn', 440, 1200)


def choreo_s6_maps_scanner(page):
    demo_click(page, '.mode-tab[data-mode="maps"]', 380, 600)
    page.wait_for_selector('.map-card', state="visible", timeout=10000)
    page.wait_for_timeout(1700)
    smooth_scroll(page, None, 480, steps=18, step_ms=45)
    page.wait_for_timeout(1800)
    smooth_scroll(page, None, -480, steps=10, step_ms=35)

    demo_click(page, '.mode-tab[data-mode="scanner"]', 400, 700)
    page.wait_for_selector('.cp-chip[data-cp="CP2"]', state="visible", timeout=10000)
    page.wait_for_timeout(1200)
    demo_click(page, '.cp-chip[data-cp="CP2"]', 400, 1400)
    if page.locator('.sub-pill[data-subtopic="river"]').count() > 0:
        demo_click(page, '.sub-pill[data-subtopic="river"]', 360, 1500)
    demo_click(page, '.cp-chip[data-cp="ALL"]', 400, 2200)


def choreo_s7_skills(page):
    demo_click(page, '.mode-tab[data-mode="skills"]', 360, 600)
    page.wait_for_selector('.skills-subtab[data-skill-mode="photoid"]', state="visible", timeout=10000)
    demo_click(page, '.skills-subtab[data-skill-mode="photoid"]', 360, 900)
    page.wait_for_selector('.pid-mod-pill[data-pid-mod="EP1"]', state="visible", timeout=10000)
    demo_click(page, '.pid-mod-pill[data-pid-mod="EP1"]', 360, 750)
    demo_click(page, '#pidViewQuizBtn', 360, 900)
    page.wait_for_selector('.pid-choice-btn', state="visible", timeout=10000)
    demo_click(page, '.pid-choice-btn', 360, 2000)

    # Compare Pairs
    demo_click(page, '.skills-subtab[data-skill-mode="compare"]', 360, 800)
    page.wait_for_selector('.toggle-ans-btn', state="visible", timeout=10000)
    demo_click(page, '.toggle-ans-btn', 360, 1800)

    # Spot-the-Trap
    demo_click(page, '.skills-subtab[data-skill-mode="traps"]', 360, 750)
    page.wait_for_selector('.trap-input', state="visible", timeout=10000)
    demo_type(
        page,
        '.trap-input',
        "Volcanic tuff is more erosion-resistant and forms Tai Mo Shan; granite weathers deeply into lower hills.",
        delay_ms=16,
    )
    demo_click(page, '.reveal-model-btn', 340, 2600)


def choreo_s8_workouts_progress(page):
    demo_click(page, '.mode-tab[data-mode="skills"]', 320, 400)
    page.wait_for_selector('.skills-subtab[data-skill-mode="workouts"]', state="visible", timeout=10000)
    demo_click(page, '.skills-subtab[data-skill-mode="workouts"]', 340, 650)
    page.wait_for_selector('.timer-toggle-btn', state="visible", timeout=10000)
    demo_click(page, '.timer-toggle-btn', 320, 600)
    demo_type(page, '.wk-step-input', "Subduction -> melting -> composite volcano", delay_ms=16)
    if page.locator('.wk-check-input').count() >= 2:
        demo_click(page, '.wk-check-input >> nth=0', 260, 180)
        demo_click(page, '.wk-check-input >> nth=1', 260, 180)

    # Open Progress Ring Modal showing all 9 CP1-7 + EP1-2 bars
    demo_click(page, '#progressBtn', 380, 1200)
    page.wait_for_selector('#progressModal:not(.hidden)', timeout=8000)
    smooth_scroll(page, '#progressModalBody', 240, steps=12, step_ms=40)
    page.wait_for_timeout(1600)
    demo_click(page, '#closeProgressModal', 320, 450)

    # Toggle Dark Mode cleanly at end
    demo_click(page, '#themeToggle', 340, 2600)


def generate_ambient_pad_wav(out_loop_wav: Path, sr: int = 48000):
    """Synthesize a click-free 18.0s 4-chord ambient stereo loop (Cmaj9-Am9-Fmaj7-G6)."""
    cycle_sec = 18.0
    n_samples = int(cycle_sec * sr)
    chords = [
        [130.81, 196.00, 246.94, 293.66, 329.63],  # Cmaj9
        [110.00, 164.81, 246.94, 293.66, 392.00],  # Am9
        [87.31,  174.61, 220.00, 261.63, 329.63],  # Fmaj7
        [98.00,  196.00, 246.94, 293.66, 329.63],  # G6
    ]
    # Quantize every frequency & detune to an integer harmonic of 1/18.0 Hz so loop wraps seamlessly
    q_chords = [
        [round(f * cycle_sec) / cycle_sec for f in chord]
        for chord in chords
    ]
    bar_sec = cycle_sec / len(chords)

    lpf_l = 0.0
    lpf_r = 0.0
    alpha = 0.085
    two_pi = 2.0 * math.pi
    lfo_hz = 2.0 / cycle_sec

    with wave.open(str(out_loop_wav), "wb") as wf:
        wf.setnchannels(2)
        wf.setsampwidth(2)
        wf.setframerate(sr)

        buf = bytearray()
        chunk_frames = 8192
        for base_i in range(0, n_samples, chunk_frames):
            end_i = min(n_samples, base_i + chunk_frames)
            for i in range(base_i, end_i):
                t = i / sr
                chord_pos = (t / bar_sec) % len(q_chords)
                idx0 = int(chord_pos) % len(q_chords)
                idx1 = (idx0 + 1) % len(q_chords)
                frac = chord_pos - int(chord_pos)
                cf_start = 0.72
                if frac > cf_start:
                    w1 = 0.5 - 0.5 * math.cos(math.pi * (frac - cf_start) / (1.0 - cf_start))
                else:
                    w1 = 0.0
                w0 = 1.0 - w1

                raw_l = 0.0
                raw_r = 0.0
                for c_idx, weight in ((idx0, w0), (idx1, w1)):
                    if weight <= 0.0:
                        continue
                    notes = q_chords[c_idx]
                    sl_c = 0.0
                    sr_c = 0.0
                    for k, f in enumerate(notes):
                        ph = two_pi * f * t + k * 0.7
                        v = 0.70 * math.sin(ph) + 0.14 * math.sin(2.0 * ph)
                        if k % 2 == 0:
                            sl_c += v * 1.04
                            sr_c += v * 0.96
                        else:
                            sl_c += v * 0.96
                            sr_c += v * 1.04
                    raw_l += weight * (sl_c / len(notes))
                    raw_r += weight * (sr_c / len(notes))

                lpf_l += alpha * (raw_l - lpf_l)
                lpf_r += alpha * (raw_r - lpf_r)

                breathe = 0.86 + 0.14 * math.sin(two_pi * lfo_hz * t)
                gain = 0.24 * breathe
                sl = max(-32767, min(32767, int(lpf_l * gain * 32767)))
                sr_i = max(-32767, min(32767, int(lpf_r * gain * 32767)))
                buf.extend(struct.pack("<hh", sl, sr_i))
            wf.writeframes(buf)
            buf.clear()


def composite_slide_clip(slide_png: Path, out_mp4: Path, dur: float):
    fade_out_st = max(0.0, dur - 0.35)
    vf = (
        f"scale=1920:1080:flags=lanczos,fps={FPS},format=yuv420p,"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out_st:.3f}:d=0.35"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(slide_png),
        "-vf", vf,
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-profile:v", "high", "-level:v", "4.1",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "15360", "-g", "60",
        "-an", str(out_mp4)
    ])


def composite_live_clip(frame_png: Path, raw_webm: Path, out_mp4: Path, trim_start: float, dur: float):
    fade_out_st = max(0.0, dur - 0.35)
    fc = (
        f"[0:v]scale=1920:1080:flags=lanczos,fps={FPS},format=rgba[bg];"
        f"[1:v]fps={FPS},scale=1440:810:flags=lanczos,"
        f"tpad=stop_mode=clone:stop_duration=8,trim=0:{dur:.3f},setpts=PTS-STARTPTS[vid];"
        f"[bg][vid]overlay=240:132:shortest=1,format=yuv420p,"
        f"fade=t=in:st=0:d=0.35,fade=t=out:st={fade_out_st:.3f}:d=0.35[v]"
    )
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-loop", "1", "-t", f"{dur:.3f}", "-i", str(frame_png),
        "-ss", f"{trim_start:.3f}", "-i", str(raw_webm),
        "-filter_complex", fc,
        "-map", "[v]", "-t", f"{dur:.3f}",
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "20",
        "-profile:v", "high", "-level:v", "4.1",
        "-pix_fmt", "yuv420p", "-r", str(FPS), "-video_track_timescale", "15360", "-g", "60",
        "-an", str(out_mp4)
    ])


def build_voice_track(scene_mp3s: list[tuple[Path, float]], out_voice_wav: Path):
    """Align each scene voiceover at +0.45s inside its scene slot and concatenate cleanly."""
    parts = []
    for idx, (mp3_path, scene_dur) in enumerate(scene_mp3s):
        slot_wav = AUDIO_DIR / f"slot_{idx}.wav"
        fc = (
            f"[0:a]aformat=sample_rates=48000:channel_layouts=stereo,"
            f"adelay=450|450,apad=whole_dur={scene_dur:.3f}[a]"
        )
        run_cmd([
            "ffmpeg", "-y", "-v", "error",
            "-i", str(mp3_path),
            "-filter_complex", fc,
            "-map", "[a]", "-t", f"{scene_dur:.3f}",
            "-c:a", "pcm_s16le", str(slot_wav)
        ])
        parts.append(slot_wav)

    concat_list = AUDIO_DIR / "voice_concat.txt"
    concat_list.write_text("\n".join(f"file '{p}'" for p in parts), encoding="utf-8")
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_list),
        "-c:a", "pcm_s16le", str(out_voice_wav)
    ])


def main():
    passcode = os.environ.get("GEO_PASSCODE") or (sys.argv[1] if len(sys.argv) > 1 else "")
    if not passcode:
        print("Error: set GEO_PASSCODE env var or pass passcode as argv[1].", file=sys.stderr)
        sys.exit(2)

    print("1/6 Preparing assets & QR code...", flush=True)
    ensure_directories_and_assets()

    print("2/6 Synthesizing UK male neural narration (edge-tts en-GB-RyanNeural)...", flush=True)
    scene_mp3s = []
    for sc in SCENES:
        mp3 = AUDIO_DIR / f"{sc['id']}.mp3"
        asyncio.run(synth_tts(sc["narration"], mp3))
        vdur = ffprobe_duration(mp3)
        sdur = max(sc["min_dur"], round(vdur + 1.25, 2))
        sc["voice_dur"] = vdur
        sc["dur"] = sdur
        scene_mp3s.append((mp3, sdur))
        print(f"    - {sc['id']}: voice={vdur:.2f}s -> scene={sdur:.2f}s", flush=True)

    total_dur = round(sum(sc["dur"] for sc in SCENES), 3)
    print(f"    Total target runtime: {total_dur:.2f}s ({int(total_dur // 60)}m {round(total_dur % 60):02d}s)", flush=True)

    server, port = start_local_server()
    base_url = f"http://127.0.0.1:{port}/"
    print(f"3/6 Pre-authenticating local hub at {base_url} & capturing live Playwright scenes...", flush=True)

    try:
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=True)
            auth_clean, auth_seeded = prepare_auth_states(browser, base_url, passcode)

            slide_ctx = browser.new_context(viewport={"width": 1920, "height": 1080}, device_scale_factor=1)
            slide_page = slide_ctx.new_page()

            poster_png = SLIDES_DIR / "poster_clean.png"
            render_html_to_png(slide_page, build_hero_html(None), "poster_clean.html", poster_png)
            Image.open(poster_png).convert("RGB").save(OUT_POSTER, "JPEG", quality=93, optimize=True)
            print(f"    Saved cover poster: {OUT_POSTER} ({OUT_POSTER.stat().st_size // 1024} KB)", flush=True)

            s1_png = SLIDES_DIR / "scene1.png"
            render_html_to_png(slide_page, build_hero_html(SCENES[0]["caption"]), "scene1.html", s1_png)

            s2_png = SLIDES_DIR / "scene2.png"
            render_html_to_png(slide_page, build_scene2_html(SCENES[1]["caption"]), "scene2.html", s2_png)

            s9_png = SLIDES_DIR / "scene9.png"
            render_html_to_png(slide_page, build_scene9_html(SCENES[8]["caption"]), "scene9.html", s9_png)

            frame_pngs = {}
            for sc in SCENES:
                if sc["kind"] == "live":
                    fp = FRAMES_DIR / f"frame_{sc['id']}.png"
                    render_html_to_png(
                        slide_page,
                        build_frame_html(sc["step_pill"], sc["headline"], sc["caption"]),
                        f"frame_{sc['id']}.html",
                        fp,
                    )
                    frame_pngs[sc["id"]] = fp

            slide_ctx.close()

            choreo_map = {
                "s3": (auth_clean, choreo_s3_flashcards),
                "s4": (auth_clean, choreo_s4_mc),
                "s5": (auth_clean, choreo_s5_notes),
                "s6": (auth_clean, choreo_s6_maps_scanner),
                "s7": (auth_clean, choreo_s7_skills),
                "s8": (auth_seeded, choreo_s8_workouts_progress),
            }
            recorded = {}
            for sid, (af, fn) in choreo_map.items():
                print(f"    Recording live UI clip: {sid} ...", flush=True)
                vid_path, trim_st = record_live_scene(browser, base_url, af, sid, fn)
                raw_dur = ffprobe_duration(vid_path)
                recorded[sid] = (vid_path, trim_st)
                print(f"      recorded raw={raw_dur:.2f}s (trim_start={trim_st:.2f}s)", flush=True)

            browser.close()
    finally:
        server.shutdown()

    print("4/6 Compositing 1080p scenes onto studio bezels...", flush=True)
    comp_clips = []
    slide_map = {"s1": s1_png, "s2": s2_png, "s9": s9_png}
    for sc in SCENES:
        out_clip = COMP_DIR / f"{sc['id']}.mp4"
        if sc["kind"] == "slide":
            composite_slide_clip(slide_map[sc["id"]], out_clip, sc["dur"])
        else:
            raw_webm, trim_st = recorded[sc["id"]]
            composite_live_clip(frame_pngs[sc["id"]], raw_webm, out_clip, trim_st, sc["dur"])
        comp_clips.append(out_clip)
        print(f"    - composited {sc['id']}.mp4", flush=True)

    print("5/6 Building warm ambient chord loop & mastering voiceover...", flush=True)
    voice_wav = AUDIO_DIR / "voice_master.wav"
    pad_loop_wav = AUDIO_DIR / "ambient_loop.wav"
    mix_wav = AUDIO_DIR / "final_audio.wav"
    build_voice_track(scene_mp3s, voice_wav)
    generate_ambient_pad_wav(pad_loop_wav)

    fade_out_st = max(0.0, total_dur - 2.5)
    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-i", str(voice_wav),
        "-stream_loop", "-1", "-i", str(pad_loop_wav),
        "-filter_complex",
        f"[0:a]dynaudnorm=f=180:g=11:p=0.90[vnorm];"
        f"[1:a]atrim=0:{total_dur:.3f},afade=t=in:st=0:d=1.5,afade=t=out:st={fade_out_st:.3f}:d=2.5,volume=0.14[pad];"
        f"[vnorm][pad]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]",
        "-map", "[aout]", "-t", f"{total_dur:.3f}",
        "-c:a", "pcm_s16le", str(mix_wav)
    ])

    print("6/6 Muxing final media/study-guide.mp4 (1080p H.264 + AAC + faststart)...", flush=True)
    concat_vid = COMP_DIR / "vid_concat.txt"
    concat_vid.write_text("\n".join(f"file '{c}'" for c in comp_clips), encoding="utf-8")

    run_cmd([
        "ffmpeg", "-y", "-v", "error",
        "-f", "concat", "-safe", "0", "-i", str(concat_vid),
        "-i", str(mix_wav),
        "-map", "0:v:0", "-map", "1:a:0",
        "-c:v", "copy",
        "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2",
        "-movflags", "+faststart", "-shortest", str(OUT_VIDEO)
    ])

    final_dur = ffprobe_duration(OUT_VIDEO)
    mins = int(final_dur // 60)
    secs = int(round(final_dur % 60))
    if secs == 60:
        mins += 1
        secs = 0
    size_mb = OUT_VIDEO.stat().st_size / (1024 * 1024)
    print(f"DONE: {OUT_VIDEO} -> duration={final_dur:.2f}s ({mins}m {secs:02d}s), size={size_mb:.2f} MB")


if __name__ == "__main__":
    main()
