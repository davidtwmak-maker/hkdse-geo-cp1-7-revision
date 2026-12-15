#!/usr/bin/env python3
"""Idempotently generate CP7 UHI causes/measures SVGs and upgrade note cp7-7-12-uhi."""

from html import escape
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
NOTES_DIR = ROOT / "notes"
ASSETS_DIR = NOTES_DIR / "assets"
CP7_ASSETS = ASSETS_DIR / "cp7"

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Noto Sans TC', sans-serif"

PALETTE = {
    "bg": "#ffffff",
    "panel": "#f8fafc",
    "border": "#cbd5e1",
    "navy": "#1b365d",
    "ink": "#1e293b",
    "muted": "#64748b",
    "cp7": "#0369a1",
    "blue": "#1d4ed8",
    "blue_soft": "#dbeafe",
    "teal": "#0f766e",
    "teal_soft": "#ccfbf1",
    "green": "#15803d",
    "green_soft": "#dcfce7",
    "amber": "#b45309",
    "amber_soft": "#fef3c7",
    "red": "#b91c1c",
    "red_soft": "#fee2e2",
    "slate": "#475569",
    "slate_dark": "#334155",
}


class _PlainTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []

    def handle_data(self, data):
        if data:
            self.parts.append(data)

    def get_text(self):
        return re.sub(r"\s+", " ", " ".join(self.parts)).strip()


def html_to_plain(raw_html: str) -> str:
    parser = _PlainTextExtractor()
    parser.feed(raw_html)
    parser.close()
    return parser.get_text()


def svg_wrap(w, h, title, subtitle, source, body, accent=PALETTE["cp7"]):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img" aria-label="{escape(title)}">
  <defs>
    <marker id="arr-navy" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,1 L9,5 L0,9 z" fill="{PALETTE['navy']}"/>
    </marker>
    <marker id="arr-blue" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,1 L9,5 L0,9 z" fill="{PALETTE['blue']}"/>
    </marker>
    <marker id="arr-red" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,1 L9,5 L0,9 z" fill="{PALETTE['red']}"/>
    </marker>
    <marker id="arr-green" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,1 L9,5 L0,9 z" fill="{PALETTE['green']}"/>
    </marker>
    <marker id="arr-amber" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,1 L9,5 L0,9 z" fill="{PALETTE['amber']}"/>
    </marker>
    <marker id="arr-teal" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,1 L9,5 L0,9 z" fill="{PALETTE['teal']}"/>
    </marker>
  </defs>
  <rect width="{w}" height="{h}" rx="12" fill="{PALETTE['bg']}" stroke="{PALETTE['border']}" stroke-width="1.5"/>
  <rect x="0" y="0" width="{w}" height="6" rx="3" fill="{accent}"/>
  <text x="28" y="34" font-family="{FONT}" font-size="18" font-weight="700" fill="{PALETTE['navy']}">{escape(title)}</text>
  <text x="28" y="54" font-family="{FONT}" font-size="12.5" fill="{PALETTE['muted']}">{escape(subtitle)}</text>
  <line x1="28" y1="66" x2="{w - 28}" y2="66" stroke="{PALETTE['border']}" stroke-width="1"/>
  {body}
  <line x1="28" y1="{h - 32}" x2="{w - 28}" y2="{h - 32}" stroke="{PALETTE['border']}" stroke-width="1"/>
  <text x="28" y="{h - 13}" font-family="{FONT}" font-size="11" fill="{PALETTE['muted']}">Source: {escape(source)}</text>
</svg>
'''


def build_svg_uhi_causes():
    body = f'''
    <!-- LEFT PANEL: RURAL COOLER BASELINE -->
    <rect x="28" y="78" width="430" height="342" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}" stroke-width="1.2"/>
    <rect x="28" y="78" width="430" height="34" rx="10" fill="{PALETTE['green_soft']}"/>
    <rect x="28" y="100" width="430" height="12" fill="{PALETTE['green_soft']}"/>
    <text x="243" y="100" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['green']}">A. Rural Vegetated Surface (e.g. Ta Kwu Ling Baseline)</text>

    <!-- Open sky + SVF indicator -->
    <rect x="42" y="122" width="402" height="196" rx="8" fill="#f0f9ff" stroke="#e2e8f0"/>
    <rect x="294" y="130" width="140" height="24" rx="12" fill="#ffffff" stroke="#bbf7d0"/>
    <text x="364" y="146" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['green']}">High Sky View Factor</text>

    <!-- Sun & incoming SW -->
    <circle cx="76" cy="146" r="14" fill="#fbbf24" stroke="#d97706" stroke-width="1.2"/>
    <line x1="90" y1="158" x2="140" y2="206" stroke="{PALETTE['amber']}" stroke-width="2.5" marker-end="url(#arr-amber)"/>
    <rect x="46" y="176" width="60" height="16" rx="4" fill="#ffffff" opacity="0.9"/>
    <text x="76" y="188" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['amber']}">SW solar</text>
    <!-- Reflected SW -->
    <line x1="152" y1="208" x2="192" y2="156" stroke="{PALETTE['amber']}" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#arr-amber)"/>
    <text x="200" y="146" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['amber']}">Albedo 0.18–0.25</text>

    <!-- Free Wind Flow -->
    <line x1="56" y1="224" x2="424" y2="224" stroke="{PALETTE['blue']}" stroke-width="2.4" marker-end="url(#arr-blue)"/>
    <rect x="168" y="212" width="146" height="18" rx="9" fill="#ffffff" stroke="#bfdbfe"/>
    <text x="241" y="225" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['blue']}">Free Breeze Ventilation</text>

    <!-- Evapotranspiration arrows -->
    <line x1="100" y1="260" x2="100" y2="234" stroke="{PALETTE['teal']}" stroke-width="2.4" marker-end="url(#arr-teal)"/>
    <line x1="258" y1="292" x2="258" y2="270" stroke="{PALETTE['teal']}" stroke-width="2.4" marker-end="url(#arr-teal)"/>
    <rect x="192" y="244" width="132" height="20" rx="6" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}" stroke-width="0.8"/>
    <text x="258" y="258" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">Evapotranspiration (LE ↑)</text>

    <!-- Night-time Longwave escape -->
    <line x1="358" y1="286" x2="358" y2="164" stroke="{PALETTE['red']}" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arr-red)"/>
    <line x1="378" y1="286" x2="378" y2="164" stroke="{PALETTE['red']}" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arr-red)"/>
    <rect x="316" y="182" width="118" height="30" rx="6" fill="#ffffff" stroke="#fecaca"/>
    <text x="375" y="195" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['red']}">Night LW ↑</text>
    <text x="375" y="207" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['ink']}">escapes to space</text>

    <!-- Ground soil + trees + cottage -->
    <rect x="42" y="294" width="402" height="24" fill="#bbf7d0"/>
    <rect x="42" y="308" width="402" height="10" rx="4" fill="#a16207" opacity="0.35"/>
    <line x1="42" y1="294" x2="444" y2="294" stroke="{PALETTE['green']}" stroke-width="2"/>
    <!-- Left trees -->
    <rect x="96" y="280" width="7" height="15" fill="#78350f"/>
    <circle cx="100" cy="268" r="16" fill="#16a34a"/>
    <circle cx="84" cy="274" r="12" fill="#22c55e"/>
    <circle cx="116" cy="274" r="12" fill="#15803d"/>
    <!-- Small rural cottage -->
    <rect x="150" y="276" width="28" height="18" fill="#e2e8f0" stroke="#64748b"/>
    <polygon points="146,276 164,264 182,276" fill="#94a3b8"/>
    <!-- Right shrubs -->
    <rect x="404" y="282" width="6" height="12" fill="#78350f"/>
    <circle cx="407" cy="272" r="14" fill="#16a34a"/>
    <text x="243" y="306" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#14532d">Moist Soil &amp; Vegetation Cover (Low Thermal Mass)</text>

    <!-- Rural Summary Box -->
    <rect x="42" y="328" width="402" height="82" rx="8" fill="#f0fdf4" stroke="#86efac"/>
    <text x="56" y="346" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['green']}">Why Rural Areas Stay Cooler:</text>
    <text x="56" y="364" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• Dominant latent heat cooling (LE ↑) from plants &amp; wet soil</text>
    <text x="56" y="381" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• Open sky (high SVF) allows fast night-time radiation cooling</text>
    <text x="56" y="398" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• Minimal waste heat &amp; open wind flow disperse warm air</text>

    <!-- RIGHT PANEL: DENSE URBAN STREET CANYON -->
    <rect x="478" y="78" width="454" height="342" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}" stroke-width="1.2"/>
    <rect x="478" y="78" width="454" height="34" rx="10" fill="{PALETTE['red_soft']}"/>
    <rect x="478" y="100" width="454" height="12" fill="{PALETTE['red_soft']}"/>
    <text x="705" y="100" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['red']}">B. Dense High-Rise Street Canyon (Mong Kok / Waterfront Core)</text>

    <!-- Canyon scene container -->
    <rect x="492" y="122" width="426" height="196" rx="8" fill="#fefce8" stroke="#e2e8f0"/>
    <!-- Pollutant Haze Layer -->
    <rect x="496" y="126" width="418" height="22" rx="6" fill="#cbd5e1" opacity="0.65"/>
    <text x="705" y="141" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['slate_dark']}">Urban Haze &amp; Aerosols absorb/re-emit outgoing LW radiation</text>

    <!-- Left Screen Building (Wall Effect) -->
    <rect x="556" y="168" width="52" height="130" fill="#475569" stroke="#1e293b"/>
    <rect x="564" y="178" width="11" height="13" fill="#94a3b8"/>
    <rect x="585" y="178" width="11" height="13" fill="#94a3b8"/>
    <rect x="564" y="200" width="11" height="13" fill="#94a3b8"/>
    <rect x="585" y="200" width="11" height="13" fill="#94a3b8"/>
    <rect x="564" y="222" width="11" height="13" fill="#94a3b8"/>
    <rect x="585" y="222" width="11" height="13" fill="#94a3b8"/>
    <rect x="564" y="244" width="11" height="13" fill="#94a3b8"/>
    <rect x="585" y="244" width="11" height="13" fill="#94a3b8"/>
    <text x="582" y="278" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="#ffffff">Screen</text>
    <text x="582" y="289" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="#ffffff">Tower</text>

    <!-- Sea Breeze Deflected cleanly OVER Screen Tower -->
    <line x1="496" y1="214" x2="550" y2="214" stroke="{PALETTE['blue']}" stroke-width="2.5" marker-end="url(#arr-blue)"/>
    <path d="M 544 214 Q 546 154, 616 154" fill="none" stroke="{PALETTE['blue']}" stroke-width="2.2" marker-end="url(#arr-blue)"/>
    <rect x="496" y="224" width="56" height="40" rx="5" fill="#ffffff" stroke="#bfdbfe"/>
    <text x="524" y="238" text-anchor="middle" font-family="{FONT}" font-size="9.2" font-weight="700" fill="{PALETTE['blue']}">Wall</text>
    <text x="524" y="249" text-anchor="middle" font-family="{FONT}" font-size="9.2" font-weight="700" fill="{PALETTE['blue']}">Effect</text>
    <text x="524" y="259" text-anchor="middle" font-family="{FONT}" font-size="8.2" fill="{PALETTE['ink']}">wind shadow</text>

    <!-- Right High-Rise Tower -->
    <rect x="748" y="156" width="58" height="142" fill="#334155" stroke="#1e293b"/>
    <rect x="758" y="166" width="13" height="14" fill="#94a3b8"/>
    <rect x="780" y="166" width="13" height="14" fill="#94a3b8"/>
    <rect x="758" y="190" width="13" height="14" fill="#94a3b8"/>
    <rect x="780" y="190" width="13" height="14" fill="#94a3b8"/>
    <rect x="758" y="214" width="13" height="14" fill="#94a3b8"/>
    <rect x="780" y="214" width="13" height="14" fill="#94a3b8"/>
    <rect x="758" y="238" width="13" height="14" fill="#94a3b8"/>
    <rect x="780" y="238" width="13" height="14" fill="#94a3b8"/>
    <text x="777" y="274" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="#ffffff">Concrete</text>
    <text x="777" y="286" text-anchor="middle" font-family="{FONT}" font-size="9" fill="#fde68a">High Mass</text>

    <!-- Far Right Tower & Labels -->
    <rect x="824" y="172" width="76" height="126" fill="#475569" stroke="#1e293b"/>
    <rect x="832" y="182" width="60" height="106" rx="4" fill="#f8fafc" opacity="0.95"/>
    <text x="862" y="198" text-anchor="middle" font-family="{FONT}" font-size="9.8" font-weight="700" fill="{PALETTE['red']}">Key Ratios:</text>
    <text x="862" y="215" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['ink']}">• High H/W</text>
    <text x="862" y="229" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['ink']}">• Low SVF</text>
    <text x="862" y="246" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['amber']}">• Albedo</text>
    <text x="862" y="259" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['ink']}">0.05–0.15</text>
    <text x="862" y="275" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['teal']}">• LE ↓↓</text>

    <!-- Trapped Multiple Reflections inside Street Canyon -->
    <line x1="652" y1="154" x2="624" y2="206" stroke="{PALETTE['amber']}" stroke-width="2" marker-end="url(#arr-amber)"/>
    <line x1="624" y1="206" x2="742" y2="226" stroke="{PALETTE['red']}" stroke-width="2" marker-end="url(#arr-red)"/>
    <line x1="742" y1="226" x2="616" y2="246" stroke="{PALETTE['red']}" stroke-width="2" marker-end="url(#arr-red)"/>
    <rect x="626" y="168" width="110" height="30" rx="5" fill="#ffffff" stroke="#fca5a5"/>
    <text x="681" y="181" text-anchor="middle" font-family="{FONT}" font-size="9.8" font-weight="700" fill="{PALETTE['red']}">Trapped SW &amp; LW</text>
    <text x="681" y="193" text-anchor="middle" font-family="{FONT}" font-size="9" fill="{PALETTE['ink']}">Multiple wall reflections</text>

    <!-- Projecting A/C units + Traffic heat -->
    <rect x="608" y="218" width="10" height="10" fill="#dc2626"/>
    <rect x="738" y="204" width="10" height="10" fill="#dc2626"/>
    <rect x="658" y="284" width="38" height="11" rx="3" fill="#b91c1c"/>
    <circle cx="666" cy="296" r="3" fill="#1e293b"/>
    <circle cx="688" cy="296" r="3" fill="#1e293b"/>
    <line x1="677" y1="282" x2="677" y2="270" stroke="{PALETTE['red']}" stroke-width="2" marker-end="url(#arr-red)"/>
    <rect x="620" y="250" width="116" height="18" rx="4" fill="#fee2e2" stroke="#fca5a5"/>
    <text x="678" y="262" text-anchor="middle" font-family="{FONT}" font-size="9.2" font-weight="700" fill="{PALETTE['red']}">Waste Heat (A/C+Traffic)</text>

    <!-- Asphalt Canyon Road -->
    <rect x="492" y="298" width="426" height="20" rx="4" fill="{PALETTE['slate_dark']}"/>
    <text x="705" y="312" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="#ffffff">Impermeable Asphalt &amp; Concrete (Stores Daytime Heat → Night Release)</text>

    <!-- Urban Summary Box -->
    <rect x="492" y="328" width="426" height="82" rx="8" fill="#fff1f2" stroke="#fca5a5"/>
    <text x="506" y="346" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Five UHI Causes (In Exam Priority Order):</text>
    <text x="506" y="364" font-family="{FONT}" font-size="10.6" fill="{PALETTE['ink']}">1. Less vegetation (LE ↓ → H ↑)   2. Low albedo &amp; high thermal mass</text>
    <text x="506" y="381" font-family="{FONT}" font-size="10.6" fill="{PALETTE['ink']}">3. Street canyon (H/W ↑, SVF ↓) &amp; HK wall effect blocking sea breezes</text>
    <text x="506" y="398" font-family="{FONT}" font-size="10.6" fill="{PALETTE['ink']}">4. Anthropogenic heat (A/C, traffic)   5. Urban haze trapping LW</text>

    <!-- BOTTOM CALLOUT STRIP: A/C POSITIVE FEEDBACK LOOP -->
    <rect x="28" y="432" width="904" height="64" rx="10" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.2"/>
    <text x="44" y="458" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">Reinforcing A/C</text>
    <text x="44" y="476" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">Feedback Loop:</text>

    <rect x="176" y="444" width="160" height="40" rx="8" fill="#ffffff" stroke="{PALETTE['red']}"/>
    <text x="256" y="462" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">1. Urban Heat Surges</text>
    <text x="256" y="476" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">Hotter streets &amp; nights</text>

    <line x1="338" y1="464" x2="360" y2="464" stroke="{PALETTE['amber']}" stroke-width="2.2" marker-end="url(#arr-amber)"/>

    <rect x="364" y="444" width="164" height="40" rx="8" fill="#ffffff" stroke="{PALETTE['amber']}"/>
    <text x="446" y="462" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['amber']}">2. Higher A/C Demand</text>
    <text x="446" y="476" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">Homes &amp; offices cool more</text>

    <line x1="530" y1="464" x2="552" y2="464" stroke="{PALETTE['amber']}" stroke-width="2.2" marker-end="url(#arr-amber)"/>

    <rect x="556" y="444" width="176" height="40" rx="8" fill="#ffffff" stroke="{PALETTE['amber']}"/>
    <text x="644" y="462" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['amber']}">3. Exhaust Heat + CO₂</text>
    <text x="644" y="476" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">Condensers + power plants</text>

    <line x1="734" y1="464" x2="756" y2="464" stroke="{PALETTE['red']}" stroke-width="2.2" marker-end="url(#arr-red)"/>

    <rect x="760" y="444" width="156" height="40" rx="8" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}"/>
    <text x="838" y="462" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">4. Stronger UHI Loop</text>
    <text x="838" y="476" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">+ Global climate forcing</text>
    '''
    out = svg_wrap(
        960,
        540,
        "Urban Heat Island (UHI) Causes: Energy Budget & Street-Canyon Physics",
        "Comparing rural vegetated land (Ta Kwu Ling) with Hong Kong's dense high-rise core (Mong Kok / Tsuen Wan)",
        "HKDSE Geography CP4/CP7 & Hong Kong Observatory Urban Climate Records",
        body,
        PALETTE["cp7"],
    )
    ET.fromstring(out)
    return out


def build_svg_uhi_measures():
    body = f'''
    <!-- TOP CROSS-SECTION SCHEMATIC: CLIMATE-RESILIENT HK TRANSECT -->
    <rect x="28" y="76" width="904" height="184" rx="10" fill="#f0f9ff" stroke="{PALETTE['border']}" stroke-width="1.2"/>
    <text x="44" y="96" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Integrated Waterfront-to-Inland Urban Cooling Design (Hong Kong Kai Tak &amp; West Kowloon Model)</text>

    <!-- Sea breeze flow across stepped profile + AVA breezeway -->
    <path d="M 52 178 Q 140 160, 250 144 Q 360 132, 488 128" fill="none" stroke="{PALETTE['blue']}" stroke-width="2.6" marker-end="url(#arr-blue)"/>
    <rect x="112" y="106" width="188" height="30" rx="6" fill="#ffffff" stroke="#93c5fd"/>
    <text x="206" y="119" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['blue']}">Sea Breeze Enters Unblocked</text>
    <text x="206" y="131" text-anchor="middle" font-family="{FONT}" font-size="9.2" fill="{PALETTE['ink']}">Stepped Heights + AVA Breezeway</text>

    <!-- Waterfront promenade & Stepped buildings -->
    <rect x="126" y="206" width="796" height="10" fill="#cbd5e1"/>
    <!-- Low waterfront pavilion -->
    <rect x="138" y="182" width="44" height="24" fill="#94a3b8" stroke="#475569"/>
    <text x="160" y="197" text-anchor="middle" font-family="{FONT}" font-size="9" font-weight="700" fill="#ffffff">Low</text>
    <!-- Mid-rise stepped tower -->
    <rect x="196" y="156" width="50" height="50" fill="#64748b" stroke="#334155"/>
    <text x="221" y="183" text-anchor="middle" font-family="{FONT}" font-size="9" font-weight="700" fill="#ffffff">Medium</text>

    <!-- Urban Park + Woodland + Revitalised River -->
    <rect x="266" y="198" width="128" height="8" fill="#4ade80"/>
    <circle cx="288" cy="186" r="14" fill="#16a34a"/>
    <circle cx="312" cy="182" r="16" fill="#15803d"/>
    <circle cx="338" cy="187" r="13" fill="#22c55e"/>
    <text x="314" y="154" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['green']}">Urban Park &amp; Trees</text>
    <line x1="366" y1="188" x2="366" y2="152" stroke="{PALETTE['teal']}" stroke-width="1.8" marker-end="url(#arr-teal)"/>
    <text x="378" y="164" font-family="{FONT}" font-size="9" font-weight="700" fill="{PALETTE['teal']}">LE ↑</text>

    <!-- Revitalised River Channel -->
    <polygon points="396,206 408,220 456,220 468,206" fill="#38bdf8" stroke="#0284c7"/>
    <text x="432" y="184" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['cp7']}">Revitalised</text>
    <text x="432" y="196" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['cp7']}">River (Blue)</text>

    <!-- Stepped Tower with Street Setback, Green Roof & Vertical Greening -->
    <rect x="494" y="130" width="66" height="76" fill="#475569" stroke="#1e293b"/>
    <rect x="494" y="124" width="66" height="7" rx="2" fill="#16a34a"/>
    <rect x="494" y="140" width="8" height="58" fill="#22c55e"/>
    <text x="530" y="114" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['green']}">Green Roof + Wall</text>
    <text x="530" y="166" text-anchor="middle" font-family="{FONT}" font-size="9" font-weight="700" fill="#ffffff">Setback</text>

    <!-- Building Separation Wind Gap -->
    <line x1="598" y1="196" x2="598" y2="148" stroke="{PALETTE['blue']}" stroke-width="2" marker-end="url(#arr-blue)"/>
    <text x="598" y="126" text-anchor="middle" font-family="{FONT}" font-size="9" font-weight="700" fill="{PALETTE['blue']}">Building</text>
    <text x="598" y="137" text-anchor="middle" font-family="{FONT}" font-size="9" font-weight="700" fill="{PALETTE['blue']}">Gap</text>

    <!-- Tall Inland Tower with Cool Reflective High-Albedo Roof -->
    <rect x="636" y="116" width="80" height="90" fill="#334155" stroke="#1e293b"/>
    <rect x="636" y="112" width="80" height="6" rx="2" fill="#e0f2fe" stroke="#0284c7"/>
    <line x1="696" y1="110" x2="722" y2="88" stroke="{PALETTE['amber']}" stroke-width="2" marker-end="url(#arr-amber)"/>
    <text x="742" y="108" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['amber']}">Cool High-Albedo Roof (SW ↑)</text>
    <text x="676" y="164" text-anchor="middle" font-family="{FONT}" font-size="9.2" font-weight="700" fill="#ffffff">BEAM Plus</text>
    <text x="676" y="177" text-anchor="middle" font-family="{FONT}" font-size="9" fill="#cbd5e1">Passive Design</text>

    <!-- EV / Permeable Street & Health Alert Shelter Right -->
    <rect x="744" y="174" width="162" height="32" rx="6" fill="#ffffff" stroke="{PALETTE['teal']}"/>
    <text x="825" y="188" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['teal']}">EV Transit + HKO Heat Alerts</text>
    <text x="825" y="200" text-anchor="middle" font-family="{FONT}" font-size="9" fill="{PALETTE['ink']}">Cool Shelters &amp; Labour Rests</text>

    <!-- Victoria Harbour left & Underground District Cooling System Pipe -->
    <rect x="34" y="206" width="92" height="46" rx="4" fill="#7dd3fc"/>
    <line x1="34" y1="206" x2="126" y2="206" stroke="#0284c7" stroke-width="2"/>
    <text x="80" y="224" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#0c4a6e">Harbour</text>
    <rect x="126" y="220" width="796" height="32" rx="6" fill="#e2e8f0"/>
    <path d="M 88 232 L 88 238 L 676 238 L 676 206" fill="none" stroke="#0284c7" stroke-width="4"/>
    <rect x="212" y="226" width="460" height="20" rx="5" fill="#ffffff" stroke="#0284c7"/>
    <text x="442" y="240" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="#0369a1">Underground Seawater-Cooled District Cooling System (DCS): Cuts Street A/C Waste Heat</text>

    <!-- THREE-SCALE EVALUATION CARDS -->
    <!-- Card 1: City-Scale Urban Form -->
    <rect x="28" y="272" width="292" height="244" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}" stroke-width="1.2"/>
    <rect x="28" y="272" width="292" height="40" rx="10" fill="{PALETTE['blue_soft']}"/>
    <rect x="28" y="298" width="292" height="14" fill="{PALETTE['blue_soft']}"/>
    <text x="42" y="290" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">1. City-Scale Urban Form</text>
    <text x="42" y="305" font-family="{FONT}" font-size="10.5" fill="{PALETTE['navy']}">Targets: Canyon Trapping &amp; Wall Effect</text>

    <text x="42" y="330" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• Air Ventilation Assessment (AVA)</text>
    <text x="50" y="345" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Mandatory for major sites (Kai Tak, WKCD)</text>
    <text x="42" y="365" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• Stepped Heights &amp; Breezeways</text>
    <text x="50" y="380" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Low coastal blocks guide sea breeze inland</text>
    <text x="42" y="400" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• SBDG Setbacks &amp; Building Gaps</text>
    <text x="50" y="415" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Avoids long screen towers; widens streets</text>

    <rect x="40" y="432" width="268" height="72" rx="7" fill="#eff6ff" stroke="#93c5fd"/>
    <text x="50" y="449" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['blue']}">Limitations in Hong Kong:</text>
    <text x="50" y="465" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">Slowest &amp; costliest; hard to retrofit dense old</text>
    <text x="50" y="479" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">districts (Mong Kok); lowers flat/floor yield</text>
    <text x="50" y="493" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">per scarce urban site.</text>

    <!-- Card 2: Blue-Green & Surface Albedo -->
    <rect x="334" y="272" width="292" height="244" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}" stroke-width="1.2"/>
    <rect x="334" y="272" width="292" height="40" rx="10" fill="{PALETTE['green_soft']}"/>
    <rect x="334" y="298" width="292" height="14" fill="{PALETTE['green_soft']}"/>
    <text x="348" y="290" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['green']}">2. Blue-Green &amp; High Albedo</text>
    <text x="348" y="305" font-family="{FONT}" font-size="10.5" fill="{PALETTE['navy']}">Targets: Low ET, Solar Gain &amp; Heat Mass</text>

    <text x="348" y="330" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• Linked Parks &amp; Street Greening</text>
    <text x="356" y="345" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">WKCD Art Park, CIC-Zero Carbon Park, GMPs</text>
    <text x="348" y="365" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• Green Roofs, Walls &amp; Blue Rivers</text>
    <text x="356" y="380" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Evapotranspiration + shade (Kai Tak River)</text>
    <text x="348" y="400" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• Cool Roofs &amp; Permeable Paving</text>
    <text x="356" y="415" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Reflects SW; cuts surface storage cheaply</text>

    <rect x="346" y="432" width="268" height="72" rx="7" fill="#f0fdf4" stroke="#86efac"/>
    <text x="356" y="449" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['green']}">Limitations in Hong Kong:</text>
    <text x="356" y="465" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">Severe land competition; small isolated parks</text>
    <text x="356" y="479" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">face the "green island effect"; old tong lau roof-</text>
    <text x="356" y="493" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">load limits; humid summer air reduces ET rate.</text>

    <!-- Card 3: Energy & Health Adaptation -->
    <rect x="640" y="272" width="292" height="244" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}" stroke-width="1.2"/>
    <rect x="640" y="272" width="292" height="40" rx="10" fill="{PALETTE['teal_soft']}"/>
    <rect x="640" y="298" width="292" height="14" fill="{PALETTE['teal_soft']}"/>
    <text x="654" y="290" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['teal']}">3. Waste Heat &amp; Health Systems</text>
    <text x="654" y="305" font-family="{FONT}" font-size="10.5" fill="{PALETTE['navy']}">Targets: Anthropogenic Heat &amp; Mortality</text>

    <text x="654" y="330" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• District Cooling Systems (DCS)</text>
    <text x="662" y="345" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Kai Tak DCS (~35% less power; zero street heat)</text>
    <text x="654" y="365" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• BEAM Plus &amp; Clean Transport</text>
    <text x="662" y="380" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Shading, low-emissivity glass, MTR &amp; EV buses</text>
    <text x="654" y="400" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['ink']}">• Heat Alerts &amp; Cool Shelters</text>
    <text x="662" y="415" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">HKO Hot Night warnings &amp; Labour heat rules</text>

    <rect x="652" y="432" width="268" height="72" rx="7" fill="#f0fdfa" stroke="#5eead4"/>
    <text x="662" y="449" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">Limitations in Hong Kong:</text>
    <text x="662" y="465" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">DCS needs costly underground pipes (suits new</text>
    <text x="662" y="479" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">areas like Kai Tak / NDAs); warnings cut deaths</text>
    <text x="662" y="493" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">but leave the physical UHI unmitigated.</text>
    '''
    out = svg_wrap(
        960,
        560,
        "Hong Kong Urban Heat Island (UHI) Mitigation & Adaptation Measures",
        "Three-scale strategy linking each urban-planning, blue-green, building, and health measure to the UHI cause it targets",
        "HKDSE Geography CP4/CP7 · Planning Department (AVA/SBDG) · EMSD (Kai Tak DCS) · Hong Kong Observatory",
        body,
        PALETTE["teal"],
    )
    ET.fromstring(out)
    return out


UPGRADED_HTML = '''<div class="note-callout note-callout-exam"><div class="note-callout-title">Why this is on the paper</div><div class="note-callout-body"><p>This is where <strong>CP7 (Climate Change)</strong> and <strong>CP4 (Building a Sustainable City)</strong> meet, and examiners reward candidates who link <strong>urban form and surface energy balance</strong> to climate physics and Hong Kong planning policy. Write this distinction in your opening line: the <strong>Urban Heat Island (UHI) effect is a local modification of climate, not global warming and not the enhanced greenhouse effect</strong>.</p></div></div>

<h2>1. What the Urban Heat Island Is — and What It Is Not</h2>
<ul>
  <li><strong>Definition:</strong> The Urban Heat Island (UHI) effect is the condition in which built-up urban areas record noticeably higher air and surface temperatures than surrounding rural or vegetated non-urban areas (typically <strong>+2 °C to +5 °C</strong> in Hong Kong, reaching higher in calm street canyons).</li>
  <li><strong>UHI vs. Global Warming:</strong> UHI is a <strong>local, mesoscale</strong> phenomenon driven by built materials and urban geometry, whereas global warming is a <strong>planetary</strong> trend driven by rising atmospheric greenhouse gases (CO₂, CH₄, N₂O). Industrial cities had measurable UHIs long before modern global warming trends became prominent.</li>
  <li><strong>Additive Multiplier:</strong> <em>Global warming raises the regional background baseline; UHI adds a local heat surcharge on top of it</em>, causing steeper rises in Hong Kong&#x27;s Very Hot Days and Hot Nights than in rural New Territories stations.</li>
</ul>
<div class="note-table-wrap"><table class="note-table"><thead><tr><th>Dimension</th><th>Urban Heat Island (UHI) Effect</th><th>Enhanced Greenhouse Effect (Global Warming)</th></tr></thead><tbody><tr><td><strong>Spatial scale</strong></td><td><strong>Local / city scale</strong> (urban core vs. rural fringe, kilometres across)</td><td><strong>Global scale</strong> (whole lower atmosphere / troposphere)</td></tr><tr><td><strong>Primary physical mechanism</strong></td><td>Surface alteration (low evapotranspiration, low albedo, high heat capacity), street-canyon geometry &amp; waste heat</td><td>Rising greenhouse gases absorb and re-radiate outgoing longwave radiation back to Earth&#x27;s surface</td></tr><tr><td><strong>Peak contrast</strong></td><td>Strongest at <strong>night</strong>, in winter, and under calm, cloudless skies</td><td>Long-term multi-decade warming trend across seasons</td></tr><tr><td><strong>Interaction</strong></td><td>Compounds heatwaves &amp; night-time mortality on top of the warming baseline</td><td>Raises the baseline temperature that cities start from</td></tr></tbody></table></div>

<h2>2. Five Causes of the Urban Heat Island (Ranked by Mechanism)</h2>
<p>Top-band HKDSE answers name the <strong>urban energy-balance mechanism</strong> behind each cause rather than merely listing buildings or traffic. In surface energy terms (<em>Net Radiation = Latent Heat + Sensible Heat + Storage</em>), cities shift energy out of evaporative cooling and into sensible air heating and heat storage.</p>
<div class="note-table-wrap"><table class="note-table"><thead><tr><th>Ranked Cause</th><th>Physical Mechanism</th><th>Hong Kong Evidence &amp; Case Detail</th></tr></thead><tbody><tr><td><strong>1. Loss of vegetation &amp; reduced evapotranspiration (Dominant)</strong></td><td>Concrete, asphalt and rooftops replace moist soil and trees, switching off <strong>latent heat (LE)</strong> cooling via transpiration and evaporation; solar energy instead heats surfaces and air directly as <strong>sensible heat (H ↑)</strong>.</td><td>Concrete urban core in Kowloon (Mong Kok, Sham Shui Po, Tsim Sha Tsui) vs. vegetated New Territories countryside (Ta Kwu Ling).</td></tr><tr><td><strong>2. Low albedo &amp; high thermal mass</strong></td><td>Dark tarmac, asphalt roads (albedo <strong>0.05–0.15</strong>) and dark rooftops reflect less shortwave solar radiation than vegetation; high-heat-capacity concrete absorbs energy by day and releases it slowly as <strong>longwave radiation at night</strong>.</td><td>Dense paved roads and closely packed concrete apartment blocks store daytime heat and sustain elevated nocturnal temperatures across urban Kowloon.</td></tr><tr><td><strong>3. Street-canyon geometry &amp; Hong Kong &#x27;wall effect&#x27;</strong></td><td>High height-to-width (<strong>H/W</strong>) canyons reduce the <strong>Sky View Factor (SVF)</strong>, trap multiple shortwave/longwave reflections between walls, and increase aerodynamic roughness; continuous waterfront blocks create wind shadows.</td><td>Narrow canyons in Mong Kok and Yau Ma Tei, plus tall waterfront <strong>screen-like buildings (屏風樓)</strong> in Tsuen Wan West and Tseung Kwan O deflecting cool sea breezes.</td></tr><tr><td><strong>4. Anthropogenic waste heat</strong></td><td>Heat is directly injected into street air by building air-conditioner (A/C) condensers, road vehicle engines and braking, power consumption, lighting and industrial plants.</td><td>Crowded commercial corridors (Causeway Bay, Mong Kok) where heavy cooling loads and congested minibus/bus traffic exhaust heat at pedestrian level.</td></tr><tr><td><strong>5. Urban air pollution &amp; haze</strong></td><td>Particulates, ozone precursors and exhaust aerosols create a polluted urban dome that scatters incoming sunlight slightly by day but <strong>absorbs and re-emits outgoing longwave heat</strong> inside the boundary layer at night.</td><td>Calm regional photochemical smog episodes over the Pearl River Delta / Victoria Harbour corridor trapping nocturnal warmth.</td></tr></tbody></table></div>
<ol>
  <li><strong>Evapotranspiration loss explains most of the rural–urban contrast.</strong> On vegetated land, a large fraction of absorbed sunshine turns liquid water into water vapour (consuming latent heat without raising air temperature). Waterproof concrete drains rainwater straight into storm drains, forcing solar energy into sensible warming.</li>
  <li><strong>High thermal mass and trapped sky view explain why UHI peaks at night.</strong> Concrete and brick store heat deep inside walls during the afternoon and radiate longwave heat after sunset. In narrow canyons with a low <strong>Sky View Factor</strong>, radiating walls face opposite walls rather than cold open sky, slowing night-time cooling.</li>
  <li><strong>Hong Kong&#x27;s wall effect (屏風樓) blocks natural sea-breeze ventilation.</strong> Compact, aligned high-rise towers built along coastal reclamation or valley mouths act as aerodynamic barriers, creating stagnant leeward wind shadows in older inner districts behind them.</li>
  <li><strong>The A/C positive feedback loop reinforces itself.</strong> Warmer city air forces households and offices to run more air conditioning; window and split-type A/C units pump waste heat directly into the street while demanding more grid electricity, raising both local heat and greenhouse emissions.</li>
</ol>

<h2>3. Diurnal, Seasonal &amp; Weather Patterns (When UHI Peaks)</h2>
<div class="note-table-wrap"><table class="note-table"><thead><tr><th>Condition</th><th>Effect on UHI Intensity</th><th>Reason in Urban Climate Physics</th></tr></thead><tbody><tr><td><strong>Night-time (especially pre-dawn)</strong></td><td><strong>Strongest</strong></td><td>Rural soils cool quickly once sunlight stops, while urban concrete releases stored daytime heat and canyons retard longwave loss.</td></tr><tr><td><strong>Cool / dry winter season</strong></td><td><strong>Largest urban–rural gap</strong></td><td>Clear, calm anticyclonic nights maximise radiative cooling in rural areas (e.g. Ta Kwu Ling) while the warm city core stays mild; summer solar heating raises both stations.</td></tr><tr><td><strong>Calm, windless conditions</strong></td><td><strong>Strongest</strong></td><td>Without horizontal wind advection, warm air stagnates inside street canyons rather than mixing with cooler rural or marine air.</td></tr><tr><td><strong>Clear, cloudless skies</strong></td><td><strong>Strongest</strong></td><td>Unobstructed night sky lets rural land cool rapidly to space; clouds trap longwave over both urban and rural stations, shrinking the gap.</td></tr><tr><td><strong>Immediately after rainfall</strong></td><td><strong>Weakest</strong></td><td>Wet pavements temporarily restore surface evaporation cooling and overcast clouds reduce solar storage.</td></tr></tbody></table></div>
<div class="note-callout note-callout-tip"><div class="note-callout-title">Hong Kong Observatory Evidence (HKO Urban vs. Rural)</div><div class="note-callout-body"><p>Long-term HKO records illustrate the combined footprint of climate change and UHI: urban <strong>Tsim Sha Tsui (HKO Headquarters)</strong> warmed at ~<strong>0.13–0.14 °C/decade</strong> across 1885–2024 (accelerating recently) and records steeply rising <strong>Hot Nights (daily minimum ≥ 28.0 °C)</strong> — reaching <strong>61 Hot Nights in 2021</strong> and <strong>50 in 2024</strong> — while rural <strong>Ta Kwu Ling</strong> routinely drops several degrees cooler on calm winter and summer nights. See <a class="note-xref" href="#notes/cp7-7-22-hk-trends" data-note-id="cp7-7-22-hk-trends">7.22 Observed Trends in Hong Kong</a> and launch the interactive <strong>Hong Kong UHI &amp; Climate GIS Map</strong> above.</p></div></div>

<h2>4. Microclimate &amp; Urban Consequences</h2>
<ul>
  <li><strong>Microclimate:</strong> The distinctive climate of a small site (a street canyon, urban park, shady building lee, rooftop, or waterfront promenade) relative to its wider city surroundings. Even inside dense Kowloon, a shaded park or vegetated waterfront walkway can be <strong>1–3 °C cooler</strong> than an adjacent asphalt avenue.</li>
  <li><strong>Health &amp; Hot Nights mortality:</strong> Consecutive <strong>Hot Nights (≥ 28 °C)</strong> prevent nocturnal physiological recovery, increasing heat exhaustion, cardiovascular strain and hospital admissions among the elderly, outdoor workers and residents of poorly ventilated subdivided flats (<em>tong lau</em>).</li>
  <li><strong>Energy &amp; emissions spiral:</strong> Every 1 °C of urban warming increases peak summer electricity demand for air conditioning, multiplying both anthropogenic waste heat and thermal power generation CO₂ emissions.</li>
  <li><strong>Trapped air pollutants &amp; photochemical smog:</strong> Higher urban temperatures accelerate ground-level ozone (O₃) formation while stagnant canyons trap roadside NOₓ and PM₂.₅ from diesel vehicles.</li>
  <li><strong>Infrastructure &amp; water stress:</strong> Transformers and power cables lose transmission efficiency at high ambient temperatures, road asphalt softens, and evaporative losses push peak urban water demand higher.</li>
</ul>

<h2>5. Measures to Mitigate &amp; Adapt to the Urban Heat Island (Hong Kong Evaluation)</h2>
<p>High-scoring DSE essays evaluate measures across three scales: <strong>(1) City-scale urban form &amp; blue-green networks</strong>, <strong>(2) Building-scale materials &amp; energy efficiency</strong>, and <strong>(3) People-scale health adaptation</strong>, tying each measure to the exact UHI cause it targets and weighing Hong Kong-specific constraints.</p>
<div class="note-table-wrap"><table class="note-table"><thead><tr><th>Measure &amp; Hong Kong Example</th><th>UHI Cause Targeted &amp; Mechanism</th><th>Strengths &amp; Co-benefits</th><th>Limitations &amp; Constraints in HK</th></tr></thead><tbody><tr><td><strong>1. Air Ventilation Assessment (AVA), Breezeways &amp; Stepped Heights</strong><br/><em>e.g. Kai Tak Development &amp; West Kowloon Cultural District wind corridors</em></td><td>Targets <strong>reduced ventilation &amp; wall effect</strong>: aligns major roads and open corridors with prevailing summer SW/SE sea breezes and steps building heights from low harbourfront to taller inland blocks.</td><td>Directly restores natural cross-city ventilation at neighbourhood/city scale without ongoing electricity cost; cools entire districts when integrated early in New Development Areas (NDAs).</td><td>Very slow and costly to implement; virtually impossible to carve wide breezeways into existing crowded old cores (Mong Kok, Sham Shui Po); stepped coastal height caps reduce developable gross floor area on high-value land.</td></tr><tr><td><strong>2. Building Separation, Setbacks &amp; Permeable Podiums (SBDG)</strong><br/><em>Sustainable Building Design Guidelines (BD APP-152)</em></td><td>Targets <strong>street canyons &amp; low SVF</strong>: enforces 20–33% site permeability gaps between towers, widens street-level setbacks and limits massive podium walls so wind penetrates to pedestrian level.</td><td>Prevents new coastal &quot;screen-like buildings&quot; (屏風樓); improves street daylight, air pollutant dispersion and pedestrian thermal comfort.</td><td>Applies mainly to new sites or full redevelopments; developers may build taller towers elsewhere to keep plot ratios (height vs. spacing trade-off); older leases remain unaffected until redeveloped.</td></tr><tr><td><strong>3. Urban Parks, Native Woodland &amp; Linked Green Corridors</strong><br/><em>e.g. West Kowloon Art Park, CIC-Zero Carbon Park, Greening Master Plans</em></td><td>Targets <strong>loss of evapotranspiration (dominant cause)</strong> &amp; direct solar heating: tree canopies intercept shortwave sunlight before it hits tarmac while foliage cools air via <strong>evapotranspiration (LE ↑)</strong>.</td><td>Both mitigation (lower air/surface temperature) and adaptation (shaded walkways); cuts stormwater runoff and adds recreational &amp; biodiversity co-benefits.</td><td>Intense <strong>land-use competition</strong> in dense HK; narrow old pavements limit tree-pit roots; high HK summer humidity reduces evaporative cooling efficiency; isolated small parks suffer the <strong>&quot;green island effect&quot;</strong> (cooling stays confined inside the park).</td></tr><tr><td><strong>4. Extensive Green Roofs &amp; Vertical Greening</strong><br/><em>e.g. Kai Tak Cruise Terminal Park lawn; green walls on schools &amp; government blocks</em></td><td>Targets <strong>low rooftop albedo &amp; lack of ground space</strong>: vegetated substrates shade concrete roofs, evapotranspire water and cut conductive heat transfer into top floors, reducing indoor A/C load.</td><td>Retrofittable without consuming scarce street-level land; improves building thermal insulation, slows flash-flood peak runoff and extends roof membrane lifespan.</td><td>High structural load, waterproofing, irrigation and maintenance costs; ageing inner-city tenements (<em>tong lau</em>) often lack roof load capacity; limited impact on hot pedestrian street canyons tens of storeys below.</td></tr><tr><td><strong>5. Blue Infrastructure &amp; River Revitalisation (Blue-Green City)</strong><br/><em>e.g. Kai Tak River &amp; Tsui Ping River (Kwun Tong)</em></td><td>Targets <strong>sensible heating &amp; dry paved channels</strong>: open water surfaces and vegetated embankments restore evaporative cooling, act as cool thermal sinks by day and serve as unobstructed urban wind channels.</td><td>Doubles as flood resilience (Sponge City strategy, linking to <a class="note-xref" href="#notes/cp4-4-3-sustainable-city" data-note-id="cp4-4-3-sustainable-city">CP4 4.3</a>) and waterfront community amenity.</td><td>Few open rivers survive inside old Kowloon cores (many were decked over as roads/nullahs); humid air limits daytime evaporation; stagnant water raises odour/mosquito management needs unless tidal/baseflow flushing is strong.</td></tr><tr><td><strong>6. Cool Roofs, High-Albedo Coatings &amp; Permeable Pavements</strong><br/><em>Reflective light-coloured roof coatings &amp; porous street blocks</em></td><td>Targets <strong>low albedo &amp; heat storage</strong>: light/reflective surfaces bounce back shortwave solar radiation (albedo <strong>0.50–0.80</strong> vs. 0.05–0.15 for asphalt); permeable blocks retain moisture for evaporative cooling.</td><td>Fast, low-cost and easy to apply on large flat commercial/industrial roofs, warehouses and school rooftops without structural reinforcement.</td><td>Does nothing to reduce anthropogenic heat or fix stagnant canyon ventilation; dust/soot weathering reduces reflectivity over years; street glare can discomfort pedestrians at eye level.</td></tr><tr><td><strong>7. District Cooling Systems (DCS) &amp; Passive Green Building Design</strong><br/><em>e.g. Kai Tak DCS (seawater-cooled chilled water); BEAM Plus standards</em></td><td>Targets <strong>anthropogenic waste heat &amp; A/C feedback loop</strong>: centralised seawater cooling rejects building heat into Victoria Harbour instead of street-level air, while external shading and low-E glazing cut indoor solar heat gain.</td><td>Kai Tak DCS uses ~<strong>35% less electricity</strong> than conventional air-cooled A/C, cuts peak power demand and eliminates noisy street-facing heat-exhaust condensers.</td><td>Requires massive upfront underground chilled-water pipe networks — economically viable mainly in new high-density hubs (Kai Tak, Kwu Tung North, Hung Shui Kiu), not retrofitted across narrow older streets.</td></tr><tr><td><strong>8. Sustainable Transport, Electrification &amp; Heat-Health Warnings</strong><br/><em>MTR rail, e-buses, EVs; HKO Hot Night alerts, Labour Heat Warnings, cool centres</em></td><td>Targets <strong>vehicle exhaust heat + urban haze</strong> (electrification/transit) and <strong>human heat mortality</strong> (warnings, shaded rest breaks and emergency cool spaces).</td><td>EVs produce zero tailpipe exhaust and cut canyon heat/pollutants per passenger; heat warnings and cool shelters are fast, cheap and immediately protect vulnerable residents.</td><td>Heat warnings and temporary shelters are purely adaptive (saving lives without cooling ambient air); EV conversion still emits heat from power stations unless paired with zero-carbon electricity (<a class="note-xref" href="#notes/cp7-7-23-hk-policy" data-note-id="cp7-7-23-hk-policy">7.23 HK Policy</a>); private car use remains stubbornly high without congestion pricing.</td></tr></tbody></table></div>
<div class="note-callout note-callout-answer"><div class="note-callout-title">Top-Band Evaluation Formula: The 3-Scale Package</div><div class="note-callout-body"><p>No single measure cures Hong Kong&#x27;s Urban Heat Island because each targets only one physical mechanism. <strong>An effective urban climate package combines all three scales:</strong> <em>(1) city-scale planning</em> (AVA breezeways, building gaps and linked blue-green corridors in NDAs to restore wind and evapotranspiration), <em>(2) building-scale retrofits</em> (high-albedo roofs, green roofs, BEAM Plus shading and District Cooling to slash solar storage and A/C waste heat in built districts), and <em>(3) people-scale adaptation</em> (HKO heat warnings, workplace heat-stress guidelines and community cool shelters to protect vulnerable elderly and outdoor workers during extreme Hot Nights).</p></div></div>

<h2>6. Exam Answer Structures</h2>
<ul>
  <li><strong>&quot;Explain the causes of the urban heat island effect in Hong Kong&quot; (4–6 marks):</strong> Open by defining UHI as a local built-environment climate modification (not global warming). State 4–5 distinct physical mechanisms in order: (1) loss of vegetation reducing evapotranspiration (LE ↓ → H ↑); (2) dark asphalt/concrete with low albedo and high thermal mass releasing longwave heat at night; (3) high H/W street canyons reducing Sky View Factor and waterfront <em>wall effect</em> blocking sea breezes; (4) anthropogenic waste heat from A/C and traffic; (5) urban haze trapping outgoing longwave.</li>
  <li><strong>&quot;Explain why the UHI temperature difference is strongest at night and in winter&quot; (4 marks):</strong> High thermal mass in urban concrete stores daytime solar energy and releases it slowly after sunset, while narrow canyons with low SVF trap outgoing longwave between walls; rural soil loses heat rapidly to clear night skies (amplified in calm, cloudless winter conditions).</li>
  <li><strong>&quot;Evaluate the effectiveness of urban planning and building measures in alleviating UHI in Hong Kong&quot; (6–8 marks):</strong> Group measures by mechanism (wind/urban form, blue-green/evapotranspiration, surface albedo &amp; waste-heat reduction), name real HK examples (Kai Tak AVA &amp; DCS, West Kowloon Art Park, SBDG, green roofs), state specific HK constraints (scarcity of land, difficulty retrofitting Mong Kok/old cores, green-island effect, roof-load limits on old <em>tong lau</em>, high summer humidity), and conclude with the complementary multi-scale package verdict.</li>
  <li><strong>&quot;Compare the UHI effect with the enhanced greenhouse effect&quot; (4 marks):</strong> Contrast spatial scale (local city vs. global), physical mechanism (surface energy balance &amp; canyon geometry vs. greenhouse gas longwave trapping), and peak signal (night/winter calm vs. multi-decade trend), then note how they add together to drive severe Hot Nights.</li>
</ul>

<h2>7. Common Marks Lost</h2>
<ul>
  <li><strong>Conflating UHI with global warming.</strong> Always distinguish local UHI mechanisms from global greenhouse-gas forcing in your first sentence.</li>
  <li><strong>Explaining UHI as &quot;cities trap heat like a glass greenhouse&quot;.</strong> Wrong physics — UHI works via evapotranspiration loss, low albedo/high heat storage, canyon geometry, blocked wind and waste heat.</li>
  <li><strong>Omitting evapotranspiration.</strong> Switching off evaporative cooling (LE ↓ → H ↑) is the dominant mechanism; forgetting it forfeits a core mechanism mark.</li>
  <li><strong>Ignoring anthropogenic waste heat and the A/C feedback loop</strong>, which are critical in subtropical Hong Kong.</li>
  <li><strong>Missing the Hong Kong wall effect / street-canyon link</strong> when citing local urban geometry causes.</li>
  <li><strong>Claiming &quot;building a park solves UHI&quot; without caveats</strong> — omit neither land scarcity nor the small-park &quot;green island effect&quot;.</li>
  <li><strong>Describing measures without matching them to causes or HK constraints</strong> (e.g., forgetting why wide breezeways and underground DCS cannot easily be retrofitted into Mong Kok).</li>
</ul>

<h2>8. Quick Self-Check</h2>
<ol>
  <li>Define the Urban Heat Island effect and state two clear differences from the enhanced greenhouse effect.</li>
  <li>Rank the five causes of UHI and explain why evapotranspiration loss turns net radiation into sensible heat.</li>
  <li>Explain how both <strong>low Sky View Factor</strong> and the <strong>Hong Kong wall effect (屏風樓)</strong> intensify street-canyon temperatures.</li>
  <li>Why does the rural–urban temperature gap (e.g. Ta Kwu Ling vs. Tsim Sha Tsui) peak on calm, cloudless winter nights?</li>
  <li>Evaluate <strong>one city-scale measure</strong> (AVA / stepped heights), <strong>one blue-green/surface measure</strong> (green roofs or urban parks), and <strong>one waste-heat measure</strong> (Kai Tak DCS), naming a clear HK constraint for each.</li>
  <li>Explain the reinforcing <strong>A/C positive feedback loop</strong> connecting UHI intensity, peak power demand and global warming.</li>
</ol>

<p>Source note: <a class="note-xref" href="#notes/cp7-detailed" data-note-id="cp7-detailed">CP7 Master Synthesis: Global Warming</a> · HK data: <a class="note-xref" href="#notes/cp7-7-22-hk-trends" data-note-id="cp7-7-22-hk-trends">7.22 Observed Climate Trends in Hong Kong</a> · HK policy: <a class="note-xref" href="#notes/cp7-7-23-hk-policy" data-note-id="cp7-7-23-hk-policy">7.23 Hong Kong&#x27;s Climate Action Plan 2050</a> · urban links: <a class="note-xref" href="#notes/cp4-4-2-urban-problems" data-note-id="cp4-4-2-urban-problems">CP4 4.2 Urban Problems</a>, <a class="note-xref" href="#notes/cp4-4-3-sustainable-city" data-note-id="cp4-4-3-sustainable-city">CP4 4.3 Sustainable City Features</a> &amp; <a class="note-xref" href="#notes/cp4-4-4-hk-cases" data-note-id="cp4-4-4-hk-cases">CP4 4.4 HK Case Studies</a> · previous: <a class="note-xref" href="#notes/cp7-7-11-regional" data-note-id="cp7-7-11-regional">7.11 Regional Impact Case Studies</a> · next: <a class="note-xref" href="#notes/cp7-7-13-winners-losers" data-note-id="cp7-7-13-winners-losers">7.13 Winners &amp; Losers of Global Warming</a></p>'''


NEW_GALLERY = [
    {
        "kind": "diagram",
        "src": "notes/assets/cp7/svg-urban-heat-island-profile.svg",
        "caption": "Urban Heat Island cross-section from rural New Territories (Ta Kwu Ling) to dense Kowloon urban core and park cooling dip.",
        "credit": "HK Observatory / CP7",
    },
    {
        "kind": "diagram",
        "src": "notes/assets/cp7/svg-uhi-causes-street-canyon.svg",
        "caption": "UHI causes and street-canyon energy physics: evapotranspiration loss, low albedo, thermal mass, wall effect & reinforcing A/C waste-heat loop.",
        "credit": "HKDSE Geography CP4/CP7",
    },
    {
        "kind": "diagram",
        "src": "notes/assets/cp7/svg-uhi-mitigation-measures-hk.svg",
        "caption": "Hong Kong three-scale UHI mitigation & adaptation package: AVA breezeways, stepped heights, blue-green corridors, green/cool roofs, District Cooling & heat alerts.",
        "credit": "HKDSE Geography CP4/CP7 · PlanD / EMSD / HKO",
    },
    {
        "kind": "photo",
        "src": "notes/assets/cp4/photo-mong-kok-high-density.jpg",
        "caption": "Narrow high-rise street canyon & dense road traffic in Mong Kok, Hong Kong — trapping longwave heat, blocking ventilation and concentrating anthropogenic waste heat.",
        "credit": "David Kernan (CC BY 4.0)",
        "sourceUrl": "https://commons.wikimedia.org/wiki/File:Red_Minibuses_and_Urban_Density_Mong_Kok_Hong_Kong.jpg",
    },
    {
        "kind": "photo",
        "src": "notes/assets/cp7/photo-hk-wall-effect-buildings.jpg",
        "caption": "Screen-like high-rise residential wall in Tsuen Wan, Hong Kong (Vision City) illustrating the 'wall effect' (屏風樓) that obstructs harbour sea breezes into inner districts.",
        "credit": "WiNG (CC BY-SA 3.0)",
        "sourceUrl": "https://commons.wikimedia.org/wiki/File:HK_Vision_City_Phase_1_view1.jpg",
    },
    {
        "kind": "photo",
        "src": "notes/assets/cp7/photo-hk-zcb-urban-cooling.jpg",
        "caption": "CIC-Zero Carbon Park (Kowloon Bay, Hong Kong) integrating passive cross-ventilation design, native woodland and open landscaped parkland inside a dense urban core.",
        "credit": "Wpcpey (CC BY-SA 4.0)",
        "sourceUrl": "https://commons.wikimedia.org/wiki/File:CIC_Zero_Carbon_Building_Overview_201708.jpg",
    },
    {
        "kind": "photo",
        "src": "notes/assets/cp7/photo-green-roof-adaptation.jpg",
        "caption": "Extensive living green roof increasing surface albedo and evapotranspiration, cutting rooftop heat gain and stormwater runoff.",
        "credit": "User:SarahStierch (CC BY-SA 4.0)",
        "sourceUrl": "https://commons.wikimedia.org/wiki/File:CAS_Living_Roof_-_Sarah_Stierch_1.jpg",
    },
]

NEW_GIS_MAP = {
    "id": "cp7-hong-kong",
    "label": "Open Hong Kong UHI & Climate GIS Map",
    "desc": "Compare Hong Kong Observatory urban (Kowloon) vs. rural (Ta Kwu Ling) warming rates, monitoring stations, and local adaptation sites interactively.",
}

NEW_COUNTS = {"diagram": 3, "map": 0, "photo": 4}

NEW_PHOTO_CREDITS = {
    "cp7/photo-hk-wall-effect-buildings.jpg": {
        "path": "notes/assets/cp7/photo-hk-wall-effect-buildings.jpg",
        "caption": "Screen-like high-rise residential wall in Tsuen Wan, Hong Kong (Vision City) illustrating the 'wall effect' obstructing harbour sea breezes into inner districts.",
        "author": "WiNG",
        "license": "CC BY-SA 3.0",
        "source_url": "https://commons.wikimedia.org/wiki/File:HK_Vision_City_Phase_1_view1.jpg",
        "commons_title": "File:HK Vision City Phase 1 view1.jpg",
    },
    "cp7/photo-hk-zcb-urban-cooling.jpg": {
        "path": "notes/assets/cp7/photo-hk-zcb-urban-cooling.jpg",
        "caption": "CIC-Zero Carbon Park (Kowloon Bay, Hong Kong) integrating passive cross-ventilation design, native woodland and open landscaped parkland inside a dense urban core.",
        "author": "Wpcpey",
        "license": "CC BY-SA 4.0",
        "source_url": "https://commons.wikimedia.org/wiki/File:CIC_Zero_Carbon_Building_Overview_201708.jpg",
        "commons_title": "File:CIC Zero Carbon Building Overview 201708.jpg",
    },
}


def update_photo_credits():
    pc_path = ASSETS_DIR / "photo_credits.json"
    pc = json.loads(pc_path.read_text(encoding="utf-8"))
    for k, v in NEW_PHOTO_CREDITS.items():
        pc[k] = v
    pc_path.write_text(json.dumps(pc, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {pc_path} (total credits: {len(pc)})")


def update_cp7_module_and_index():
    cp7_path = NOTES_DIR / "modules/cp7.json"
    cp7 = json.loads(cp7_path.read_text(encoding="utf-8"))
    found = False
    target_note = None
    for note in cp7["notes"]:
        if note["id"] == "cp7-7-12-uhi":
            note["module"] = "CP7"
            note["title"] = "7.12 Urban Climate & Urban Heat Island (UHI)"
            note["html"] = UPGRADED_HTML
            note["gallery"] = NEW_GALLERY
            note["counts"] = NEW_COUNTS
            note["gisMap"] = NEW_GIS_MAP
            target_note = note
            found = True
            break
    assert found and target_note is not None, "cp7-7-12-uhi not found in cp7.json"
    assert "**" not in UPGRADED_HTML, "Found unrendered '**' markdown in UPGRADED_HTML!"
    cp7_path.write_text(json.dumps(cp7, ensure_ascii=False), encoding="utf-8")
    print("Updated notes/modules/cp7.json (cp7-7-12-uhi only)")

    idx_path = NOTES_DIR / "index.json"
    idx = json.loads(idx_path.read_text(encoding="utf-8"))

    plain = html_to_plain(UPGRADED_HTML)
    snippet = plain[:180].rstrip() + "..."
    gallery_search = " ".join(
        f"{g.get('caption', '')} {g.get('credit', '')}" for g in NEW_GALLERY
    )
    full_search = f"{target_note['title']} {plain} {gallery_search}".lower()
    full_search = re.sub(r"\s+", " ", full_search).strip()

    cp7_mod = None
    for m in idx["modules"]:
        if m["code"] == "CP7":
            cp7_mod = m
            for n in m["notes"]:
                if n["id"] == "cp7-7-12-uhi":
                    n["counts"] = NEW_COUNTS
                    n["snippet"] = snippet
                    n["search"] = full_search
                    break
            m["noteCount"] = len(m["notes"])
            m["figureCount"] = sum(sum(n["counts"].values()) for n in m["notes"])
            break
    assert cp7_mod is not None, "CP7 module not found in index.json"
    idx["totalNotes"] = sum(m["noteCount"] for m in idx["modules"])
    idx["totalFigures"] = sum(m["figureCount"] for m in idx["modules"])
    idx_path.write_text(json.dumps(idx, ensure_ascii=False), encoding="utf-8")
    print(
        f"Updated notes/index.json: CP7 noteCount={cp7_mod['noteCount']}, "
        f"CP7 figureCount={cp7_mod['figureCount']}, totalNotes={idx['totalNotes']}, totalFigures={idx['totalFigures']}"
    )
    return cp7_mod["figureCount"], idx["totalFigures"]


def update_docs(cp7_figs: int, total_figs: int):
    notes_readme_path = NOTES_DIR / "README.md"
    notes_readme = notes_readme_path.read_text(encoding="utf-8")

    notes_readme = re.sub(
        r"- \*\*CP7 — Climate Change\*\*: (\d+) notes, \d+ visual figures \(`notes/modules/cp7\.json`\)",
        rf"- **CP7 — Climate Change**: \1 notes, {cp7_figs} visual figures (`notes/modules/cp7.json`)",
        notes_readme,
    )
    notes_readme = re.sub(
        r"\*\*Total:\*\* (\d+) study notes across (\d+) modules, illustrated with \d+ diagrams, maps, and real-world photographs\.",
        rf"**Total:** \1 study notes across \2 modules, illustrated with {total_figs} diagrams, maps, and real-world photographs.",
        notes_readme,
    )

    new_rows = [
        "| `notes/assets/cp7/photo-hk-wall-effect-buildings.jpg` | [File:HK Vision City Phase 1 view1.jpg](https://commons.wikimedia.org/wiki/File:HK_Vision_City_Phase_1_view1.jpg) — WiNG | CC BY-SA 3.0 |",
        "| `notes/assets/cp7/photo-hk-zcb-urban-cooling.jpg` | [File:CIC Zero Carbon Building Overview 201708.jpg](https://commons.wikimedia.org/wiki/File:CIC_Zero_Carbon_Building_Overview_201708.jpg) — Wpcpey | CC BY-SA 4.0 |",
    ]
    anchor = "| `notes/assets/cp7/photo-hk-tai-o-coastal-flooding.jpg`"
    for row in reversed(new_rows):
        key = row.split("|")[1].strip()
        if key not in notes_readme:
            assert anchor in notes_readme, "Anchor row missing in notes/README.md"
            idx_pos = notes_readme.index(anchor)
            line_end = notes_readme.index("\n", idx_pos)
            notes_readme = notes_readme[: line_end + 1] + row + "\n" + notes_readme[line_end + 1 :]
    notes_readme_path.write_text(notes_readme, encoding="utf-8")
    print("Updated notes/README.md")

    root_readme_path = ROOT / "README.md"
    root_readme = root_readme_path.read_text(encoding="utf-8")
    root_readme = re.sub(
        r"\*\*(\d+) Illustrated Study Notes & \d+ Visuals\*\*",
        rf"**\1 Illustrated Study Notes & {total_figs} Visuals**",
        root_readme,
    )
    root_readme_path.write_text(root_readme, encoding="utf-8")
    print("Updated README.md")


def main():
    causes_svg = build_svg_uhi_causes()
    measures_svg = build_svg_uhi_measures()
    (CP7_ASSETS / "svg-uhi-causes-street-canyon.svg").write_text(causes_svg, encoding="utf-8")
    (CP7_ASSETS / "svg-uhi-mitigation-measures-hk.svg").write_text(measures_svg, encoding="utf-8")
    print("Generated 2 SVG diagrams in notes/assets/cp7/ and validated XML.")

    update_photo_credits()
    cp7_figs, total_figs = update_cp7_module_and_index()
    update_docs(cp7_figs, total_figs)


if __name__ == "__main__":
    main()
