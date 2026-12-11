#!/usr/bin/env python3
"""Generate 16 additional facts-only SVG teaching diagrams for abstract HKDSE Geography concepts."""

from html import escape
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
ASSETS = REPO / "notes" / "assets"

PALETTE = {
    "bg": "#ffffff",
    "panel": "#f8fafc",
    "border": "#cbd5e1",
    "navy": "#1b365d",
    "ink": "#1e293b",
    "muted": "#64748b",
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
    "purple": "#6d28d9",
    "purple_soft": "#ede9fe",
    "brown": "#78350f",
    "tan": "#fde68a",
    "slate": "#475569",
}

FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Noto Sans TC', sans-serif"


def svg_wrap(w, h, title, subtitle, source, body, accent="#1b365d"):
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
    <marker id="arr-purple" viewBox="0 0 10 10" refX="8" refY="5" markerWidth="6" markerHeight="6" orient="auto-start-reverse">
      <path d="M0,1 L9,5 L0,9 z" fill="{PALETTE['purple']}"/>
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


def save_svg(rel_path, content):
    out = ASSETS / rel_path
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(content, encoding="utf-8")


# 1. CP1: Internal Forces — Folding & Faulting
def gen_cp1_folding_faulting():
    body = f'''
    <!-- Top Left: Folding (Compression) -->
    <rect x="28" y="80" width="442" height="208" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="103" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">A. Folding (Compressional Force)</text>
    <text x="44" y="120" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Ductile sedimentary strata bend into arches &amp; troughs</text>

    <!-- Compression arrows -->
    <line x1="42" y1="185" x2="78" y2="185" stroke="{PALETTE['red']}" stroke-width="3.5" marker-end="url(#arr-red)"/>
    <line x1="454" y1="185" x2="418" y2="185" stroke="{PALETTE['red']}" stroke-width="3.5" marker-end="url(#arr-red)"/>

    <!-- Folded strata -->
    <path d="M 86 190 Q 152 128, 218 182 Q 284 236, 350 164 Q 382 134, 412 162 L 412 225 L 86 225 Z" fill="#fde68a" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <path d="M 86 205 Q 152 146, 218 197 Q 284 248, 350 180 Q 382 152, 412 178" fill="none" stroke="{PALETTE['amber']}" stroke-width="3.5"/>
    <path d="M 86 220 Q 152 165, 218 212 Q 284 260, 350 198 Q 382 172, 412 195" fill="none" stroke="{PALETTE['brown']}" stroke-width="2.5"/>

    <text x="152" y="143" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Anticline (upfold)</text>
    <text x="284" y="246" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['blue']}">Syncline (downfold)</text>
    <text x="44" y="274" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Landforms: Fold mountains (Himalayas, Alps, Andes) · Monocline = single bend</text>

    <!-- Top Right: Normal Fault & Rift Valley (Tension) -->
    <rect x="490" y="80" width="442" height="208" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="506" y="103" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['blue']}">B. Normal Faulting: Horst &amp; Graben (Tensional Force)</text>
    <text x="506" y="120" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Crust stretches and fractures; central block drops along fault planes</text>

    <!-- Tension arrows -->
    <line x1="548" y1="185" x2="508" y2="185" stroke="{PALETTE['blue']}" stroke-width="3.5" marker-end="url(#arr-blue)"/>
    <line x1="874" y1="185" x2="914" y2="185" stroke="{PALETTE['blue']}" stroke-width="3.5" marker-end="url(#arr-blue)"/>

    <!-- Left Horst -->
    <polygon points="558,150 648,150 668,236 558,236" fill="#fed7aa" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="558" y1="178" x2="654" y2="178" stroke="{PALETTE['amber']}" stroke-width="2.5"/>
    <!-- Central Graben -->
    <polygon points="655,186 767,186 755,236 668,236" fill="#bfdbfe" stroke="{PALETTE['blue']}" stroke-width="1.8"/>
    <line x1="661" y1="212" x2="761" y2="212" stroke="{PALETTE['blue']}" stroke-width="2.5"/>
    <!-- Right Horst -->
    <polygon points="774,150 864,150 864,236 755,236" fill="#fed7aa" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="768" y1="178" x2="864" y2="178" stroke="{PALETTE['amber']}" stroke-width="2.5"/>

    <!-- Downward arrow in graben -->
    <line x1="711" y1="146" x2="711" y2="178" stroke="{PALETTE['blue']}" stroke-width="2.5" marker-end="url(#arr-blue)"/>
    <text x="602" y="143" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['brown']}">Horst (Block Mtn)</text>
    <text x="711" y="141" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['blue']}">Graben (Rift Valley)</text>
    <text x="820" y="143" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['brown']}">Horst</text>
    <text x="506" y="274" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Landforms: East African Rift Valley, fault scarps, block mountains</text>

    <!-- Bottom Left: Reverse Fault (Compression) -->
    <rect x="28" y="302" width="442" height="196" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="325" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['amber']}">C. Reverse Fault (Compressional Force)</text>
    <text x="44" y="342" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Brittle rock snaps; hanging wall pushed UP over footwall</text>

    <!-- Compression arrows -->
    <line x1="48" y1="414" x2="88" y2="414" stroke="{PALETTE['red']}" stroke-width="3.5" marker-end="url(#arr-red)"/>
    <line x1="448" y1="414" x2="408" y2="414" stroke="{PALETTE['red']}" stroke-width="3.5" marker-end="url(#arr-red)"/>

    <!-- Hanging wall pushed up -->
    <polygon points="100,362 276,362 238,448 100,448" fill="#fecaca" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <line x1="100" y1="392" x2="262" y2="392" stroke="{PALETTE['red']}" stroke-width="2.5"/>
    <!-- Footwall below -->
    <polygon points="262,394 396,394 396,448 238,448" fill="#e2e8f0" stroke="{PALETTE['slate']}" stroke-width="1.8"/>
    <line x1="250" y1="422" x2="396" y2="422" stroke="{PALETTE['slate']}" stroke-width="2.5"/>

    <!-- Up-thrust arrow along fault plane -->
    <line x1="234" y1="422" x2="255" y2="375" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <text x="176" y="382" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Hanging wall (pushed UP)</text>
    <text x="330" y="415" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['slate']}">Footwall</text>
    <text x="44" y="476" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Crust shortens &amp; thickens → steep fault scarps &amp; thrust zones</text>

    <!-- Bottom Right: Transform / Tear Fault (Shearing) -->
    <rect x="490" y="302" width="442" height="196" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="506" y="325" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['purple']}">D. Transform / Tear Fault (Shearing Force — Plan View)</text>
    <text x="506" y="342" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Blocks slide horizontally past each other; offsets rivers &amp; roads</text>

    <!-- Upper block moving right -->
    <rect x="546" y="356" width="330" height="44" fill="#ede9fe" stroke="{PALETTE['purple']}" stroke-width="1.8"/>
    <!-- Lower block moving left -->
    <rect x="546" y="404" width="330" height="44" fill="#e0e7ff" stroke="{PALETTE['blue']}" stroke-width="1.8"/>
    <!-- Fault line -->
    <line x1="532" y1="402" x2="890" y2="402" stroke="{PALETTE['red']}" stroke-width="2.5" stroke-dasharray="6,3"/>
    <!-- Offset river -->
    <path d="M 735 356 L 735 402 L 680 402 L 680 448" fill="none" stroke="#0284c7" stroke-width="4"/>
    <text x="750" y="374" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#0284c7">Offset river</text>
    <!-- Shear arrows -->
    <line x1="575" y1="378" x2="645" y2="378" stroke="{PALETTE['purple']}" stroke-width="3" marker-end="url(#arr-purple)"/>
    <line x1="845" y1="426" x2="775" y2="426" stroke="{PALETTE['blue']}" stroke-width="3" marker-end="url(#arr-blue)"/>
    <text x="711" y="468" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">No crust created or destroyed → strong shallow earthquakes (e.g. San Andreas Fault)</text>
    '''
    save_svg("cp1/svg-folding-faulting-forces.svg", svg_wrap(960, 540, "Internal Forces: Folding & Faulting Mechanisms", "How compressional, tensional and shearing forces deform crustal rocks into tectonic landforms", "HKDSE Geography CP1 Core Syllabus Diagram (Internal Forces)", body, PALETTE["red"]))


# 2. CP2: River Energy (Hydraulic Radius), Erosion & Transportation Modes
def gen_cp2_river_transport_erosion():
    body = f'''
    <!-- Top: Hydraulic Radius comparison -->
    <rect x="28" y="80" width="904" height="148" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="103" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">A. Channel Efficiency &amp; Hydraulic Radius (R = Cross-Sectional Area A ÷ Wetted Perimeter P)</text>

    <!-- Efficient Semi-circular / deep narrow -->
    <rect x="44" y="116" width="420" height="98" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <path d="M 65 140 L 82 140 L 96 196 L 164 196 L 178 140 L 195 140" fill="none" stroke="{PALETTE['brown']}" stroke-width="2.5"/>
    <polygon points="86,154 174,154 164,196 96,196" fill="#93c5fd" opacity="0.8"/>
    <polyline points="86,154 96,196 164,196 174,154" fill="none" stroke="{PALETTE['red']}" stroke-width="3"/>
    <text x="212" y="138" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['green']}">Deep, Narrow Channel (High R)</text>
    <text x="212" y="156" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Same Area A = 12 m², shorter P = 10 m</text>
    <text x="212" y="173" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['blue']}">R = 12 / 10 = 1.2 m → Less friction</text>
    <text x="212" y="191" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Higher velocity &amp; higher energy</text>

    <!-- Inefficient wide shallow -->
    <rect x="484" y="116" width="432" height="98" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <path d="M 498 156 L 510 156 L 518 184 L 642 184 L 650 156 L 662 156" fill="none" stroke="{PALETTE['brown']}" stroke-width="2.5"/>
    <polygon points="512,164 648,164 642,184 518,184" fill="#93c5fd" opacity="0.8"/>
    <polyline points="512,164 518,184 642,184 648,164" fill="none" stroke="{PALETTE['red']}" stroke-width="3"/>
    <text x="674" y="138" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">Wide, Shallow Channel (Low R)</text>
    <text x="674" y="156" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Same Area A = 12 m², longer P = 16 m</text>
    <text x="674" y="173" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">R = 12 / 16 = 0.75 m → More bed friction</text>
    <text x="674" y="191" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Slower flow; more energy lost to friction</text>

    <!-- Bottom Left: Four Modes of Transportation -->
    <rect x="28" y="242" width="545" height="260" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="266" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['blue']}">B. Four Modes of River Transportation</text>

    <!-- Water body box -->
    <rect x="44" y="280" width="513" height="162" rx="6" fill="#e0f2fe" stroke="#7dd3fc" stroke-width="1.5"/>
    <!-- Riverbed -->
    <rect x="44" y="416" width="513" height="26" rx="3" fill="#d6d3d1" stroke="{PALETTE['brown']}" stroke-width="1.5"/>
    <text x="300" y="434" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['brown']}">River Bed — Direction of River Flow →→→</text>

    <!-- Solution (top) -->
    <text x="64" y="302" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['purple']}">1. Solution (溶運) — Invisible dissolved minerals (e.g. CaCO&#8323;)</text>
    <line x1="430" y1="298" x2="532" y2="298" stroke="{PALETTE['purple']}" stroke-width="2" stroke-dasharray="3,3" marker-end="url(#arr-purple)"/>

    <!-- Suspension (middle) -->
    <text x="64" y="336" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['teal']}">2. Suspension (懸運) — Fine silt &amp; clay held in turbulent water</text>
    <circle cx="445" cy="332" r="2.5" fill="{PALETTE['teal']}"/><circle cx="465" cy="326" r="2.5" fill="{PALETTE['teal']}"/><circle cx="485" cy="338" r="2.5" fill="{PALETTE['teal']}"/><circle cx="505" cy="328" r="2.5" fill="{PALETTE['teal']}"/>
    <path d="M 435 335 Q 465 322, 495 336 T 540 330" fill="none" stroke="{PALETTE['teal']}" stroke-width="2" marker-end="url(#arr-teal)"/>

    <!-- Saltation (hopping) -->
    <text x="64" y="370" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['amber']}">3. Saltation (躍運) — Sand &amp; small pebbles bounce along bed</text>
    <path d="M 380 412 Q 405 375, 430 412 Q 455 375, 480 412 Q 505 375, 530 408" fill="none" stroke="{PALETTE['amber']}" stroke-width="2.2" marker-end="url(#arr-amber)"/>
    <circle cx="405" cy="390" r="5" fill="#d97706"/><circle cx="455" cy="390" r="5" fill="#d97706"/>

    <!-- Traction (rolling) -->
    <text x="64" y="403" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['brown']}">4. Traction (曳運) — Heavy boulders roll/drag</text>
    <circle cx="362" cy="404" r="11" fill="#a8a29e" stroke="{PALETTE['brown']}" stroke-width="2"/>
    <path d="M 356 397 A 8 8 0 0 1 370 402" fill="none" stroke="{PALETTE['navy']}" stroke-width="1.8" marker-end="url(#arr-navy)"/>

    <text x="44" y="464" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Deposition occurs when velocity/discharge falls → <tspan font-weight="700">Sorting:</tspan> heaviest boulders drop first, fine silt last.</text>
    <text x="44" y="482" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Competence</tspan> = largest particle size carried; <tspan font-weight="700">Capacity</tspan> = total load weight carried.</text>

    <!-- Bottom Right: Four Erosion Processes -->
    <rect x="588" y="242" width="344" height="260" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="604" y="266" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">C. Four Fluvial Erosion Processes</text>

    <rect x="604" y="280" width="312" height="48" rx="6" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}"/>
    <text x="616" y="299" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">1. Hydraulic Action (水力作用)</text>
    <text x="616" y="317" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Fast water forces &amp; compresses air into cracks → rock splits.</text>

    <rect x="604" y="336" width="312" height="48" rx="6" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}"/>
    <text x="616" y="355" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">2. Abrasion / Corrasion (磨蝕)</text>
    <text x="616" y="373" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Carried pebbles scrape &amp; scour bed/banks like sandpaper.</text>

    <rect x="604" y="392" width="312" height="48" rx="6" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}"/>
    <text x="616" y="411" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">3. Attrition (撞蝕)</text>
    <text x="616" y="429" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Rocks collide with each other → smaller &amp; rounder pebbles.</text>

    <rect x="604" y="448" width="312" height="44" rx="6" fill="{PALETTE['purple_soft']}" stroke="{PALETTE['purple']}"/>
    <text x="616" y="466" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['purple']}">4. Solution / Corrosion (溶蝕)</text>
    <text x="616" y="483" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Weakly acidic river water dissolves soluble rock minerals.</text>
    '''
    save_svg("cp2/svg-river-transport-erosion-hydraulic.svg", svg_wrap(960, 544, "River Energy (Hydraulic Radius), Erosion & Transportation", "How channel shape controls flow efficiency and how rivers erode and carry sediment downstream", "HKDSE Geography CP2 Core Syllabus Diagram (1.2–1.3)", body, PALETTE["blue"]))


# 3. CP2: Fluvial Landform Mechanics (Waterfall, Meander Cross-Section, Oxbow Lake & Levees)
def gen_cp2_fluvial_landforms():
    body = f'''
    <!-- Panel A: Waterfall & Gorge Retreat -->
    <rect x="28" y="80" width="292" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="42" y="103" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['navy']}">A. Waterfall Retreat &amp; Gorge</text>
    <text x="42" y="120" font-family="{FONT}" font-size="11" fill="{PALETTE['muted']}">Upper course — vertical erosion</text>

    <!-- Rock strata -->
    <rect x="44" y="160" width="160" height="32" fill="#94a3b8" stroke="{PALETTE['navy']}" stroke-width="1.5"/>
    <text x="120" y="180" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="#ffffff">Hard Cap Rock</text>
    <path d="M 44 192 L 175 192 Q 152 222, 186 254 L 304 254 L 304 282 L 44 282 Z" fill="#fde68a" stroke="{PALETTE['brown']}" stroke-width="1.5"/>
    <text x="105" y="232" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['brown']}">Less Resistant</text>
    <text x="105" y="246" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['brown']}">Soft Rock</text>

    <!-- Water flow & Plunge pool -->
    <path d="M 44 150 L 204 150 Q 218 150, 222 175 L 222 252 L 304 252" fill="none" stroke="#2563eb" stroke-width="9"/>
    <ellipse cx="222" cy="260" rx="28" ry="12" fill="#3b82f6" opacity="0.8"/>
    <text x="255" y="220" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Overhang</text>
    <line x1="252" y1="216" x2="198" y2="188" stroke="{PALETTE['red']}" stroke-width="1.5" marker-end="url(#arr-red)"/>
    <text x="232" y="280" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['blue']}">Plunge Pool</text>
    <!-- Retreat arrow -->
    <line x1="205" y1="138" x2="132" y2="138" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <text x="168" y="133" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Retreats upstream</text>

    <text x="42" y="312" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Step-by-Step Mechanism:</text>
    <text x="42" y="331" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">1. Hydraulic action &amp; abrasion undercut</text>
    <text x="54" y="346" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">softer underlying rock.</text>
    <text x="42" y="366" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">2. Swirling pebbles deepen plunge pool.</text>
    <text x="42" y="386" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">3. Unsupported hard cap rock collapses.</text>
    <text x="42" y="406" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">4. Repeated upstream retreat carves a</text>
    <text x="54" y="421" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">steep-sided gorge.</text>

    <!-- Panel B: Meander Cross-Section (Helicoidal Flow) -->
    <rect x="334" y="80" width="292" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="348" y="103" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['blue']}">B. Meander Bend Cross-Section</text>
    <text x="348" y="120" font-family="{FONT}" font-size="11" fill="{PALETTE['muted']}">Middle course — lateral erosion + deposition</text>

    <!-- Asymmetric channel cross-section -->
    <path d="M 350 185 L 382 185 L 478 232 Q 525 258, 566 254 L 580 172 L 610 172 L 610 278 L 350 278 Z" fill="#fed7aa" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <path d="M 398 193 L 576 193 L 566 254 Q 525 258, 478 232 Z" fill="#60a5fa" opacity="0.78"/>
    <!-- Point bar deposit -->
    <path d="M 398 193 L 478 232 L 456 234 L 382 195 Z" fill="#f59e0b"/>
    <!-- Helicoidal flow loop -->
    <path d="M 465 204 L 545 204 Q 558 216, 545 234 L 485 224" fill="none" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>
    <text x="422" y="160" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['amber']}">Inner Bank (Convex)</text>
    <text x="422" y="175" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Slow flow → Point Bar</text>
    <text x="556" y="150" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Outer Bank</text>
    <text x="556" y="164" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['red']}">Fast flow → River Cliff</text>
    <text x="528" y="241" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['navy']}">Deep Thalweg</text>

    <text x="348" y="312" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Why Meanders Are Asymmetric:</text>
    <text x="348" y="331" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Outer concave bank:</tspan> fastest current</text>
    <text x="360" y="346" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">(thalweg) undercuts steep <tspan font-weight="700">river cliff</tspan>.</text>
    <text x="348" y="366" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Helicoidal flow:</tspan> corkscrew current</text>
    <text x="360" y="381" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">sweeps eroded sediment across bed.</text>
    <text x="348" y="401" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Inner convex bank:</tspan> shallow, high</text>
    <text x="360" y="416" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">friction → deposition forms <tspan font-weight="700">slip-off slope</tspan>.</text>

    <!-- Panel C: Oxbow Lake Cut-Off & Floodplain Levees -->
    <rect x="640" y="80" width="292" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="654" y="103" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['teal']}">C. Oxbow Lake &amp; Natural Levees</text>
    <text x="654" y="120" font-family="{FONT}" font-size="11" fill="{PALETTE['muted']}">Middle-to-lower course evolution</text>

    <!-- Oxbow lake plan view box -->
    <rect x="654" y="132" width="264" height="146" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="664" y="150" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">1. Narrow Neck → 2. Flood Cut-Off</text>
    <!-- Stage 1 tight loop -->
    <path d="M 664 218 L 692 218 C 692 162, 756 162, 756 218 L 774 218" fill="none" stroke="#3b82f6" stroke-width="8"/>
    <line x1="704" y1="210" x2="744" y2="210" stroke="{PALETTE['red']}" stroke-width="2" stroke-dasharray="3,2"/>
    <text x="724" y="240" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['red']}">Neck narrows</text>

    <line x1="782" y1="205" x2="800" y2="205" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>

    <!-- Stage 2 straight channel + oxbow -->
    <path d="M 808 218 L 908 218" fill="none" stroke="#2563eb" stroke-width="8"/>
    <path d="M 832 204 C 832 162, 886 162, 886 204" fill="none" stroke="#60a5fa" stroke-width="7" stroke-linecap="round"/>
    <circle cx="834" cy="208" r="4" fill="#d97706"/><circle cx="884" cy="208" r="4" fill="#d97706"/>
    <text x="859" y="160" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['teal']}">Oxbow Lake</text>
    <text x="859" y="240" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['amber']}">Silt seals cut-off</text>

    <!-- Natural Levees cross section -->
    <rect x="654" y="290" width="264" height="188" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="664" y="310" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">Floodplain &amp; Natural Levees</text>
    <path d="M 664 388 L 728 386 Q 748 358, 760 364 L 770 400 L 802 400 L 812 364 Q 824 358, 844 386 L 908 388 L 908 416 L 664 416 Z" fill="#fde68a" stroke="{PALETTE['brown']}" stroke-width="1.6"/>
    <polygon points="764,376 808,376 802,400 770,400" fill="#3b82f6"/>
    <text x="744" y="352" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['brown']}">Levee</text>
    <text x="828" y="352" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['brown']}">Levee</text>
    <text x="786" y="434" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Flood overflows → coarse silt drops at banks</text>
    <text x="786" y="450" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">(raising levees); fine alluvium spreads</text>
    <text x="786" y="466" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">across flat, fertile floodplain.</text>
    '''
    save_svg("cp2/svg-fluvial-landforms-mechanics.svg", svg_wrap(960, 536, "Fluvial Landform Mechanics: Waterfalls, Meanders, Oxbow Lakes & Levees", "Step-by-step physical formation of key upper-, middle- and lower-course river landforms", "HKDSE Geography CP2 Core Syllabus Diagram (1.4 Fluvial Landforms)", body, PALETTE["blue"]))


# 4. CP2: Constructive vs Destructive Waves & Headland Erosion Sequence
def gen_cp2_coastal_waves_headland():
    body = f'''
    <!-- Top Left: Constructive Wave -->
    <rect x="28" y="80" width="442" height="196" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="103" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['teal']}">A. Constructive Waves (Beach-Building)</text>
    <text x="44" y="120" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Low height (&lt;1 m), long wavelength, low frequency (6–8/min)</text>
    <polygon points="330,220 455,172 455,232 330,232" fill="#fde68a" stroke="{PALETTE['brown']}" stroke-width="1.5"/>
    <path d="M 44 198 Q 115 174, 186 198 Q 257 220, 328 194 Q 368 184, 412 184" fill="none" stroke="#0284c7" stroke-width="3.5"/>
    <line x1="334" y1="196" x2="412" y2="176" stroke="{PALETTE['green']}" stroke-width="3.5" marker-end="url(#arr-green)"/>
    <line x1="406" y1="192" x2="368" y2="203" stroke="{PALETTE['amber']}" stroke-width="2" marker-end="url(#arr-amber)"/>
    <text x="372" y="166" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['green']}">Strong Swash</text>
    <text x="385" y="216" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['amber']}">Weak Backwash</text>
    <text x="44" y="256" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Swash &gt; Backwash → net deposition builds wide, gentle beaches.</text>

    <!-- Top Right: Destructive Wave -->
    <rect x="490" y="80" width="442" height="196" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="506" y="103" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">B. Destructive Waves (Beach-Eroding)</text>
    <text x="506" y="120" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">High plunging wave (&gt;1 m), short wavelength, high frequency (10–14/min)</text>
    <polygon points="815,220 916,158 916,232 815,232" fill="#fde68a" stroke="{PALETTE['brown']}" stroke-width="1.5"/>
    <path d="M 506 202 Q 542 152, 578 202 Q 614 152, 650 202 Q 686 152, 722 202 Q 768 148, 804 188" fill="none" stroke="#1d4ed8" stroke-width="3.5"/>
    <line x1="818" y1="192" x2="852" y2="177" stroke="{PALETTE['green']}" stroke-width="2" marker-end="url(#arr-green)"/>
    <line x1="886" y1="178" x2="796" y2="215" stroke="{PALETTE['red']}" stroke-width="3.5" marker-end="url(#arr-red)"/>
    <text x="850" y="164" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['green']}">Weak Swash</text>
    <text x="822" y="226" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Strong Backwash</text>
    <text x="506" y="256" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Backwash &gt; Swash → combs sand offshore; erodes cliffs &amp; headlands.</text>

    <!-- Bottom: Wave Refraction + Headland Erosion Sequence -->
    <rect x="28" y="290" width="904" height="214" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="314" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">C. Wave Refraction &amp; Headland Erosion Sequence (Crack → Cave → Arch → Stack → Stump)</text>

    <!-- Left sub-panel: Wave Refraction -->
    <rect x="44" y="328" width="320" height="162" rx="7" fill="#e0f2fe" stroke="{PALETTE['border']}"/>
    <path d="M 44 334 Q 100 336, 125 385 Q 152 418, 178 385 Q 204 352, 238 354 Q 272 356, 294 388 Q 320 416, 364 380 L 364 328 L 44 328 Z" fill="#bbf7d0" stroke="{PALETTE['green']}" stroke-width="1.5"/>
    <!-- Wave crests bending -->
    <path d="M 55 446 Q 152 440, 238 446 Q 305 442, 355 446" fill="none" stroke="#0284c7" stroke-width="1.8" stroke-dasharray="4,3"/>
    <path d="M 55 426 Q 152 414, 238 424 Q 305 414, 355 424" fill="none" stroke="#0284c7" stroke-width="1.8" stroke-dasharray="4,3"/>
    <!-- Orthogonals converging on headland -->
    <line x1="120" y1="454" x2="146" y2="404" stroke="{PALETTE['red']}" stroke-width="2" marker-end="url(#arr-red)"/>
    <line x1="185" y1="454" x2="160" y2="404" stroke="{PALETTE['red']}" stroke-width="2" marker-end="url(#arr-red)"/>
    <line x1="238" y1="454" x2="238" y2="365" stroke="{PALETTE['teal']}" stroke-width="1.8" marker-end="url(#arr-teal)"/>
    <text x="152" y="372" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Headland (Converges)</text>
    <text x="242" y="346" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">Bay (Diverges → Beach)</text>
    <text x="204" y="480" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['navy']}">Wave refraction concentrates energy on headlands</text>

    <!-- Right sub-panel: Crack -> Cave -> Arch -> Stack -> Stump -->
    <rect x="380" y="328" width="536" height="162" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <!-- Sea level -->
    <rect x="381" y="438" width="534" height="24" fill="#bae6fd" opacity="0.7"/>
    <!-- Cliff & stages -->
    <polygon points="396,358 552,358 552,442 396,442" fill="#cbd5e1" stroke="{PALETTE['slate']}" stroke-width="1.8"/>
    <!-- Crack -->
    <path d="M 426 442 L 430 412 L 424 392" fill="none" stroke="{PALETTE['red']}" stroke-width="2.2"/>
    <text x="426" y="350" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">1. Crack</text>
    <!-- Cave -->
    <path d="M 474 442 Q 488 398, 502 442 Z" fill="#1e293b"/>
    <text x="488" y="350" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">2. Cave</text>
    <!-- Arch -->
    <polygon points="568,358 686,358 686,442 652,442 652,395 602,395 602,442 568,442" fill="#cbd5e1" stroke="{PALETTE['slate']}" stroke-width="1.8"/>
    <path d="M 602 442 L 602 406 Q 627 380, 652 406 L 652 442 Z" fill="#e0f2fe"/>
    <text x="627" y="350" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">3. Sea Arch</text>
    <!-- Stack -->
    <polygon points="722,366 764,366 772,442 714,442" fill="#cbd5e1" stroke="{PALETTE['slate']}" stroke-width="1.8"/>
    <text x="743" y="350" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">4. Sea Stack</text>
    <!-- Stump -->
    <polygon points="824,420 866,420 874,442 816,442" fill="#cbd5e1" stroke="{PALETTE['slate']}" stroke-width="1.8"/>
    <text x="845" y="350" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">5. Stump</text>

    <!-- Arrows between stages -->
    <line x1="554" y1="398" x2="565" y2="398" stroke="{PALETTE['red']}" stroke-width="2" marker-end="url(#arr-red)"/>
    <line x1="690" y1="398" x2="714" y2="398" stroke="{PALETTE['red']}" stroke-width="2" marker-end="url(#arr-red)"/>
    <line x1="776" y1="422" x2="810" y2="422" stroke="{PALETTE['red']}" stroke-width="2" marker-end="url(#arr-red)"/>
    <text x="648" y="480" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">Hydraulic action &amp; abrasion widen joints → arch roof collapses → sea stack → wave-eroded stump</text>
    '''
    save_svg("cp2/svg-coastal-waves-headland-sequence.svg", svg_wrap(960, 544, "Coastal Wave Types, Wave Refraction & Headland Erosion", "Constructive vs. destructive waves and how wave energy concentrates on headlands", "HKDSE Geography CP2 Core Syllabus Diagram (Coastal Processes)", body, PALETTE["teal"]))


# 5. CP3: Cumulative Causation, Agglomeration Economies & Diseconomies
def gen_cp3_cumulative_causation():
    body = f'''
    <!-- Left: Cumulative Causation Loop -->
    <rect x="28" y="80" width="538" height="416" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['purple']}">A. Cumulative Causation Loop (“Growth Begets Growth”)</text>
    <text x="44" y="121" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Self-reinforcing clustering chain generating external agglomeration economies</text>

    <!-- 5 nodes arranged in a clean pentagon/cycle -->
    <rect x="195" y="136" width="204" height="54" rx="8" fill="{PALETTE['purple_soft']}" stroke="{PALETTE['purple']}" stroke-width="1.8"/>
    <text x="297" y="158" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['purple']}">1. Initial Advantage</text>
    <text x="297" y="176" text-anchor="middle" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Port, university, SEZ policy</text>

    <rect x="372" y="220" width="178" height="58" rx="8" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="1.8"/>
    <text x="461" y="242" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">2. Industrial Linkages</text>
    <text x="461" y="260" text-anchor="middle" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Backward (suppliers) &amp;</text>
    <text x="461" y="273" text-anchor="middle" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Forward (customers) move in</text>

    <rect x="340" y="324" width="210" height="56" rx="8" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}" stroke-width="1.8"/>
    <text x="445" y="346" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['teal']}">3. Skilled Labour Pool</text>
    <text x="445" y="364" text-anchor="middle" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Specialised workers &amp; training</text>

    <rect x="44" y="324" width="216" height="56" rx="8" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="1.8"/>
    <text x="152" y="346" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['green']}">4. Knowledge Spillover</text>
    <text x="152" y="364" text-anchor="middle" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">R&amp;D, ideas &amp; staff mobility</text>

    <rect x="44" y="220" width="184" height="58" rx="8" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.8"/>
    <text x="136" y="242" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">5. Shared Infrastructure</text>
    <text x="136" y="260" text-anchor="middle" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Ports, roads, power &amp; banks</text>

    <!-- Cycle arrows -->
    <path d="M 399 168 Q 445 178, 452 216" fill="none" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>
    <line x1="454" y1="278" x2="454" y2="320" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>
    <line x1="340" y1="352" x2="264" y2="352" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>
    <line x1="147" y1="324" x2="147" y2="282" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>
    <path d="M 147 220 Q 152 178, 191 168" fill="none" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>

    <!-- Centre label -->
    <text x="300" y="246" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Lower Unit Costs</text>
    <text x="300" y="263" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Attracts more firms</text>

    <!-- Internal vs External footer -->
    <rect x="44" y="400" width="506" height="82" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="420" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Internal vs. External Economies of Scale:</text>
    <text x="58" y="439" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Internal (within 1 large firm):</tspan> bulk buying, specialist machinery, cheaper bank loans.</text>
    <text x="58" y="458" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">External (shared by cluster):</tspan> linkages, labour pool, shared utilities, spillover (Silicon Valley, PRD).</text>

    <!-- Right: Agglomeration Diseconomies & Decentralisation -->
    <rect x="582" y="80" width="350" height="416" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="598" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">B. Tipping Point &amp; Decentralisation</text>
    <text x="598" y="121" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">When overcrowding turns benefits into extra costs</text>

    <!-- U-shaped average cost curve -->
    <rect x="598" y="136" width="318" height="168" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <line x1="628" y1="278" x2="898" y2="278" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <line x1="628" y1="154" x2="628" y2="278" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <text x="614" y="220" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}" transform="rotate(-90 614 220)">Unit Cost</text>
    <text x="763" y="295" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}">Cluster Size (No. of Firms)</text>

    <path d="M 642 172 Q 748 292, 884 168" fill="none" stroke="{PALETTE['blue']}" stroke-width="3.5"/>
    <line x1="758" y1="158" x2="758" y2="278" stroke="{PALETTE['red']}" stroke-width="1.5" stroke-dasharray="4,3"/>
    <text x="692" y="176" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['green']}">Agglomeration</text>
    <text x="692" y="190" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['green']}">Economies</text>
    <text x="828" y="176" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Diseconomies</text>
    <text x="828" y="190" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">(Costs Rise)</text>
    <text x="758" y="152" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['red']}">Optimal Point</text>

    <!-- Diseconomies bullets -->
    <rect x="598" y="316" width="318" height="166" rx="7" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}"/>
    <text x="612" y="338" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Agglomeration Diseconomies:</text>
    <text x="612" y="358" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Land shortage → soaring rent &amp; housing costs</text>
    <text x="612" y="376" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Labour shortage → rising wages &amp; poaching</text>
    <text x="612" y="394" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Traffic congestion → delayed deliveries</text>
    <text x="612" y="412" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Pollution &amp; strict environmental regulations</text>
    <line x1="612" y1="426" x2="900" y2="426" stroke="{PALETTE['red']}" stroke-width="1" opacity="0.4"/>
    <text x="612" y="445" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Result → Industrial Decentralisation:</text>
    <text x="612" y="463" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Firms move production to suburbs / inland / LDCs</text>
    <text x="612" y="476" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">(while keeping HQ &amp; R&amp;D in the core = Inertia).</text>
    '''
    save_svg("cp3/svg-cumulative-causation-agglomeration.svg", svg_wrap(960, 538, "Cumulative Causation, Agglomeration Economies & Diseconomies", "How initial advantages spark self-reinforcing clusters — and why overcrowding triggers decentralisation", "HKDSE Geography CP3 Core Syllabus Diagram (1.4 Agglomeration)", body, PALETTE["purple"]))


# 6. CP3: Deindustrialisation & Post-Industrial Restructuring
def gen_cp3_deindustrialisation():
    body = f'''
    <!-- Top: Factor-Flipping Chain -->
    <rect x="28" y="80" width="904" height="162" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['purple']}">A. Why Deindustrialisation Happens: Location Factors Flip Sign (HK → PRD Case)</text>

    <rect x="44" y="118" width="196" height="108" rx="8" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}"/>
    <text x="142" y="138" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">1. Push Factors (Core)</text>
    <text x="56" y="158" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Rising HK wages &amp; land rent</text>
    <text x="56" y="175" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Stricter pollution laws</text>
    <text x="56" y="192" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Automation cuts factory jobs</text>
    <text x="56" y="209" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Competition from LDCs</text>

    <line x1="242" y1="172" x2="266" y2="172" stroke="{PALETTE['navy']}" stroke-width="2.5" marker-end="url(#arr-navy)"/>

    <rect x="272" y="118" width="196" height="108" rx="8" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}"/>
    <text x="370" y="138" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">2. Pull &amp; Enablers</text>
    <text x="284" y="158" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• China Open Door (1978)</text>
    <text x="284" y="175" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Abundant cheap PRD labour</text>
    <text x="284" y="192" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Cheap land &amp; tax breaks</text>
    <text x="284" y="209" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Containers &amp; ICT lower friction</text>

    <line x1="470" y1="172" x2="494" y2="172" stroke="{PALETTE['navy']}" stroke-width="2.5" marker-end="url(#arr-navy)"/>

    <rect x="500" y="118" width="196" height="108" rx="8" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}"/>
    <text x="598" y="138" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">3. Relocation &amp; Impact</text>
    <text x="512" y="158" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• “Front Shop, Back Factory”</text>
    <text x="512" y="175" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Factory closures in HK</text>
    <text x="512" y="192" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Structural unemployment</text>
    <text x="512" y="209" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Vacant industrial estates</text>

    <line x1="698" y1="172" x2="722" y2="172" stroke="{PALETTE['navy']}" stroke-width="2.5" marker-end="url(#arr-navy)"/>

    <rect x="728" y="118" width="188" height="108" rx="8" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}"/>
    <text x="822" y="138" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['teal']}">4. Restructuring</text>
    <text x="740" y="158" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Shift to finance &amp; logistics</text>
    <text x="740" y="175" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Worker retraining (ERB)</text>
    <text x="740" y="192" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Reindustrialisation / R&amp;D</text>
    <text x="740" y="209" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Revitalise old factory blocks</text>

    <!-- Bottom Left: Sectoral Employment Shift Graph -->
    <rect x="28" y="256" width="522" height="236" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="280" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">B. Structural Shift Model (Employment Share Over Time)</text>

    <rect x="44" y="292" width="490" height="186" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <line x1="88" y1="444" x2="514" y2="444" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <line x1="88" y1="312" x2="88" y2="444" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <text x="64" y="382" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}" transform="rotate(-90 64 382)">% Workforce</text>

    <!-- Vertical stage dividers -->
    <line x1="226" y1="312" x2="226" y2="444" stroke="{PALETTE['border']}" stroke-dasharray="4,3"/>
    <line x1="370" y1="312" x2="370" y2="444" stroke="{PALETTE['border']}" stroke-dasharray="4,3"/>
    <text x="157" y="462" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['muted']}">Pre-Industrial</text>
    <text x="298" y="462" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['muted']}">Industrial Peak</text>
    <text x="442" y="462" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['muted']}">Post-Industrial</text>

    <!-- Primary curve -->
    <path d="M 92 332 Q 180 355, 250 412 T 508 438" fill="none" stroke="{PALETTE['green']}" stroke-width="3"/>
    <text x="112" y="328" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['green']}">Primary</text>
    <!-- Secondary curve -->
    <path d="M 92 430 Q 200 410, 296 346 Q 370 368, 508 426" fill="none" stroke="{PALETTE['red']}" stroke-width="3.2"/>
    <text x="296" y="338" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Secondary (Manufacturing)</text>
    <!-- Tertiary / Quaternary curve -->
    <path d="M 92 436 Q 230 426, 340 374 T 508 322" fill="none" stroke="{PALETTE['blue']}" stroke-width="3.2"/>
    <text x="435" y="324" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['blue']}">Tertiary &amp; Quaternary</text>

    <!-- Deindustrialisation bracket -->
    <line x1="322" y1="366" x2="438" y2="404" stroke="{PALETTE['red']}" stroke-width="1.8" stroke-dasharray="3,2" marker-end="url(#arr-red)"/>
    <text x="444" y="395" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['red']}">Deindustrialisation</text>

    <!-- Bottom Right: Short-Run vs Long-Run Impacts -->
    <rect x="566" y="256" width="366" height="236" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="582" y="280" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['teal']}">C. Short-Run Pain vs. Long-Run Gains</text>

    <rect x="582" y="294" width="334" height="86" rx="7" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}"/>
    <text x="596" y="314" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Short-Run Challenges (e.g. UK Rust Belt / 1990s HK)</text>
    <text x="596" y="333" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Sharp drop in manufacturing jobs &amp; linked suppliers</text>
    <text x="596" y="350" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Skills mismatch → persistent structural unemployment</text>
    <text x="596" y="367" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Urban decay &amp; widened income gap without retraining</text>

    <rect x="582" y="392" width="334" height="86" rx="7" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}"/>
    <text x="596" y="412" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['green']}">Long-Run Restructuring Opportunities</text>
    <text x="596" y="431" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Higher-value GDP (finance, trade, IT, R&amp;D hubs)</text>
    <text x="596" y="448" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Cleaner local urban air &amp; land freed for redevelopment</text>
    <text x="596" y="465" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• High-tech reindustrialisation (HK Science Park / InnoPark)</text>
    '''
    save_svg("cp3/svg-deindustrialisation-restructuring.svg", svg_wrap(960, 534, "Deindustrialisation & Post-Industrial Economic Restructuring", "How changing location factors drive manufacturing relocation and sectoral shifts in Hong Kong and MDCs", "HKDSE Geography CP3 Core Syllabus Diagram (1.6 Deindustrialisation)", body, PALETTE["purple"]))


# 7. CP4: Three Pillars of Sustainable Development & HK Planning Conflict Triangle
def gen_cp4_pillars_conflicts():
    body = f'''
    <!-- Left: Three Interlocking Pillars -->
    <rect x="28" y="80" width="440" height="416" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['teal']}">A. Three Pillars of Sustainable Development</text>
    <text x="44" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">WCED (1987): Meet present needs without compromising future generations</text>

    <!-- Venn Circles -->
    <circle cx="248" cy="216" r="76" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="2.2" opacity="0.78"/>
    <circle cx="192" cy="310" r="76" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="2.2" opacity="0.75"/>
    <circle cx="304" cy="310" r="76" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="2.2" opacity="0.75"/>

    <text x="248" y="182" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['green']}">Environmental</text>
    <text x="248" y="198" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Low carbon, clean air,</text>
    <text x="248" y="212" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">biodiversity &amp; carrying cap.</text>

    <text x="166" y="324" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">Social Equity</text>
    <text x="166" y="340" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Affordable housing,</text>
    <text x="166" y="354" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">community &amp; heritage</text>

    <text x="330" y="324" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['amber']}">Economic Growth</text>
    <text x="330" y="340" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Jobs, competitiveness,</text>
    <text x="330" y="354" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">fiscal feasibility</text>

    <!-- Center sweet spot -->
    <circle cx="248" cy="276" r="34" fill="{PALETTE['teal']}" opacity="0.92"/>
    <text x="248" y="273" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#ffffff">Balanced</text>
    <text x="248" y="287" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="#ffffff">City</text>

    <rect x="44" y="406" width="408" height="76" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="426" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Two Core Exam Tests:</text>
    <text x="58" y="445" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">1. <tspan font-weight="700">Inter-generational equity:</tspan> Does today’s policy borrow from tomorrow?</text>
    <text x="58" y="464" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">2. <tspan font-weight="700">Intra-generational equity:</tspan> Who pays the cost vs. who gets the benefit?</text>

    <!-- Right: HK Planning Conflict Matrix -->
    <rect x="486" y="80" width="446" height="416" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="502" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">B. Hong Kong Planning Conflicts &amp; Trade-Offs</text>
    <text x="502" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">Why sustainable planning always involves tough land-use compromises</text>

    <!-- Conflict 1 -->
    <rect x="502" y="136" width="414" height="106" rx="8" fill="#ffffff" stroke="{PALETTE['green']}" stroke-width="1.6"/>
    <text x="516" y="157" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['green']}">1. Development vs. Environmental Conservation</text>
    <text x="516" y="176" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Land-use:</tspan> Housing supply vs. Country Parks, wetlands &amp; marine life.</text>
    <text x="516" y="194" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">HK Cases:</tspan> Northern Metropolis vs. San Tin fishponds; Kau Yi Chau reclamation</text>
    <text x="526" y="210" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">vs. marine ecology &amp; high construction carbon.</text>
    <text x="516" y="230" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">Mitigation: Prioritise brownfield sites + ecological compensation (Wetland Park).</text>

    <!-- Conflict 2 -->
    <rect x="502" y="254" width="414" height="106" rx="8" fill="#ffffff" stroke="{PALETTE['blue']}" stroke-width="1.6"/>
    <text x="516" y="275" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">2. Urban Renewal vs. Social Equity &amp; Heritage</text>
    <text x="516" y="294" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Gentrification risk:</tspan> Redevelopment upgrades safety &amp; open space, but raises</text>
    <text x="526" y="310" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">rents and displaces elderly &amp; street shops (Wan Chai, Sham Shui Po).</text>
    <text x="516" y="328" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Heritage loss:</tspan> Demolishing historic tong lau destroys community identity.</text>
    <text x="516" y="348" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">Mitigation: 4R strategy — Rehabilitation &amp; Revitalisation (e.g. Blue House).</text>

    <!-- Conflict 3 -->
    <rect x="502" y="372" width="414" height="110" rx="8" fill="#ffffff" stroke="{PALETTE['amber']}" stroke-width="1.6"/>
    <text x="516" y="393" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">3. Short-Term Cost vs. Long-Term Feasibility</text>
    <text x="516" y="412" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Fiscal &amp; political friction:</tspan> Green transport, sponge-city retrofits &amp; waste</text>
    <text x="526" y="428" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">charging carry immediate financial/inconvenience costs (NIMBYism).</text>
    <text x="516" y="446" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Stakeholder clash:</tspan> Developers (profit) vs. NGOs (ecology) vs. residents (rent).</text>
    <text x="516" y="467" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">Evaluation key: Balance all 3 pillars via consultation &amp; phased funding.</text>
    '''
    save_svg("cp4/svg-sustainable-pillars-conflicts.svg", svg_wrap(960, 538, "Sustainable Development: Three Pillars & Hong Kong Planning Conflicts", "Evaluating urban renewal, land supply and conservation trade-offs across economic, social and environmental pillars", "HKDSE Geography CP4 Core Syllabus Diagram (4.1 & 4.6)", body, PALETTE["teal"]))


# 8. CP5: Soil Water Balance (P, Ep, Ea) & Saline Soil vs Salinisation
def gen_cp5_soil_water_balance():
    body = f'''
    <!-- Left: Seasonal Soil Water Balance Graph -->
    <rect x="28" y="80" width="576" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['amber']}">A. Soil Water Balance Graph (P vs. Ep vs. Ea)</text>
    <text x="44" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">Mediterranean / Semi-arid seasonal pattern (e.g. Southern California)</text>

    <!-- Chart area -->
    <rect x="44" y="134" width="544" height="248" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>

    <!-- Shaded zones inside chart (x: 92..560, y: 155..345) -->
    <!-- Surplus (Jan-Mar: x 92..195) -->
    <path d="M 92 215 Q 145 208, 195 256 L 195 256 Q 145 292, 92 310 Z" fill="#93c5fd" opacity="0.55"/>
    <!-- Soil Moisture Utilisation (Mar-May: x 195..272) -->
    <path d="M 195 256 Q 235 210, 272 184 L 272 288 Q 235 278, 195 256 Z" fill="#fde68a" opacity="0.65"/>
    <!-- Water Deficit (May-Sep: x 272..448) -->
    <path d="M 272 184 Q 360 148, 448 214 L 448 312 Q 360 338, 272 288 Z" fill="#fecaca" opacity="0.7"/>
    <!-- Soil Moisture Recharge (Sep-Nov: x 448..510) -->
    <path d="M 448 264 Q 480 238, 510 220 L 510 296 Q 480 278, 448 264 Z" fill="#bbf7d0" opacity="0.7"/>
    <!-- Winter Surplus (Nov-Dec: x 510..560) -->
    <path d="M 510 220 L 560 212 L 560 308 L 510 296 Z" fill="#93c5fd" opacity="0.55"/>

    <!-- Axes -->
    <line x1="92" y1="346" x2="564" y2="346" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <line x1="92" y1="150" x2="92" y2="346" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <text x="64" y="252" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}" transform="rotate(-90 64 252)">Water (mm / month)</text>

    <!-- Month labels -->
    <text x="108" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">J</text>
    <text x="148" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">F</text>
    <text x="188" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">M</text>
    <text x="228" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">A</text>
    <text x="268" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">M</text>
    <text x="308" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">J</text>
    <text x="348" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">J</text>
    <text x="388" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">A</text>
    <text x="428" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">S</text>
    <text x="468" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">O</text>
    <text x="508" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">N</text>
    <text x="548" y="362" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">D</text>

    <!-- Curves: Ep (red), P (blue), Ea (green dashed) -->
    <!-- Ep: low in winter, peaks in summer -->
    <path d="M 92 310 Q 150 296, 195 256 Q 275 162, 355 158 Q 435 164, 480 264 Q 515 298, 560 308" fill="none" stroke="{PALETTE['red']}" stroke-width="3"/>
    <!-- P: high in winter, drops to near zero in summer -->
    <path d="M 92 215 Q 150 208, 195 256 Q 250 315, 355 335 Q 430 326, 480 250 Q 515 220, 560 212" fill="none" stroke="{PALETTE['blue']}" stroke-width="3"/>
    <!-- Ea: follows Ep when wet/utilising, drops to P in deficit -->
    <path d="M 92 310 Q 150 296, 195 256 Q 238 228, 272 288 Q 355 335, 448 312 Q 480 278, 510 296 L 560 308" fill="none" stroke="{PALETTE['green']}" stroke-width="2.8" stroke-dasharray="6,3"/>

    <!-- Zone Labels -->
    <text x="136" y="256" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['blue']}">Surplus</text>
    <text x="234" y="246" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['brown']}">Util.</text>
    <text x="355" y="238" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Water Deficit</text>
    <text x="355" y="253" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['red']}">(P &lt; Ep; Ea &lt; Ep)</text>
    <text x="496" y="284" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['green']}">Rech.</text>

    <!-- Legend strip -->
    <line x1="104" y1="373" x2="128" y2="373" stroke="{PALETTE['blue']}" stroke-width="3"/><text x="133" y="377" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['blue']}">P (Precipitation)</text>
    <line x1="242" y1="373" x2="266" y2="373" stroke="{PALETTE['red']}" stroke-width="3"/><text x="271" y="377" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Ep (Potential Evap.)</text>
    <line x1="398" y1="373" x2="422" y2="373" stroke="{PALETTE['green']}" stroke-width="2.8" stroke-dasharray="5,3"/><text x="427" y="377" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['green']}">Ea (Actual Evap.)</text>

    <!-- Core rules box -->
    <rect x="44" y="394" width="544" height="88" rx="7" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}"/>
    <text x="58" y="414" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['brown']}">Golden HKDSE Exam Rules (Always True: Ea ≤ Ep)</text>
    <text x="58" y="433" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">When P &gt; Ep (Wet):</tspan> Soil moisture surplus → <tspan font-weight="700">Ea = Ep</tspan>; excess drains as runoff / leaching.</text>
    <text x="58" y="451" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">When P &lt; Ep (Dry):</tspan> Soil dries out → <tspan font-weight="700">Ea = P &lt; Ep</tspan>; capillary action pulls salts UP.</text>
    <text x="58" y="469" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Trap:</tspan> Ea can NEVER exceed Ep (evaporation cannot beat atmospheric demand).</text>

    <!-- Right: Natural Saline Soil vs Human Salinisation -->
    <rect x="618" y="80" width="314" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="634" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">B. Saline Soil vs. Salinisation</text>
    <text x="634" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">Most common CP5 exam distinction</text>

    <!-- Natural -->
    <rect x="634" y="136" width="282" height="152" rx="8" fill="#ffffff" stroke="{PALETTE['amber']}" stroke-width="1.6"/>
    <text x="648" y="158" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['amber']}">1. Saline Soil (Natural State)</text>
    <text x="648" y="178" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Cause:</tspan> Arid climate (P &lt;&lt; Ep)</text>
    <text x="648" y="196" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Mechanism:</tspan> Little rain to leach natural</text>
    <text x="658" y="211" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">mineral salts downward.</text>
    <text x="648" y="230" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Example:</tspan> Imperial Valley natural</text>
    <text x="658" y="245" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">desert floor before farming.</text>
    <text x="648" y="272" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['muted']}">“This land is naturally saline.”</text>

    <!-- Human-induced -->
    <rect x="634" y="302" width="282" height="180" rx="8" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.6"/>
    <text x="648" y="324" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['red']}">2. Salinisation (Human Process)</text>
    <text x="648" y="344" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Cause:</tspan> Over-irrigation + poor drainage</text>
    <text x="648" y="362" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Step 1:</tspan> Excess water raises water table</text>
    <text x="648" y="380" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Step 2:</tspan> Capillary action pulls dissolved</text>
    <text x="658" y="395" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">NaCl upward through soil pores.</text>
    <text x="648" y="413" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Step 3:</tspan> Intense sun evaporates water →</text>
    <text x="658" y="428" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">toxic white salt crust left on topsoil.</text>
    <text x="648" y="452" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">Fix: Drip irrigation + subsurface drains +</text>
    <text x="648" y="468" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">flushing with low-salt water.</text>
    '''
    save_svg("cp5/svg-soil-water-balance-pe-ea.svg", svg_wrap(960, 538, "Soil Water Balance (P / Ep / Ea) & Salinisation Distinction", "Reading seasonal surplus/deficit water balance curves and separating natural saline soil from human-induced salinisation", "HKDSE Geography CP5 Common Mistakes & Concepts Guide", body, PALETTE["amber"]))


# 9. CP5: Famine Interaction Model & Vicious Cycle
def gen_cp5_famine_interaction():
    body = f'''
    <!-- Top Row: Physical Triggers vs Human Root Causes -->
    <rect x="28" y="80" width="432" height="122" rx="10" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.8"/>
    <text x="44" y="103" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['brown']}">Physical Triggers (Hazard ≠ Famine Alone)</text>
    <text x="44" y="124" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">• Low, unreliable semi-arid rainfall &amp; prolonged drought (Sahel)</text>
    <text x="44" y="142" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">• Extreme heat, climate change &amp; locust/pest outbreaks</text>
    <text x="44" y="160" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">• Infertile, sandy soils vulnerable to wind &amp; rain erosion</text>
    <text x="44" y="184" font-family="{FONT}" font-size="10.8" font-weight="700" fill="{PALETTE['amber']}">Same drought in California → crop insurance &amp; imports (no famine)</text>

    <rect x="500" y="80" width="432" height="122" rx="10" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <text x="516" y="103" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['red']}">Human Root Causes (Turn Hazard into Famine)</text>
    <text x="516" y="124" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">• Rapid population growth → pressure on marginal dryland</text>
    <text x="516" y="142" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">• Poverty &amp; low purchasing power (food access &amp; distribution fail)</text>
    <text x="516" y="160" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">• Armed conflict, weak governance, poor roads &amp; grain storage</text>
    <text x="516" y="184" font-family="{FONT}" font-size="10.8" font-weight="700" fill="{PALETTE['red']}">Famine = collapse of BOTH food supply AND food access</text>

    <!-- Converging arrows into vicious cycle -->
    <line x1="280" y1="202" x2="365" y2="232" stroke="{PALETTE['amber']}" stroke-width="2.5" marker-end="url(#arr-amber)"/>
    <line x1="680" y1="202" x2="595" y2="232" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>

    <!-- Middle: Vicious Cycle of Land Degradation & Famine -->
    <rect x="28" y="236" width="904" height="154" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="259" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['navy']}">Vicious Cycle of Dryland Degradation &amp; Chronic Famine</text>

    <rect x="44" y="274" width="192" height="72" rx="8" fill="#ffffff" stroke="{PALETTE['red']}" stroke-width="1.6"/>
    <text x="140" y="295" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">1. Over-Use of Land</text>
    <text x="140" y="313" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Overcultivation, overgrazing,</text>
    <text x="140" y="328" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">fuelwood cutting</text>

    <line x1="236" y1="310" x2="262" y2="310" stroke="{PALETTE['red']}" stroke-width="2.4" marker-end="url(#arr-red)"/>

    <rect x="268" y="274" width="192" height="72" rx="8" fill="#ffffff" stroke="{PALETTE['amber']}" stroke-width="1.6"/>
    <text x="364" y="295" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['amber']}">2. Soil Degradation</text>
    <text x="364" y="313" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Vegetation lost, topsoil</text>
    <text x="364" y="328" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">eroded → desertification</text>

    <line x1="460" y1="310" x2="486" y2="310" stroke="{PALETTE['red']}" stroke-width="2.4" marker-end="url(#arr-red)"/>

    <rect x="492" y="274" width="192" height="72" rx="8" fill="#ffffff" stroke="{PALETTE['red']}" stroke-width="1.6"/>
    <text x="588" y="295" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">3. Falling Farm Output</text>
    <text x="588" y="313" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Crop failure, livestock death,</text>
    <text x="588" y="328" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">soaring local food prices</text>

    <line x1="684" y1="310" x2="710" y2="310" stroke="{PALETTE['red']}" stroke-width="2.4" marker-end="url(#arr-red)"/>

    <rect x="716" y="274" width="200" height="72" rx="8" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <text x="816" y="295" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">4. Poverty &amp; Famine</text>
    <text x="816" y="313" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Malnutrition, weak labour,</text>
    <text x="816" y="328" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">no capital to invest</text>

    <!-- Return feedback arrow -->
    <path d="M 816 346 L 816 374 L 140 374 L 140 350" fill="none" stroke="{PALETTE['red']}" stroke-width="2.2" stroke-dasharray="5,3" marker-end="url(#arr-red)"/>
    <text x="480" y="368" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Desperate survival forces even heavier use of marginal land</text>

    <!-- Bottom: Breaking the Cycle (Relief vs Long-Term) -->
    <rect x="28" y="402" width="442" height="92" rx="9" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}"/>
    <text x="44" y="424" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">Short-Term Emergency Relief (Breaks Step 4 Immediately)</text>
    <text x="44" y="443" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Food aid (WFP), clean water, cash transfers &amp; medical nutrition</text>
    <text x="44" y="460" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Limitation:</tspan> Saves lives now, but chronic free food aid can</text>
    <text x="54" y="476" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">undercut local farmers and create dependency.</text>

    <rect x="490" y="402" width="442" height="92" rx="9" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}"/>
    <text x="506" y="424" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['green']}">Long-Term Solutions (Break Steps 1–3 Permanently)</text>
    <text x="506" y="443" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Low-cost soil/water conservation (zai pits, stone bunds, Great Green Wall)</text>
    <text x="506" y="460" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Drought-tolerant seeds, rural roads/storage, family planning &amp; peace</text>
    <text x="506" y="476" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Builds self-reliant yields &amp; household income resilience.</text>
    '''
    save_svg("cp5/svg-famine-interaction-vicious-cycle.svg", svg_wrap(960, 536, "Famine Interaction Model: Triggers, Root Causes & Breaking the Cycle", "Distinguishing physical hazards from human root causes, and emergency relief from long-term food security", "HKDSE Geography CP5 Core Syllabus Diagram (5.4–5.5)", body, PALETTE["amber"]))


# 10. CP6: Rainforest Energy Flow (10% Rule) vs Cyclic Nutrient Flow
def gen_cp6_energy_pyramid():
    body = f'''
    <!-- Left: One-Way Energy Pyramid (10% Rule) -->
    <rect x="28" y="80" width="548" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['green']}">A. One-Way Energy Flow &amp; 10% Transfer Rule</text>
    <text x="44" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">Energy enters from the Sun and dissipates as heat — it is NEVER recycled</text>

    <!-- Sun input -->
    <circle cx="92" cy="170" r="24" fill="#facc15" stroke="{PALETTE['amber']}" stroke-width="2"/>
    <text x="92" y="174" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['brown']}">SUN</text>
    <path d="M 92 196 L 92 404 L 122 404" fill="none" stroke="{PALETTE['amber']}" stroke-width="3" marker-end="url(#arr-amber)"/>
    <text x="82" y="305" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['amber']}" transform="rotate(-90 82 305)">Solar Radiation Input</text>

    <!-- 4 Trophic Pyramid Tiers -->
    <!-- Tier 4: Tertiary -->
    <polygon points="246,154 338,154 360,208 224,208" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <text x="292" y="178" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Tertiary Consumers</text>
    <text x="292" y="195" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Jaguar / Eagle · 10 kJ</text>

    <!-- Tier 3: Secondary -->
    <polygon points="214,218 370,218 396,274 188,274" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.8"/>
    <text x="292" y="242" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['amber']}">Secondary Consumers</text>
    <text x="292" y="260" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Snakes, frogs, birds · 100 kJ</text>

    <!-- Tier 2: Primary -->
    <polygon points="178,284 406,284 434,344 150,344" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="1.8"/>
    <text x="292" y="310" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['blue']}">Primary Consumers (Herbivores)</text>
    <text x="292" y="328" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Insects, monkeys, sloths · 1,000 kJ</text>

    <!-- Tier 1: Producers -->
    <polygon points="138,354 446,354 474,424 110,424" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="2"/>
    <text x="292" y="384" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['green']}">Producers (Rainforest Vegetation)</text>
    <text x="292" y="403" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Photosynthesis captures sunlight · 10,000 kJ</text>

    <!-- 10% up arrows -->
    <text x="126" y="330" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['green']}">~10% up</text>
    <text x="152" y="260" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['green']}">~10% up</text>
    <text x="186" y="192" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['green']}">~10% up</text>

    <!-- 90% Heat loss arrows to right -->
    <line x1="358" y1="181" x2="492" y2="181" stroke="{PALETTE['red']}" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>
    <line x1="392" y1="246" x2="492" y2="246" stroke="{PALETTE['red']}" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>
    <line x1="428" y1="314" x2="492" y2="314" stroke="{PALETTE['red']}" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>
    <line x1="468" y1="388" x2="492" y2="388" stroke="{PALETTE['red']}" stroke-width="2" stroke-dasharray="4,3" marker-end="url(#arr-red)"/>

    <rect x="498" y="156" width="64" height="262" rx="6" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}"/>
    <text x="530" y="286" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}" transform="rotate(-90 530 286)">~90% Lost as Respiration Heat</text>

    <text x="44" y="454" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Explains why food chains rarely exceed 4–5 levels &amp; top predators are rare.</text>
    <text x="44" y="472" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• High year-round equatorial insolation supports huge producer biomass &amp; biodiversity.</text>

    <!-- Right: Energy vs Nutrient Flow + Dynamic Equilibrium -->
    <rect x="592" y="80" width="340" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="608" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">B. Key Comparison &amp; Equilibrium</text>

    <rect x="608" y="122" width="308" height="162" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="622" y="144" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Energy Flow vs. Nutrient Cycle</text>
    <line x1="622" y1="154" x2="902" y2="154" stroke="{PALETTE['border']}"/>
    <text x="622" y="174" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['amber']}">Energy Flow = ONE-WAY (Open)</text>
    <text x="622" y="191" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Sun → Plants → Animals → Lost as heat.</text>
    <text x="622" y="207" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Requires continuous solar input.</text>
    <text x="622" y="232" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['green']}">Nutrient Flow = CYCLIC (Closed)</text>
    <text x="622" y="249" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Biomass → Litter → Decomposers (fungi,</text>
    <text x="622" y="265" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">bacteria) → Soil → Rapid root uptake.</text>

    <rect x="608" y="298" width="308" height="180" rx="8" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}" stroke-width="1.6"/>
    <text x="622" y="320" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['teal']}">Dynamic Ecological Equilibrium</text>
    <text x="622" y="340" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Negative feedback</tspan> keeps natural systems</text>
    <text x="632" y="355" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">stable: small tree-fall gap → rapid pioneer</text>
    <text x="632" y="370" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">regrowth restores canopy.</text>
    <text x="622" y="394" font-family="{FONT}" font-size="11" fill="{PALETTE['red']}">• <tspan font-weight="700">Tipping point (Clear-felling):</tspan> large-scale</text>
    <text x="632" y="409" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">deforestation breaks nutrient &amp; moisture</text>
    <text x="632" y="424" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">cycles → ecosystem flips to degraded</text>
    <text x="632" y="439" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">scrub/savanna (cannot self-recover fast).</text>
    '''
    save_svg("cp6/svg-rainforest-energy-pyramid.svg", svg_wrap(960, 536, "Rainforest Energy Flow (10% Rule), Nutrient Cycling & Equilibrium", "Why energy flows one-way while nutrients recycle, and how clear-felling breaks ecological equilibrium", "HKDSE Geography CP6 Core Syllabus Diagram (6.4 Energy Flow)", body, PALETTE["green"]))


# 11. CP6 & CP7: Carbon Sink vs Source & Avoidance / Removal / Storage
def gen_cp6_carbon_sink_source():
    body = f'''
    <!-- Top Left: Intact Forest = Carbon Sink -->
    <rect x="28" y="80" width="442" height="236" rx="10" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="1.8"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['green']}">A. Intact Rainforest = Net Carbon Sink</text>
    <text x="44" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">Photosynthesis uptake exceeds respiration &amp; decay</text>

    <!-- Atmosphere pill -->
    <rect x="132" y="134" width="232" height="32" rx="16" fill="#ffffff" stroke="{PALETTE['blue']}" stroke-width="1.6"/>
    <text x="248" y="154" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['blue']}">Atmosphere (CO&#8322; Reservoir)</text>

    <!-- Thick down arrow (Photosynthesis) -->
    <line x1="186" y1="168" x2="186" y2="232" stroke="{PALETTE['green']}" stroke-width="5" marker-end="url(#arr-green)"/>
    <text x="174" y="200" text-anchor="end" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['green']}">Photosynthesis</text>
    <text x="174" y="214" text-anchor="end" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">(Large CO&#8322; uptake)</text>

    <!-- Thin up arrow (Respiration) -->
    <line x1="308" y1="234" x2="308" y2="172" stroke="{PALETTE['amber']}" stroke-width="2.2" marker-end="url(#arr-amber)"/>
    <text x="320" y="200" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['amber']}">Respiration</text>
    <text x="320" y="214" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">(Smaller release)</text>

    <!-- Forest store box -->
    <rect x="64" y="240" width="368" height="62" rx="8" fill="#15803d"/>
    <text x="248" y="264" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#ffffff">Living Biomass + Soil Carbon Store</text>
    <text x="248" y="284" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#dcfce7">Carbon locked in trunks, roots, litter &amp; peat soils</text>

    <!-- Top Right: Deforested / Burned = Carbon Source (Double Impact) -->
    <rect x="490" y="80" width="442" height="236" rx="10" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <text x="506" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">B. Deforestation = Carbon Source (Double Impact!)</text>
    <text x="506" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">Exam key: State BOTH carbon release AND lost absorption</text>

    <!-- Atmosphere pill -->
    <rect x="594" y="134" width="232" height="32" rx="16" fill="#ffffff" stroke="{PALETTE['red']}" stroke-width="1.6"/>
    <text x="710" y="154" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Atmosphere (+CO&#8322; Rise)</text>

    <!-- Blocked down arrow -->
    <line x1="636" y1="168" x2="636" y2="226" stroke="{PALETTE['muted']}" stroke-width="2" stroke-dasharray="4,3"/>
    <text x="636" y="206" text-anchor="middle" font-family="{FONT}" font-size="18" font-weight="700" fill="{PALETTE['red']}">×</text>
    <text x="622" y="196" text-anchor="end" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">1. Lost Sink</text>
    <text x="622" y="211" text-anchor="end" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Fewer trees absorb CO&#8322;</text>

    <!-- Thick up arrow (Burning + Decay) -->
    <line x1="766" y1="234" x2="766" y2="172" stroke="{PALETTE['red']}" stroke-width="5.5" marker-end="url(#arr-red)"/>
    <text x="780" y="196" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">2. Direct Release</text>
    <text x="780" y="211" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Burning + peat oxidation</text>

    <!-- Cleared land box -->
    <rect x="526" y="240" width="368" height="62" rx="8" fill="#78350f"/>
    <text x="710" y="264" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="#ffffff">Cleared / Burned Land &amp; Drained Peatland</text>
    <text x="710" y="284" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#fde68a">Stored biomass &amp; soil carbon oxidises rapidly into CO&#8322;</text>

    <!-- Bottom: Avoidance vs Removal vs Storage (CP7 7.19 distinction) -->
    <rect x="28" y="330" width="904" height="164" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="354" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">C. Climate Policy Distinction: Avoidance vs. Removal vs. Storage (CP7 7.19)</text>

    <rect x="44" y="368" width="280" height="112" rx="8" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}"/>
    <text x="58" y="390" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">1. Avoidance (Stop Emissions)</text>
    <text x="58" y="410" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Prevent CO&#8322; from entering air at all.</text>
    <text x="58" y="428" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Solar/wind, EVs, energy efficiency,</text>
    <text x="68" y="444" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">halting deforestation.</text>
    <text x="58" y="466" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}">Priority #1 — cheapest &amp; permanent.</text>

    <rect x="340" y="368" width="280" height="112" rx="8" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}"/>
    <text x="354" y="390" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['green']}">2. Removal (Pull CO&#8322; Out)</text>
    <text x="354" y="410" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Draw existing CO&#8322; out of atmosphere.</text>
    <text x="354" y="428" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Reforestation, mangrove restoration,</text>
    <text x="364" y="444" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Direct Air Capture (DAC).</text>
    <text x="354" y="466" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}">Residual tool for hard-to-abate sectors.</text>

    <rect x="636" y="368" width="280" height="112" rx="8" fill="{PALETTE['purple_soft']}" stroke="{PALETTE['purple']}"/>
    <text x="650" y="390" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['purple']}">3. Storage (Lock CO&#8322; Away)</text>
    <text x="650" y="410" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Keep captured CO&#8322; out of air long-term.</text>
    <text x="650" y="428" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Natural (forest biomass, soils, ocean)</text>
    <text x="660" y="444" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">or Engineered (CCS in deep rock).</text>
    <text x="650" y="466" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Risk: Forest fires/leaks re-release carbon.</text>
    '''
    save_svg("cp6/svg-carbon-sink-vs-source-sequestration.svg", svg_wrap(960, 536, "Forest Carbon Cycle (Sink vs. Source) & Carbon Sequestration", "How deforestation flips forests from carbon sinks to sources, and the avoidance / removal / storage distinction", "HKDSE Geography CP6 (6.8) & CP7 (7.19) Core Syllabus Diagram", body, PALETTE["green"]))


# 12a. CP7: Main Greenhouse Gases — Abundance vs Potency (GWP-100) & Human Sources
def gen_cp7_ghg_potency():
    body = f'''
    <!-- Left: Visual Comparison Cards -->
    <rect x="28" y="80" width="904" height="328" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">Key Exam Rule: Most Abundant Gas (CO&#8322;) ≠ Strongest Per-Molecule Gas (HFCs / CFCs)</text>
    <text x="44" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">Total warming impact = Atmospheric Concentration × Global Warming Potential (GWP-100) × Atmospheric Lifetime</text>

    <!-- Column headers -->
    <rect x="44" y="134" width="872" height="28" rx="5" fill="{PALETTE['navy']}"/>
    <text x="58" y="152" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#ffffff">Greenhouse Gas</text>
    <text x="220" y="152" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#ffffff">Share of Warming</text>
    <text x="405" y="152" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#ffffff">GWP (100-yr, CO&#8322;=1)</text>
    <text x="585" y="152" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#ffffff">Lifetime</text>
    <text x="678" y="152" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#ffffff">Main Human Sources</text>

    <!-- Row 1: CO2 -->
    <rect x="44" y="168" width="872" height="54" rx="6" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="190" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">CO&#8322;</text>
    <text x="58" y="207" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Carbon Dioxide</text>
    <rect x="220" y="182" width="150" height="16" rx="4" fill="{PALETTE['blue']}"/>
    <text x="220" y="212" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['blue']}">~75% (Largest total driver)</text>
    <rect x="405" y="182" width="14" height="16" rx="3" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}"/>
    <text x="426" y="195" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['ink']}">1 (Baseline)</text>
    <text x="585" y="195" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Centuries</text>
    <text x="678" y="190" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Coal/oil/gas power, transport,</text>
    <text x="678" y="207" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">cement, deforestation</text>

    <!-- Row 2: CH4 -->
    <rect x="44" y="228" width="872" height="54" rx="6" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="250" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['amber']}">CH&#8324;</text>
    <text x="58" y="267" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Methane</text>
    <rect x="220" y="242" width="54" height="16" rx="4" fill="{PALETTE['amber']}"/>
    <text x="220" y="272" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['amber']}">~17% (Fast near-term lever)</text>
    <rect x="405" y="242" width="46" height="16" rx="3" fill="{PALETTE['amber']}"/>
    <text x="458" y="255" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['ink']}">~28–30×</text>
    <text x="585" y="255" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">~12 years</text>
    <text x="678" y="250" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Cattle/livestock, paddy rice,</text>
    <text x="678" y="267" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">landfills, fossil-fuel leaks</text>

    <!-- Row 3: N2O -->
    <rect x="44" y="288" width="872" height="54" rx="6" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="310" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['teal']}">N&#8322;O</text>
    <text x="58" y="327" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Nitrous Oxide</text>
    <rect x="220" y="302" width="22" height="16" rx="4" fill="{PALETTE['teal']}"/>
    <text x="220" y="332" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">~6%</text>
    <rect x="405" y="302" width="88" height="16" rx="3" fill="{PALETTE['teal']}"/>
    <text x="500" y="315" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['ink']}">~273×</text>
    <text x="585" y="315" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">~114 years</text>
    <text x="678" y="310" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Nitrogen chemical fertilisers,</text>
    <text x="678" y="327" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">soil microbes, vehicle exhaust</text>

    <!-- Row 4: F-gases -->
    <rect x="44" y="348" width="872" height="50" rx="6" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="370" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['red']}">CFCs / HFCs</text>
    <text x="58" y="387" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Synthetic F-Gases</text>
    <rect x="220" y="362" width="10" height="16" rx="3" fill="{PALETTE['red']}"/>
    <text x="220" y="392" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">~2% (Tiny share, huge potency)</text>
    <rect x="405" y="362" width="150" height="16" rx="3" fill="{PALETTE['red']}"/>
    <text x="480" y="392" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">1,000–10,000+× (Strongest!)</text>
    <text x="585" y="375" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Decades+</text>
    <text x="678" y="370" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Air-conditioning coolants,</text>
    <text x="678" y="387" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">refrigeration, industrial foams</text>

    <!-- Bottom: Exam Chain -->
    <rect x="28" y="420" width="904" height="72" rx="9" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}"/>
    <text x="44" y="443" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">High-Scoring Exam Chain (Gas → Source → Policy):</text>
    <text x="44" y="463" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">• Cutting <tspan font-weight="700">CO&#8322;</tspan> (clean power, EVs) stops long-term warming; cutting <tspan font-weight="700">CH&#8324;</tspan> (landfill gas capture, less food waste) cools faster in the short run.</text>
    <text x="44" y="481" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">• <tspan font-weight="700">Water vapour (H&#8322;O)</tspan> is the largest natural greenhouse gas, acting as a <tspan font-weight="700">positive feedback</tspan> (warmer air holds more vapour).</text>
    '''
    save_svg("cp7/svg-ghg-potency-sources.svg", svg_wrap(960, 534, "Main Greenhouse Gases: Abundance vs. Potency (GWP-100) & Sources", "Comparing warming share, per-molecule heat-trapping strength, atmospheric lifetime and human emission sources", "IPCC AR6 & HKDSE Geography CP7 Core Syllabus (7.5–7.6)", body, PALETTE["blue"]))


# 12b. CP7: Why Adaptation Is Unavoidable (Ocean Thermal Inertia + Mitigation-Adaptation Synergy)
def gen_cp7_climate_inertia():
    body = f'''
    <!-- Left: Thermal Inertia & Committed Warming Graph -->
    <rect x="28" y="80" width="540" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['blue']}">A. Why Some Warming Is Inevitable (Thermal Inertia)</text>
    <text x="44" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">Oceans absorb &gt;90% of excess heat &amp; release it slowly over decades</text>

    <rect x="44" y="136" width="508" height="232" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <!-- Axes -->
    <line x1="92" y1="336" x2="532" y2="336" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <line x1="92" y1="154" x2="92" y2="336" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <text x="64" y="246" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}" transform="rotate(-90 64 246)">Global Temp. Rise (°C)</text>
    <text x="148" y="354" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">1980</text>
    <text x="262" y="354" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['navy']}">Today</text>
    <text x="390" y="354" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">2050</text>
    <text x="506" y="354" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">2100</text>

    <!-- Today divider -->
    <line x1="262" y1="154" x2="262" y2="336" stroke="{PALETTE['navy']}" stroke-width="1.5" stroke-dasharray="4,3"/>

    <!-- Shaded adaptation zone -->
    <path d="M 262 276 Q 370 250, 520 252 L 520 336 L 262 336 Z" fill="{PALETTE['teal_soft']}" opacity="0.55"/>
    <!-- Shaded avoided warming by mitigation -->
    <path d="M 262 276 Q 380 220, 520 166 L 520 252 Q 370 250, 262 276 Z" fill="{PALETTE['red_soft']}" opacity="0.55"/>

    <!-- Historical line -->
    <path d="M 96 322 Q 180 306, 262 276" fill="none" stroke="{PALETTE['navy']}" stroke-width="3.2"/>
    <!-- High-emissions path -->
    <path d="M 262 276 Q 380 220, 520 166" fill="none" stroke="{PALETTE['red']}" stroke-width="3.2"/>
    <!-- Strong mitigation path -->
    <path d="M 262 276 Q 370 250, 520 252" fill="none" stroke="{PALETTE['green']}" stroke-width="3.2"/>

    <text x="402" y="169" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">No Mitigation (+3–4°C)</text>
    <text x="448" y="222" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Warming Avoided</text>
    <text x="448" y="236" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">by Mitigation</text>
    <text x="412" y="274" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['green']}">Strong Mitigation (Net Zero)</text>
    <text x="400" y="306" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['teal']}">Committed Warming &amp; Sea-Level Rise</text>
    <text x="400" y="321" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">→ Must be managed via Adaptation</text>

    <rect x="44" y="382" width="508" height="98" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="402" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Three Reasons Warming Continues Even After Cuts:</text>
    <text x="58" y="421" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">1. <tspan font-weight="700">Ocean thermal inertia:</tspan> stored ocean heat keeps warming air &amp; raising sea level.</text>
    <text x="58" y="440" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">2. <tspan font-weight="700">Long CO&#8322; lifetime:</tspan> past emissions stay in the atmosphere for centuries.</text>
    <text x="58" y="459" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">3. <tspan font-weight="700">Ice-sheet lag:</tspan> Greenland &amp; Antarctic melt continues long after temperatures stabilise.</text>

    <!-- Right: Mitigation vs Adaptation Complementarity -->
    <rect x="584" y="80" width="348" height="414" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="600" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['teal']}">B. Why Both Strategies Are Needed</text>

    <rect x="600" y="122" width="316" height="126" rx="8" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="1.6"/>
    <text x="614" y="144" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['green']}">Mitigation (Treats the Cause)</text>
    <text x="614" y="164" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Cuts GHG emissions &amp; enhances carbon sinks.</text>
    <text x="614" y="182" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">HK examples:</tspan> Phase out coal, EVs, green buildings.</text>
    <text x="614" y="200" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Scale:</tspan> Global benefit; takes decades to slow warming.</text>
    <text x="614" y="220" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Alone: Cannot stop near-term locked-in storms/heat.</text>

    <rect x="600" y="260" width="316" height="126" rx="8" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="1.6"/>
    <text x="614" y="282" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">Adaptation (Manages the Impacts)</text>
    <text x="614" y="302" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Adjusts cities &amp; farming to live with new extremes.</text>
    <text x="614" y="320" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">HK examples:</tspan> CEDD seawalls, drainage tunnels, HKHI.</text>
    <text x="614" y="338" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Scale:</tspan> Immediate local protection for vulnerable groups.</text>
    <text x="614" y="358" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Alone: Becomes unaffordable / hits hard limits at +3–4°C.</text>

    <rect x="600" y="398" width="316" height="82" rx="8" fill="{PALETTE['navy']}"/>
    <text x="758" y="421" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="#ffffff">Exam Conclusion: Complements, Not Substitutes</text>
    <text x="758" y="441" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#dbeafe">Mitigation avoids the unmanageable;</text>
    <text x="758" y="459" text-anchor="middle" font-family="{FONT}" font-size="11" fill="#dbeafe">Adaptation manages the unavoidable.</text>
    '''
    save_svg("cp7/svg-climate-inertia-mitigation-adaptation.svg", svg_wrap(960, 536, "Ocean Thermal Inertia & Mitigation–Adaptation Complementarity", "Why past emissions lock in near-term warming and why mitigation and adaptation must work together", "IPCC AR6 & HKDSE Geography CP7 Core Syllabus (7.20–7.21)", body, PALETTE["blue"]))


# 13. EP1: Two-Stage Granite Tor Formation & Volcanic Hexagonal Columnar Jointing
def gen_ep1_tor_and_columns():
    body = f'''
    <!-- Left: Two-Stage Granite Tor Formation -->
    <rect x="28" y="80" width="528" height="416" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['brown']}">A. Two-Stage Granite Tor Formation (e.g. Lion Rock, Tai Lam)</text>

    <!-- Stage 1 box -->
    <rect x="44" y="120" width="496" height="170" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="140" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">Stage 1: Deep Subsurface Chemical Weathering (Spheroidal Weathering)</text>
    <!-- Ground surface -->
    <line x1="60" y1="164" x2="310" y2="164" stroke="{PALETTE['green']}" stroke-width="3"/>
    <!-- Rain arrows -->
    <line x1="115" y1="146" x2="115" y2="162" stroke="{PALETTE['blue']}" stroke-width="2" marker-end="url(#arr-blue)"/>
    <line x1="185" y1="146" x2="185" y2="162" stroke="{PALETTE['blue']}" stroke-width="2" marker-end="url(#arr-blue)"/>
    <line x1="255" y1="146" x2="255" y2="162" stroke="{PALETTE['blue']}" stroke-width="2" marker-end="url(#arr-blue)"/>

    <!-- Weathered kaolin matrix -->
    <rect x="60" y="166" width="250" height="110" fill="#fef3c7" stroke="{PALETTE['amber']}" stroke-width="1.5"/>
    <!-- Joint grid + rounded corestones -->
    <line x1="144" y1="166" x2="144" y2="276" stroke="{PALETTE['blue']}" stroke-width="1.5" stroke-dasharray="3,2"/>
    <line x1="228" y1="166" x2="228" y2="276" stroke="{PALETTE['blue']}" stroke-width="1.5" stroke-dasharray="3,2"/>
    <line x1="60" y1="220" x2="310" y2="220" stroke="{PALETTE['blue']}" stroke-width="1.5" stroke-dasharray="3,2"/>
    <rect x="74" y="176" width="56" height="34" rx="15" fill="#94a3b8" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <rect x="158" y="176" width="56" height="34" rx="15" fill="#94a3b8" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <rect x="242" y="176" width="54" height="34" rx="15" fill="#94a3b8" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <rect x="74" y="230" width="56" height="36" rx="12" fill="#64748b" stroke="{PALETTE['navy']}" stroke-width="1.6"/>
    <rect x="158" y="230" width="56" height="36" rx="12" fill="#64748b" stroke="{PALETTE['navy']}" stroke-width="1.6"/>
    <rect x="242" y="230" width="54" height="36" rx="12" fill="#64748b" stroke="{PALETTE['navy']}" stroke-width="1.6"/>

    <text x="324" y="176" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Rainwater seeps along vertical</text>
    <text x="334" y="191" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">&amp; horizontal granite joints.</text>
    <text x="324" y="211" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Hydrolysis:</tspan> feldspar → soft</text>
    <text x="334" y="226" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">kaolin clay (regolith).</text>
    <text x="324" y="246" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Corners weather fastest →</text>
    <text x="334" y="261" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">rounded corestones remain.</text>

    <!-- Stage 2 box -->
    <rect x="44" y="302" width="496" height="178" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="58" y="322" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">Stage 2: Exhumation (Stripping of Regolith → Exposed Tor)</text>

    <!-- Eroded hill profile + exposed tor stack -->
    <path d="M 60 456 Q 130 418, 185 416 Q 245 418, 310 456 L 310 468 L 60 468 Z" fill="#fde68a" stroke="{PALETTE['brown']}" stroke-width="1.5"/>
    <!-- Exposed balanced corestones = Tor -->
    <rect x="136" y="388" width="96" height="32" rx="13" fill="#64748b" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <rect x="148" y="358" width="72" height="30" rx="13" fill="#94a3b8" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <rect x="164" y="336" width="42" height="22" rx="10" fill="#94a3b8" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <!-- Erosion arrows sweeping clay away -->
    <line x1="126" y1="418" x2="76" y2="442" stroke="{PALETTE['amber']}" stroke-width="2.2" marker-end="url(#arr-amber)"/>
    <line x1="246" y1="418" x2="294" y2="442" stroke="{PALETTE['amber']}" stroke-width="2.2" marker-end="url(#arr-amber)"/>
    <text x="185" y="458" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}">Exposed Granite Tor</text>

    <text x="324" y="356" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Rainwash &amp; mass movement</text>
    <text x="334" y="371" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">strip away soft kaolin clay.</text>
    <text x="324" y="393" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Unweathered rounded</text>
    <text x="334" y="408" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">corestones stand out as <tspan font-weight="700">tors</tspan>.</text>
    <text x="324" y="430" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Wider joint spacing produces</text>
    <text x="334" y="445" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">larger, taller boulders.</text>

    <!-- Right: Volcanic Hexagonal Columnar Jointing -->
    <rect x="572" y="80" width="360" height="416" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="588" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['teal']}">B. Hexagonal Columnar Jointing</text>
    <text x="588" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">Sai Kung / High Island UNESCO Geopark (Acidic Tuff)</text>

    <!-- Plan view: 120-degree contraction grid -->
    <rect x="588" y="136" width="328" height="148" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="602" y="156" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">1. Plan View: Uniform Cooling Contraction</text>
    <!-- 3 interlocking hexagons -->
    <polygon points="656,178 684,178 698,202 684,226 656,226 642,202" fill="#e2e8f0" stroke="{PALETTE['navy']}" stroke-width="2"/>
    <polygon points="698,202 726,202 740,226 726,250 698,250 684,226" fill="#cbd5e1" stroke="{PALETTE['navy']}" stroke-width="2"/>
    <polygon points="656,226 684,226 698,250 684,274 656,274 642,250" fill="#f1f5f9" stroke="{PALETTE['navy']}" stroke-width="2"/>
    <!-- Contraction inward arrows in top hexagon -->
    <circle cx="670" cy="202" r="3" fill="{PALETTE['red']}"/>
    <line x1="650" y1="202" x2="664" y2="202" stroke="{PALETTE['red']}" stroke-width="1.6" marker-end="url(#arr-red)"/>
    <line x1="690" y1="202" x2="676" y2="202" stroke="{PALETTE['red']}" stroke-width="1.6" marker-end="url(#arr-red)"/>
    <text x="756" y="190" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Hot thick volcanic ash</text>
    <text x="766" y="205" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">cools slowly &amp; shrinks.</text>
    <text x="756" y="226" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Tensional cracks meet</text>
    <text x="766" y="241" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['teal']}">at 120° (hexagons =</text>
    <text x="766" y="256" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['teal']}">least energy shape).</text>

    <!-- Side view: Vertical columns + wave erosion -->
    <rect x="588" y="296" width="328" height="184" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="602" y="316" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">2. Side View: Vertical Columns Along Coast</text>
    <rect x="610" y="330" width="24" height="114" fill="#cbd5e1" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <rect x="634" y="330" width="24" height="114" fill="#e2e8f0" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <rect x="658" y="330" width="24" height="114" fill="#cbd5e1" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <rect x="682" y="330" width="24" height="114" fill="#e2e8f0" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <rect x="706" y="330" width="24" height="114" fill="#94a3b8" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <!-- Cooling downward arrow -->
    <line x1="744" y1="334" x2="744" y2="438" stroke="{PALETTE['blue']}" stroke-width="2.2" marker-end="url(#arr-blue)"/>
    <text x="762" y="352" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Cracks grow</text>
    <text x="772" y="367" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">perpendicular to</text>
    <text x="772" y="382" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">cooling surface.</text>
    <text x="762" y="405" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Rare <tspan font-weight="700">light-coloured</tspan></text>
    <text x="772" y="420" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['teal']}">acidic volcanic tuff</text>
    <text x="772" y="435" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">(unique globally!).</text>
    <text x="752" y="466" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Vertical joints allow wave erosion → steep sea cliffs &amp; arches</text>
    '''
    save_svg("ep1/svg-tor-and-hexagonal-columns-formation.svg", svg_wrap(960, 538, "Hong Kong Rock Landforms: Granite Tors & Volcanic Hexagonal Columns", "Two-stage subsurface spheroidal weathering & exhumation (granite) vs. cooling contraction jointing (volcanic tuff)", "HKDSE Geography EP1 Dynamic Earth Core Syllabus (5.1–5.2)", body, PALETTE["brown"]))


# 14. EP1: Fault Zones as Planes of Weakness & Bare-Slope Badland Erosion Progression
def gen_ep1_faults_and_badlands():
    body = f'''
    <!-- Top: Fault Zone as Plane of Weakness -->
    <rect x="28" y="80" width="904" height="186" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">A. Fault Zones as Planes of Weakness in Hong Kong (NE–SW Structural Grain)</text>

    <!-- Cross-section of fault-controlled valley -->
    <rect x="44" y="118" width="440" height="134" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <!-- Intact rock left & right -->
    <polygon points="56,144 196,144 236,192 236,242 56,242" fill="#cbd5e1" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <polygon points="332,144 472,144 472,242 292,242 292,192" fill="#cbd5e1" stroke="{PALETTE['slate']}" stroke-width="1.6"/>
    <!-- Crushed fault zone in middle -->
    <polygon points="236,192 292,192 292,242 236,242" fill="#fecaca" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <line x1="250" y1="194" x2="246" y2="240" stroke="{PALETTE['red']}" stroke-width="1.5" stroke-dasharray="3,2"/>
    <line x1="264" y1="194" x2="266" y2="240" stroke="{PALETTE['red']}" stroke-width="1.5" stroke-dasharray="3,2"/>
    <line x1="278" y1="194" x2="274" y2="240" stroke="{PALETTE['red']}" stroke-width="1.5" stroke-dasharray="3,2"/>
    <!-- Valley stream -->
    <polygon points="242,192 286,192 276,204 252,204" fill="#38bdf8"/>
    <text x="128" y="196" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">Intact Bedrock</text>
    <text x="404" y="196" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">Intact Bedrock</text>
    <text x="264" y="133" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['blue']}">Fault-Guided Valley</text>
    <text x="264" y="148" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">(Tolo Channel, Shing Mun)</text>
    <rect x="211" y="217" width="106" height="18" rx="4" fill="#ffffff" opacity="0.9"/><text x="264" y="230" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['red']}">Crushed Fault Zone</text>

    <!-- Explanation bullets -->
    <rect x="500" y="118" width="416" height="134" rx="8" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="514" y="140" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Fault vs. Joint &amp; Landscape Effects:</text>
    <text x="514" y="160" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Fault</tspan> = fracture WITH displacement; <tspan font-weight="700">Joint</tspan> = crack with NO movement.</text>
    <text x="514" y="179" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• Crushed rock weathers &amp; erodes much faster → straight valleys &amp; trellis</text>
    <text x="524" y="194" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">drainage aligned along Hong Kong’s <tspan font-weight="700">NE–SW</tspan> fault lines.</text>
    <text x="514" y="214" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Engineering hazard:</tspan> Fault zones channel groundwater seepage &amp; weak</text>
    <text x="524" y="229" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">rock into MTR/road tunnels → needs grouting &amp; steel lining.</text>

    <!-- Bottom: Slope Water Erosion Progression (Rainsplash -> Badlands) -->
    <rect x="28" y="280" width="904" height="216" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="304" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['amber']}">B. Water Erosion Progression on Bare Weathered Granite Slopes → Badlands</text>
    <text x="44" y="321" font-family="{FONT}" font-size="11.2" fill="{PALETTE['muted']}">Weathering = breakdown in place  |  Erosion = detachment &amp; transport away (e.g. Castle Peak / Tai Lam)</text>

    <!-- 4 Progressive stages -->
    <rect x="44" y="336" width="202" height="144" rx="8" fill="#ffffff" stroke="{PALETTE['blue']}" stroke-width="1.6"/>
    <text x="145" y="357" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">1. Rainsplash</text>
    <line x1="145" y1="366" x2="145" y2="394" stroke="{PALETTE['blue']}" stroke-width="2.5" marker-end="url(#arr-blue)"/>
    <line x1="145" y1="398" x2="120" y2="380" stroke="{PALETTE['amber']}" stroke-width="1.8" marker-end="url(#arr-amber)"/>
    <line x1="145" y1="398" x2="170" y2="380" stroke="{PALETTE['amber']}" stroke-width="1.8" marker-end="url(#arr-amber)"/>
    <line x1="66" y1="402" x2="224" y2="402" stroke="{PALETTE['brown']}" stroke-width="3"/>
    <text x="56" y="424" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Raindrop impact detaches</text>
    <text x="56" y="439" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">&amp; splashes bare soil grains</text>
    <text x="56" y="454" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">(blocked by vegetation).</text>

    <line x1="248" y1="408" x2="266" y2="408" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>

    <rect x="272" y="336" width="202" height="144" rx="8" fill="#ffffff" stroke="{PALETTE['teal']}" stroke-width="1.6"/>
    <text x="373" y="357" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['teal']}">2. Sheetwash</text>
    <polygon points="292,398 454,412 454,418 292,404" fill="#38bdf8" opacity="0.8"/>
    <line x1="292" y1="404" x2="454" y2="418" stroke="{PALETTE['brown']}" stroke-width="2.5"/>
    <line x1="312" y1="394" x2="424" y2="404" stroke="{PALETTE['blue']}" stroke-width="2" marker-end="url(#arr-blue)"/>
    <text x="284" y="434" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Thin unchannelled sheet</text>
    <text x="284" y="449" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">of runoff strips uniform</text>
    <text x="284" y="464" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">topsoil downslope.</text>

    <line x1="476" y1="408" x2="494" y2="408" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>

    <rect x="500" y="336" width="202" height="144" rx="8" fill="#ffffff" stroke="{PALETTE['amber']}" stroke-width="1.6"/>
    <text x="601" y="357" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">3. Rills → Gullies</text>
    <path d="M 520 398 L 548 398 L 558 412 L 568 398 L 598 398 L 612 418 L 626 398 L 656 398 L 664 409 L 672 398 L 684 398" fill="none" stroke="{PALETTE['brown']}" stroke-width="2.5"/>
    <text x="512" y="434" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Runoff concentrates into</text>
    <text x="512" y="449" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">tiny channels (rills) → cuts</text>
    <text x="512" y="464" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">deep permanent <tspan font-weight="700">gullies</tspan>.</text>

    <line x1="704" y1="408" x2="722" y2="408" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>

    <rect x="728" y="336" width="188" height="144" rx="8" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.6"/>
    <text x="822" y="357" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">4. Badlands</text>
    <path d="M 744 404 L 762 384 L 776 414 L 796 382 L 814 416 L 836 384 L 854 414 L 876 386 L 896 408" fill="none" stroke="{PALETTE['red']}" stroke-width="2.5"/>
    <text x="740" y="434" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">Dense network of bare</text>
    <text x="740" y="449" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">gullies &amp; sharp ridges on</text>
    <text x="740" y="464" font-family="{FONT}" font-size="10.8" font-weight="700" fill="{PALETTE['red']}">weathered HK granite.</text>
    '''
    save_svg("ep1/svg-fault-weakness-and-badland-erosion.svg", svg_wrap(960, 536, "Fault Zones as Structural Weaknesses & Slope Erosion to Badlands", "How HK faults guide valleys/seepage and how rainstorms erode bare weathered granite slopes into badlands", "HKDSE Geography EP1 Dynamic Earth Core Syllabus (3.3 & 4.2)", body, PALETTE["brown"]))


# 15. MAPS_GIS: Convex vs Concave Slopes, Intervisibility, Gradient & Vertical Exaggeration
def gen_maps_intervisibility_gradient():
    body = f'''
    <!-- Top Left: Convex Slope -> NOT Intervisible (Dead Ground) -->
    <rect x="28" y="80" width="442" height="260" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="44" y="103" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">A. Convex Slope → NOT Intervisible (Dead Ground)</text>
    <text x="44" y="120" font-family="{FONT}" font-size="11" fill="{PALETTE['muted']}">Contours wide near top, tightly packed downhill</text>

    <!-- Contour strip -->
    <rect x="44" y="130" width="410" height="44" rx="5" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <line x1="86" y1="130" x2="86" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="176" y1="130" x2="176" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="256" y1="130" x2="256" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="312" y1="130" x2="312" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="352" y1="130" x2="352" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="382" y1="130" x2="382" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <text x="86" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['brown']}">500</text>
    <text x="176" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['brown']}">400</text>
    <text x="256" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['brown']}">300</text>
    <text x="312" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['brown']}">200</text>
    <text x="352" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['brown']}">100</text>
    <text x="415" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['muted']}">Contours</text>

    <!-- Cross-section profile -->
    <rect x="44" y="182" width="410" height="146" rx="5" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <path d="M 62 206 Q 270 208, 392 314 L 440 314 L 440 322 L 62 322 Z" fill="#fde68a" stroke="{PALETTE['brown']}" stroke-width="2"/>
    <!-- Line of sight A -> B blocked by bulge -->
    <line x1="86" y1="206" x2="404" y2="314" stroke="{PALETTE['red']}" stroke-width="2.2" stroke-dasharray="5,4"/>
    <circle cx="86" cy="206" r="5" fill="{PALETTE['navy']}"/><text x="86" y="198" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">A</text>
    <circle cx="404" cy="314" r="5" fill="{PALETTE['navy']}"/><text x="418" y="310" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">B</text>
    <text x="298" y="218" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Convex bulge blocks sight!</text>
    <text x="256" y="296" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Dead Ground (hidden)</text>

    <!-- Top Right: Concave Slope -> Intervisible -->
    <rect x="490" y="80" width="442" height="260" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="506" y="103" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['green']}">B. Concave Slope → Intervisible (Clear Sight)</text>
    <text x="506" y="120" font-family="{FONT}" font-size="11" fill="{PALETTE['muted']}">Contours tightly packed uphill, wide apart downhill</text>

    <!-- Contour strip -->
    <rect x="506" y="130" width="410" height="44" rx="5" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <line x1="548" y1="130" x2="548" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="576" y1="130" x2="576" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="614" y1="130" x2="614" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="670" y1="130" x2="670" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="752" y1="130" x2="752" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <line x1="852" y1="130" x2="852" y2="174" stroke="{PALETTE['brown']}" stroke-width="1.8"/>
    <text x="548" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" font-weight="700" fill="{PALETTE['brown']}">500</text>
    <text x="614" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['brown']}">300</text>
    <text x="670" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['brown']}">200</text>
    <text x="752" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['brown']}">100</text>
    <text x="852" y="156" text-anchor="middle" font-family="{FONT}" font-size="9.5" fill="{PALETTE['brown']}">0</text>

    <!-- Cross-section profile -->
    <rect x="506" y="182" width="410" height="146" rx="5" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <path d="M 524 206 L 548 206 Q 608 308, 868 314 L 902 314 L 902 322 L 524 322 Z" fill="#bbf7d0" stroke="{PALETTE['green']}" stroke-width="2"/>
    <!-- Clear Line of sight A -> B -->
    <line x1="548" y1="206" x2="868" y2="314" stroke="{PALETTE['green']}" stroke-width="2.5" stroke-dasharray="6,3"/>
    <circle cx="548" cy="206" r="5" fill="{PALETTE['navy']}"/><text x="548" y="198" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">A</text>
    <circle cx="868" cy="314" r="5" fill="{PALETTE['navy']}"/><text x="882" y="310" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">B</text>
    <text x="772" y="234" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['green']}">Unobstructed Line of Sight</text>
    <text x="772" y="249" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">A and B are intervisible</text>

    <!-- Bottom: Gradient, Vertical Exaggeration & Scale Conversions -->
    <rect x="28" y="354" width="292" height="142" rx="9" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}"/>
    <text x="44" y="376" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">C. Slope Gradient (1 : n)</text>
    <text x="44" y="398" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Gradient = VI ÷ HE</text>
    <text x="44" y="418" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• VI = Vertical Interval (height diff, m)</text>
    <text x="44" y="435" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• HE = Horizontal Equivalent (ground dist, m)</text>
    <text x="44" y="454" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• Example: 100 m ÷ 500 m = <tspan font-weight="700">1 : 5</tspan></text>
    <text x="44" y="476" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Smaller n (1:3) = Steeper than 1:10!</text>

    <rect x="334" y="354" width="292" height="142" rx="9" fill="{PALETTE['purple_soft']}" stroke="{PALETTE['purple']}"/>
    <text x="350" y="376" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['purple']}">D. Vertical Exaggeration (VE)</text>
    <text x="350" y="398" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">VE = Vertical Scale ÷ Horizontal Scale</text>
    <text x="350" y="418" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• Example: VS = 1:5,000, HS = 1:20,000</text>
    <text x="350" y="435" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• VE = (1/5,000) ÷ (1/20,000) = <tspan font-weight="700">4 times</tspan></text>
    <text x="350" y="454" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• Why used: Makes gentle relief features</text>
    <text x="360" y="470" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">easier to see on cross-sections.</text>

    <rect x="640" y="354" width="292" height="142" rx="9" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}"/>
    <text x="656" y="376" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['teal']}">E. HK 2027 Map Scale Conversions</text>
    <text x="656" y="398" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">1 : 20,000 (Standard HK Topo Map)</text>
    <text x="656" y="415" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• 1 cm = 200 m (0.2 km) · 5 cm = 1 km</text>
    <text x="656" y="432" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• 1 cm² = 0.04 km² · 1 grid sq (5×5 cm) = 1 km²</text>
    <text x="656" y="454" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">1 : 5,000 (Large-Scale Local Map)</text>
    <text x="656" y="471" font-family="{FONT}" font-size="10.8" fill="{PALETTE['ink']}">• 1 cm = 50 m · 20 cm = 1 km · More detail</text>
    '''
    save_svg("maps_gis/svg-slope-gradient-intervisibility-ve.svg", svg_wrap(960, 536, "Slope Profiles, Intervisibility, Gradient & Vertical Exaggeration", "Visualising convex vs. concave slopes, dead ground, gradient (VI/HE), VE and HK 1:20,000 / 1:5,000 scales", "HKDSE Geography Map Reading & 2027 Assessment Framework (M2–M3)", body, PALETTE["navy"]))


# 16. CP6: Traditional Shifting Cultivation (Long Fallow vs Short Fallow)
def gen_cp6_shifting_cultivation():
    body = f'''
    <!-- Left: Sustainable Long Fallow Cycle (15-30 years) -->
    <rect x="28" y="80" width="442" height="414" rx="10" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="1.8"/>
    <text x="44" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['green']}">A. Traditional Long-Fallow Cycle (Sustainable)</text>
    <text x="44" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">Small plots (&lt;1 ha), low population density, 15–30 yr forest recovery</text>

    <!-- 4-step cycle boxes -->
    <rect x="52" y="140" width="184" height="68" rx="8" fill="#ffffff" stroke="{PALETTE['green']}" stroke-width="1.6"/>
    <text x="144" y="161" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['green']}">1. Slash &amp; Burn Small Plot</text>
    <text x="144" y="179" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Ash adds brief nutrient boost</text>
    <text x="144" y="194" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">to acidic rainforest soil.</text>

    <line x1="238" y1="174" x2="262" y2="174" stroke="{PALETTE['green']}" stroke-width="2.2" marker-end="url(#arr-green)"/>

    <rect x="268" y="140" width="184" height="68" rx="8" fill="#ffffff" stroke="{PALETTE['green']}" stroke-width="1.6"/>
    <text x="360" y="161" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['green']}">2. Farm for 2–3 Years</text>
    <text x="360" y="179" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Intercropping (cassava, yam,</text>
    <text x="360" y="194" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">maize) shields soil from rain.</text>

    <line x1="360" y1="210" x2="360" y2="236" stroke="{PALETTE['green']}" stroke-width="2.2" marker-end="url(#arr-green)"/>

    <rect x="268" y="242" width="184" height="68" rx="8" fill="#ffffff" stroke="{PALETTE['amber']}" stroke-width="1.6"/>
    <text x="360" y="263" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['amber']}">3. Nutrients Leached</text>
    <text x="360" y="281" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Heavy rain washes ash away;</text>
    <text x="360" y="296" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">yields drop → farmers move.</text>

    <line x1="266" y1="276" x2="242" y2="276" stroke="{PALETTE['green']}" stroke-width="2.2" marker-end="url(#arr-green)"/>

    <rect x="52" y="242" width="184" height="68" rx="8" fill="#15803d"/>
    <text x="144" y="263" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#ffffff">4. Long Fallow (15–30 yrs)</text>
    <text x="144" y="281" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="#dcfce7">Secondary forest regrows;</text>
    <text x="144" y="296" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="#dcfce7">soil humus &amp; nutrients recover.</text>

    <line x1="144" y1="240" x2="144" y2="214" stroke="{PALETTE['green']}" stroke-width="2.2" marker-end="url(#arr-green)"/>

    <!-- Fertility recovery mini-graph -->
    <rect x="52" y="328" width="400" height="148" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="66" y="348" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Soil Fertility Over Time (Recovers Fully)</text>
    <line x1="86" y1="452" x2="434" y2="452" stroke="{PALETTE['navy']}" stroke-width="1.5"/>
    <line x1="86" y1="364" x2="86" y2="452" stroke="{PALETTE['navy']}" stroke-width="1.5"/>
    <line x1="86" y1="382" x2="434" y2="382" stroke="{PALETTE['green']}" stroke-width="1.2" stroke-dasharray="4,3"/>
    <path d="M 92 382 L 106 368 L 138 432 Q 210 384, 266 382 L 280 368 L 312 432 Q 384 384, 430 382" fill="none" stroke="{PALETTE['green']}" stroke-width="3"/>
    <text x="214" y="442" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="{PALETTE['green']}">15–30 yr fallow restores soil</text>
    <text x="260" y="468" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">Time (Decades) — e.g. Kayapo / Yanomami traditional rotation</text>

    <!-- Right: Shortened Fallow Cycle (Unsustainable Breakdown) -->
    <rect x="490" y="80" width="442" height="414" rx="10" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <text x="506" y="104" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">B. Shortened Fallow (&lt;5 yrs) → Land Degradation</text>
    <text x="506" y="121" font-family="{FONT}" font-size="11.2" fill="{PALETTE['ink']}">Driven by population pressure, land grabbing &amp; migrant roads</text>

    <rect x="514" y="140" width="394" height="170" rx="8" fill="#ffffff" stroke="{PALETTE['red']}" stroke-width="1.6"/>
    <text x="528" y="162" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Why the Same Technique Turns Destructive:</text>
    <text x="528" y="184" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Squeezed territory:</tspan> Logging, ranches &amp; plantations shrink</text>
    <text x="538" y="199" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">land available for indigenous &amp; smallholder rotation.</text>
    <text x="528" y="220" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Fallow cut to 2–5 years:</tspan> Only thin grass/shrubs regrow</text>
    <text x="538" y="235" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">before re-burning → nutrient store never rebuilds.</text>
    <text x="528" y="256" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">• <tspan font-weight="700">Open nutrient cycle:</tspan> Exposed soil suffers rapid leaching,</text>
    <text x="538" y="271" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">laterite crusting &amp; erosion → permanently barren land.</text>
    <text x="528" y="294" font-family="{FONT}" font-size="10.8" font-weight="700" fill="{PALETTE['navy']}">Exam nuance: Don’t blame indigenous systems — distinguish scale!</text>

    <!-- Declining fertility graph -->
    <rect x="514" y="328" width="394" height="148" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="528" y="348" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Soil Fertility Over Time (Ratchet Decline)</text>
    <line x1="548" y1="452" x2="890" y2="452" stroke="{PALETTE['navy']}" stroke-width="1.5"/>
    <line x1="548" y1="364" x2="548" y2="452" stroke="{PALETTE['navy']}" stroke-width="1.5"/>
    <path d="M 554 382 L 566 372 L 598 418 L 628 402 L 664 432 L 694 420 L 732 442 L 764 436 L 882 448" fill="none" stroke="{PALETTE['red']}" stroke-width="3"/>
    <text x="744" y="394" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">Short fallow → soil never recovers</text>
    <text x="744" y="410" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['ink']}">Forces clearance of fresh primary forest</text>
    <text x="720" y="468" text-anchor="middle" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">Time (Years) — irreversible nutrient depletion</text>
    '''
    save_svg("cp6/svg-shifting-cultivation-fallow-cycle.svg", svg_wrap(960, 536, "Shifting Cultivation: Sustainable Long Fallow vs. Short-Fallow Breakdown", "Why fallow length determines whether slash-and-burn agriculture maintains or exhausts tropical rainforest soils", "HKDSE Geography CP6 Core Syllabus Diagram (6.10 Traditional Livelihood)", body, PALETTE["green"]))


def main():
    gen_cp1_folding_faulting()
    gen_cp2_river_transport_erosion()
    gen_cp2_fluvial_landforms()
    gen_cp2_coastal_waves_headland()
    gen_cp3_cumulative_causation()
    gen_cp3_deindustrialisation()
    gen_cp4_pillars_conflicts()
    gen_cp5_soil_water_balance()
    gen_cp5_famine_interaction()
    gen_cp6_energy_pyramid()
    gen_cp6_carbon_sink_source()
    gen_cp6_shifting_cultivation()
    gen_cp7_ghg_potency()
    gen_cp7_climate_inertia()
    gen_ep1_tor_and_columns()
    gen_ep1_faults_and_badlands()
    gen_maps_intervisibility_gradient()
    print("Generated 17 new abstract-concept SVG teaching diagrams.")


if __name__ == "__main__":
    main()
