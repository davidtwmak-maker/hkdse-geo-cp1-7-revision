#!/usr/bin/env python3
"""Generate clean, facts-only SVG diagrams and thematic maps for HKDSE Geography Study Notes."""

from pathlib import Path
from html import escape

ASSETS = Path("/Users/maktakwaidavidschool/.gemini/antigravity/brain/d830f643-3fb6-4f39-93cc-b04dc4aa4245/scratch/hkdse-geo-cp1-7-revision/notes/assets")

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


# 1. CP2 River Long Profile
def gen_cp2_river_long_profile():
    body = f'''
    <!-- Long profile curve -->
    <path d="M 60 115 Q 240 245, 510 305 T 890 340" fill="none" stroke="{PALETTE['blue']}" stroke-width="4.5"/>
    <path d="M 60 115 Q 240 245, 510 305 T 890 340 L 890 365 L 60 365 Z" fill="{PALETTE['blue_soft']}" opacity="0.45"/>
    <line x1="330" y1="84" x2="330" y2="480" stroke="{PALETTE['border']}" stroke-dasharray="5,4" stroke-width="1.5"/>
    <line x1="630" y1="84" x2="630" y2="480" stroke="{PALETTE['border']}" stroke-dasharray="5,4" stroke-width="1.5"/>

    <text x="195" y="98" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">UPPER COURSE (Source)</text>
    <text x="480" y="98" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">MIDDLE COURSE</text>
    <text x="775" y="98" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">LOWER COURSE (Mouth)</text>

    <!-- Valley cross-section insets -->
    <rect x="65" y="160" width="90" height="62" rx="6" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <polyline points="75,172 110,210 145,172" fill="none" stroke="{PALETTE['brown']}" stroke-width="2.5"/>
    <text x="110" y="218" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">V-shaped valley</text>

    <rect x="435" y="160" width="90" height="62" rx="6" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <polyline points="445,175 468,205 492,205 515,175" fill="none" stroke="{PALETTE['brown']}" stroke-width="2.5"/>
    <text x="480" y="218" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Wider open valley</text>

    <rect x="730" y="160" width="110" height="62" rx="6" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <polyline points="738,185 758,205 822,205 842,185" fill="none" stroke="{PALETTE['brown']}" stroke-width="2.5"/>
    <text x="785" y="218" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Flat wide floodplain</text>

    <!-- Process summary boxes -->
    <rect x="45" y="380" width="265" height="102" rx="8" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="60" y="401" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">Gradient: Steep &middot; Discharge: Low</text>
    <text x="60" y="421" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Dominant: Vertical erosion (hydraulic</text>
    <text x="60" y="437" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">action, abrasion) + pothole drilling</text>
    <text x="60" y="457" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['navy']}">Landforms: Interlocking spurs,</text>
    <text x="60" y="472" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['navy']}">waterfalls, rapids, gorges</text>

    <rect x="348" y="380" width="265" height="102" rx="8" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="363" y="401" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">Gradient: Moderate &middot; Discharge: Rising</text>
    <text x="363" y="421" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Dominant: Lateral erosion (outer bank)</text>
    <text x="363" y="437" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">+ deposition (inner bank) &amp; transport</text>
    <text x="363" y="457" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['navy']}">Landforms: Meanders, river cliffs,</text>
    <text x="363" y="472" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['navy']}">slip-off slopes, oxbow lakes</text>

    <rect x="650" y="380" width="265" height="102" rx="8" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="665" y="401" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">Gradient: Gentle &middot; Discharge: Highest</text>
    <text x="665" y="421" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Dominant: Deposition of fine silt &amp; mud;</text>
    <text x="665" y="437" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">high suspension &amp; solution load</text>
    <text x="665" y="457" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['navy']}">Landforms: Floodplains, natural</text>
    <text x="665" y="472" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['navy']}">levees, braided channels, deltas</text>
    '''
    save_svg("cp2/svg-river-long-profile.svg", svg_wrap(960, 530, "River Long Profile: Energy, Processes & Fluvial Landforms", "From steep upper source to gentle lower mouth (Bradshaw model trends)", "HKDSE Geography CP2 Core Syllabus Diagram", body, PALETTE["blue"]))


# 2. CP2 Channelisation vs Revitalisation
def gen_cp2_river_engineering():
    body = f'''
    <!-- Left Panel: Hard Engineering -->
    <rect x="35" y="88" width="425" height="390" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="55" y="114" font-family="{FONT}" font-size="15" font-weight="700" fill="{PALETTE['red']}">A. Traditional Concrete Channelisation (Hard)</text>
    <text x="55" y="133" font-family="{FONT}" font-size="12" fill="{PALETTE['muted']}">Straightened, deepened, smooth concrete trapezoidal channel</text>
    <!-- Trapezoid cross section -->
    <polygon points="90,185 150,185 190,290 310,290 350,185 410,185 410,320 90,320" fill="#cbd5e1" stroke="#64748b" stroke-width="2"/>
    <polygon points="168,232 332,232 310,290 190,290" fill="#60a5fa" opacity="0.75"/>
    <text x="250" y="266" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Fast, smooth water flow</text>
    <text x="250" y="310" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Impermeable concrete bed &amp; banks</text>
    <text x="55" y="352" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Merits:</text>
    <text x="55" y="370" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• High discharge capacity in narrow urban space; drains fast</text>
    <text x="55" y="396" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Limitations &amp; Problem-Shifting:</text>
    <text x="55" y="414" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Accelerates flow velocity → shifts higher peak flood downstream</text>
    <text x="55" y="432" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Destroys aquatic habitats, raises heat &amp; cuts public access</text>
    <text x="55" y="450" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Low dry-season water quality &amp; poor visual landscape</text>

    <!-- Right Panel: Blue-Green Revitalisation -->
    <rect x="495" y="88" width="430" height="390" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="515" y="114" font-family="{FONT}" font-size="15" font-weight="700" fill="{PALETTE['teal']}">B. Blue-Green River Revitalisation (e.g. Kai Tak River)</text>
    <text x="515" y="133" font-family="{FONT}" font-size="12" fill="{PALETTE['muted']}">Paired with underground box culverts / flood-storage tanks</text>
    <!-- Terraced green banks + natural bed -->
    <path d="M 530 185 L 595 185 L 620 230 L 650 230 L 668 288 L 762 288 L 780 230 L 810 230 L 835 185 L 895 185 L 895 320 L 530 320 Z" fill="#bbf7d0" stroke="#15803d" stroke-width="2"/>
    <polygon points="658,255 772,255 762,288 668,288" fill="#38bdf8" opacity="0.8"/>
    <circle cx="580" cy="172" r="14" fill="#16a34a"/>
    <circle cx="845" cy="172" r="14" fill="#16a34a"/>
    <rect x="688" y="294" width="54" height="20" rx="3" fill="#475569"/>
    <text x="715" y="308" text-anchor="middle" font-family="{FONT}" font-size="10" font-weight="700" fill="#ffffff">Box Culvert</text>
    <text x="715" y="276" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Natural substrate &amp; pools</text>
    <text x="515" y="352" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Merits:</text>
    <text x="515" y="370" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Restores fish/bird habitats, cools urban air &amp; adds greenway</text>
    <text x="515" y="388" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Hidden box culverts/upstream storage protect against 1-in-200-yr floods</text>
    <text x="515" y="414" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">Limitations:</text>
    <text x="515" y="432" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• High engineering cost in dense urban corridors; needs maintenance</text>
    <text x="515" y="450" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Insufficient alone under extreme black rainstorms without hard storage</text>
    '''
    save_svg("cp2/svg-river-channelisation-vs-revitalisation.svg", svg_wrap(960, 520, "River Management: Concrete Channelisation vs. Blue-Green Revitalisation", "Comparing traditional fast-drainage channels against Hong Kong Drainage Services Department (DSD) revitalised channels", "Hong Kong Drainage Services Department (DSD) design principles & CP2 Syllabus", body, PALETTE["blue"]))


# 3. CP2 Coastal Longshore Drift & Engineering
def gen_cp2_coastal_lsd():
    body = f'''
    <!-- Coastline plan view -->
    <rect x="40" y="90" width="880" height="235" rx="10" fill="#e0f2fe" stroke="{PALETTE['border']}"/>
    <path d="M 40 230 L 580 230 Q 670 230, 740 200 Q 775 186, 758 172" fill="#fde68a" stroke="#b45309" stroke-width="2"/>
    <path d="M 40 230 L 80 230 L 80 325 L 40 325 Z" fill="#d9f99d"/>
    <rect x="40" y="230" width="540" height="95" fill="#fef3c7"/>
    <text x="160" y="280" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['brown']}">BEACH &amp; LAND (Sand Supply)</text>
    <text x="690" y="268" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['teal']}">Sheltered Estuary / Salt Marsh</text>

    <!-- Prevailing wind & zigzag LSD arrows -->
    <line x1="95" y1="120" x2="175" y2="195" stroke="{PALETTE['blue']}" stroke-width="3" marker-end="url(#arr-blue)"/>
    <text x="65" y="112" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">Prevailing Wind &amp; Swash (oblique)</text>

    <polyline points="175,230 225,180 225,230 275,180 275,230 325,180 325,230" fill="none" stroke="{PALETTE['red']}" stroke-width="2.5"/>
    <line x1="225" y1="180" x2="225" y2="224" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>
    <text x="278" y="168" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Backwash (90° gravity)</text>

    <!-- Groyne & Terminal Groyne Syndrome -->
    <rect x="390" y="175" width="12" height="75" fill="#475569"/>
    <text x="396" y="164" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Wooden/Rock Groyne</text>
    <polygon points="345,230 390,230 390,192" fill="#f59e0b" opacity="0.65"/>
    <text x="342" y="218" text-anchor="end" font-family="{FONT}" font-size="11" font-weight="600" fill="{PALETTE['brown']}">Sand trapped updrift</text>
    <text x="412" y="218" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Downdrift beach starved (Terminal Groyne Syndrome)</text>

    <!-- Spit & hook -->
    <text x="690" y="158" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['brown']}">Spit + Curved Hook (secondary wind)</text>
    <line x1="560" y1="120" x2="640" y2="120" stroke="{PALETTE['red']}" stroke-width="3" marker-end="url(#arr-red)"/>
    <text x="600" y="110" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Net Longshore Drift</text>

    <!-- Bottom summary cards -->
    <rect x="40" y="345" width="428" height="125" rx="8" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="58" y="370" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['navy']}">Hard Engineering ("Hold the Line")</text>
    <text x="58" y="392" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Seawalls: reflect waves → strong basal beach scour</text>
    <text x="58" y="412" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Groynes: trap longshore drift → starve downdrift beaches</text>
    <text x="58" y="432" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Offshore breakwaters / rip-rap: cut wave energy near shore</text>
    <text x="58" y="452" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['red']}">Best for: High-value ports, CBD waterfronts &amp; dense estates</text>

    <rect x="492" y="345" width="428" height="125" rx="8" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="510" y="370" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['teal']}">Soft Engineering &amp; HK CEDD 4-Tier Strategy</text>
    <text x="510" y="392" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Beach nourishment: preserves scenery, needs repeated dredging</text>
    <text x="510" y="412" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Mangrove / eco-shoreline: absorbs surges &amp; boosts biodiversity</text>
    <text x="510" y="432" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Managed retreat &amp; setback zoning: moves assets out of danger</text>
    <text x="510" y="452" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['teal']}">HK CEDD 4 Tiers: Avoid → Reduce → Adapt → Protect</text>
    '''
    save_svg("cp2/svg-coastal-longshore-drift.svg", svg_wrap(960, 515, "Longshore Drift, Spit Formation & Coastal Engineering Trade-offs", "Oblique swash + perpendicular backwash drives sediment transport; groynes intercept the sediment budget", "HKDSE Geography CP2 & HK CEDD Shoreline Management Framework", body, PALETTE["blue"]))


# 4. CP3 Industrial Location Factors & Multi-Point IT
def gen_cp3_industrial_factors():
    body = f'''
    <rect x="40" y="88" width="280" height="235" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="58" y="114" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['amber']}">1. Weight-Losing (Raw-Material)</text>
    <text x="58" y="134" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Traditional iron &amp; steel, sawmilling</text>
    <rect x="58" y="150" width="244" height="38" rx="6" fill="{PALETTE['amber_soft']}"/>
    <text x="180" y="174" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['brown']}">Bulky Iron Ore + Coal → Steel</text>
    <text x="58" y="212" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Stage 1: Coalfields (Anshan, Ruhr)</text>
    <text x="58" y="232" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Stage 2: Inland policy (Wuhan, Baotou)</text>
    <text x="58" y="252" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Stage 3: Deep-water ports (Baosteel,</text>
    <text x="68" y="268" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Fangchenggang) as ore is imported</text>
    <text x="58" y="294" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Green shift: Electric Arc Furnace (EAF)</text>
    <text x="58" y="310" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">uses scrap steel near urban markets.</text>

    <rect x="340" y="88" width="280" height="235" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="358" y="114" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['purple']}">2. High-Tech / IT Agglomeration</text>
    <text x="358" y="134" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Silicon Valley, San Tin Technopole</text>
    <rect x="358" y="150" width="244" height="38" rx="6" fill="{PALETTE['purple_soft']}"/>
    <text x="480" y="174" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['purple']}">R&amp;D Universities + Venture Capital</text>
    <text x="358" y="212" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Skilled engineers &amp; face-to-face spillovers</text>
    <text x="358" y="232" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Specialist suppliers &amp; international airports</text>
    <text x="358" y="252" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Pleasant living environment attracts talent</text>
    <text x="358" y="280" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Diseconomies of over-clustering:</text>
    <text x="358" y="298" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Soaring land rent, housing cost &amp; wages</text>
    <text x="358" y="314" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">push routine work outward.</text>

    <rect x="640" y="88" width="280" height="235" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="658" y="114" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['teal']}">3. TNC Multi-Point Production</text>
    <text x="658" y="134" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Spatial division of labour across countries</text>
    <rect x="658" y="150" width="244" height="38" rx="6" fill="{PALETTE['teal_soft']}"/>
    <text x="780" y="174" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['teal']}">ICT + Containerisation Split Tasks</text>
    <text x="658" y="212" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Headquarters &amp; core Research &amp; Development:</text>
    <text x="668" y="228" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">More Developed Countries (USA, Japan)</text>
    <text x="658" y="250" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Routine hardware assembly &amp; testing:</text>
    <text x="668" y="266" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Lower-wage hubs (China, Vietnam, India)</text>
    <text x="658" y="294" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Key concept: Industrial Inertia</text>
    <text x="658" y="310" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Sunk capital &amp; networks delay exit.</text>

    <!-- Bottom flow bar -->
    <rect x="40" y="345" width="880" height="105" rx="9" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-opacity="0.35"/>
    <text x="58" y="370" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['navy']}">Push–Pull Relocation Chain (Deindustrialisation &amp; "China + 1" Shift)</text>
    <text x="58" y="394" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">Old Core Push (high wages + high land rent + strict pollution laws + tariff walls)  →  Relocation to Lower-Cost Sites (cheap land + abundant labour + tax incentives)</text>
    <text x="58" y="416" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">Origin Impact: Structural unemployment (skills mismatch for manual workers) + brownfields  |  Host Impact: Jobs &amp; export revenue vs. pollution-haven &amp; profit repatriation risk</text>
    '''
    save_svg("cp3/svg-industrial-location-factors.svg", svg_wrap(960, 495, "Industrial Location Models: Heavy Industry, High-Tech Clustering & TNC Multi-Point Production", "How dominant location factors shift across industry types and technological eras", "HKDSE Geography CP3 Core Syllabus Synthesis", body, PALETTE["purple"]))


# 5. CP4 Bid-Rent & Urban Zones
def gen_cp4_bid_rent():
    body = f'''
    <!-- Axes -->
    <line x1="85" y1="360" x2="880" y2="360" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>
    <line x1="85" y1="360" x2="85" y2="95" stroke="{PALETTE['navy']}" stroke-width="2.2" marker-end="url(#arr-navy)"/>
    <text x="45" y="220" transform="rotate(-90 45 220)" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['navy']}">Bid Rent (HK$/m²)</text>
    <text x="480" y="392" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['navy']}">Distance from Central Business District (CBD) → Rural–Urban Fringe</text>

    <!-- Bid rent lines -->
    <line x1="85" y1="110" x2="310" y2="360" stroke="{PALETTE['red']}" stroke-width="3.5"/>
    <line x1="85" y1="195" x2="620" y2="360" stroke="{PALETTE['amber']}" stroke-width="3.2"/>
    <line x1="85" y1="265" x2="860" y2="360" stroke="{PALETTE['teal']}" stroke-width="3.2"/>

    <text x="175" y="135" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['red']}">Commercial / Finance (Steepest)</text>
    <text x="360" y="245" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['amber']}">Industrial / Logistics</text>
    <text x="645" y="305" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['teal']}">Residential (Highest at suburbs/New Towns)</text>

    <!-- Zone markers -->
    <line x1="215" y1="110" x2="215" y2="360" stroke="{PALETTE['border']}" stroke-dasharray="4,4" stroke-width="1.5"/>
    <line x1="455" y1="110" x2="455" y2="360" stroke="{PALETTE['border']}" stroke-dasharray="4,4" stroke-width="1.5"/>
    <line x1="715" y1="110" x2="715" y2="360" stroke="{PALETTE['border']}" stroke-dasharray="4,4" stroke-width="1.5"/>

    <rect x="92" y="408" width="118" height="68" rx="6" fill="{PALETTE['red_soft']}"/>
    <text x="151" y="428" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">CBD (Central)</text>
    <text x="151" y="446" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Peak accessibility;</text>
    <text x="151" y="462" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">tall office towers</text>

    <rect x="225" y="408" width="220" height="68" rx="6" fill="{PALETTE['amber_soft']}"/>
    <text x="335" y="428" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">Inner-City Mixed / Decay Zone</text>
    <text x="335" y="446" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Sham Shui Po, To Kwa Wan, Kwun Tong;</text>
    <text x="335" y="462" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">ageing tenements &amp; incompatible mix</text>

    <rect x="465" y="408" width="240" height="68" rx="6" fill="{PALETTE['teal_soft']}"/>
    <text x="585" y="428" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['teal']}">Suburbs &amp; New Towns</text>
    <text x="585" y="446" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Sha Tin, Tuen Mun, Tseung Kwan O;</text>
    <text x="585" y="462" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Rail + Property public/private estates</text>

    <rect x="725" y="408" width="195" height="68" rx="6" fill="{PALETTE['green_soft']}"/>
    <text x="822" y="428" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['green']}">Rural–Urban Fringe</text>
    <text x="822" y="446" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Farmland, wetlands, brownfields</text>
    <text x="822" y="462" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">&amp; open storage (encroachment)</text>
    '''
    save_svg("cp4/svg-urban-land-use-bid-rent.svg", svg_wrap(960, 520, "Bid-Rent Theory & Hong Kong Urban Land-Use Gradient", "Competition for central accessibility shapes vertical building height, rents, and Hong Kong's urban zones", "Alonso Bid-Rent Model adapted to Hong Kong CP4 Syllabus", body, PALETTE["teal"]))


# 6. CP4 Hong Kong New Towns & Northern Metropolis Schematic Map
def gen_cp4_hk_map():
    body = f'''
    <rect x="35" y="84" width="890" height="395" rx="10" fill="#e0f2fe" stroke="{PALETTE['border']}"/>
    <!-- Mainland Shenzhen border -->
    <path d="M 35 84 L 925 84 L 925 145 Q 760 120, 620 135 Q 430 140, 260 155 Q 140 165, 35 190 Z" fill="#f1f5f9" stroke="#94a3b8" stroke-dasharray="6,4"/>
    <text x="480" y="114" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['muted']}">SHENZHEN (Mainland China) — Cross-Boundary Integration</text>

    <!-- New Territories & Kowloon landmass -->
    <path d="M 155 215 Q 250 150, 440 140 Q 650 125, 810 175 L 770 250 L 660 260 L 650 310 L 580 325 L 545 305 L 485 335 L 415 320 L 340 290 L 210 285 Z" fill="#dcfce7" stroke="#15803d" stroke-width="1.8"/>
    <!-- Lantau Island -->
    <path d="M 140 360 Q 210 320, 315 340 Q 345 375, 295 405 Q 200 420, 140 390 Z" fill="#dcfce7" stroke="#15803d" stroke-width="1.8"/>
    <!-- Hong Kong Island -->
    <path d="M 415 365 Q 505 345, 595 368 Q 585 415, 480 415 Q 420 405, 415 365 Z" fill="#dcfce7" stroke="#15803d" stroke-width="1.8"/>

    <!-- Country Park / Green Shield -->
    <ellipse cx="470" cy="245" rx="75" ry="38" fill="#86efac" stroke="#16a34a" stroke-dasharray="4,3"/>
    <text x="470" y="249" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['green']}">Tai Mo Shan / Country Parks (~40% HK)</text>

    <!-- Northern Metropolis Belt -->
    <rect x="240" y="148" width="380" height="44" rx="22" fill="{PALETTE['purple_soft']}" fill-opacity="0.88" stroke="{PALETTE['purple']}" stroke-width="1.8"/>
    <text x="430" y="166" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['purple']}">Northern Metropolis (New Development Areas)</text>
    <text x="430" y="182" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Hung Shui Kiu (Logistics) · San Tin Technopole (IT/R&amp;D) · Kwu Tung North</text>

    <!-- Markers: New Towns & Urban Core -->
    <circle cx="215" cy="260" r="6" fill="{PALETTE['teal']}"/><text x="205" y="254" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Tuen Mun</text>
    <circle cx="295" cy="222" r="6" fill="{PALETTE['teal']}"/><text x="295" y="212" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Yuen Long / Tin Shui Wai</text>
    <circle cx="570" cy="205" r="6" fill="{PALETTE['teal']}"/><text x="580" y="208" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Tai Po / Fanling</text>
    <circle cx="555" cy="255" r="6" fill="{PALETTE['teal']}"/><text x="565" y="259" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Sha Tin / Ma On Shan</text>
    <circle cx="645" cy="308" r="6" fill="{PALETTE['teal']}"/><text x="655" y="312" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Tseung Kwan O</text>
    <circle cx="255" cy="350" r="6" fill="{PALETTE['teal']}"/><text x="255" y="338" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Tung Chung (New Town)</text>

    <!-- Urban Core & Renewal Sites -->
    <circle cx="485" cy="316" r="7" fill="{PALETTE['red']}"/><text x="475" y="312" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Mong Kok / Sham Shui Po (Decay)</text>
    <circle cx="536" cy="310" r="6" fill="{PALETTE['amber']}"/><text x="546" y="303" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['amber']}">Kai Tak &amp; Kwun Tong</text>
    <circle cx="468" cy="368" r="7" fill="{PALETTE['red']}"/><text x="468" y="388" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">CBD: Central &amp; Wan Chai</text>

    <!-- Legend -->
    <rect x="655" y="370" width="255" height="96" rx="8" fill="#ffffff" fill-opacity="0.94" stroke="{PALETTE['border']}"/>
    <text x="670" y="390" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Map Key (Schematic)</text>
    <circle cx="678" cy="408" r="5" fill="{PALETTE['red']}"/><text x="690" y="412" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Main Urban Core / Renewal Zone</text>
    <circle cx="678" cy="428" r="5" fill="{PALETTE['teal']}"/><text x="690" y="432" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">9 New Towns (Decentralisation)</text>
    <rect x="672" y="442" width="12" height="10" rx="3" fill="{PALETTE['purple_soft']}" stroke="{PALETTE['purple']}"/><text x="690" y="451" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Northern Metropolis NDA Belt</text>
    '''
    save_svg("cp4/svg-hk-new-towns-northern-metropolis-map.svg", svg_wrap(960, 520, "Hong Kong Spatial Planning Map: Main Urban Core, New Towns & Northern Metropolis", "Multi-polar polycentric expansion from Victoria Harbour core toward New Territories New Development Areas (NDAs)", "HK Planning Department (HK2030+ & Northern Metropolis Action Agenda, schematic)", body, PALETTE["teal"]))


# 7. CP4 Sustainable Sponge City & TOD
def gen_cp4_sponge_city():
    body = f'''
    <!-- Sky & Ground -->
    <rect x="35" y="88" width="890" height="255" rx="10" fill="#f0f9ff" stroke="{PALETTE['border']}"/>
    <rect x="35" y="295" width="890" height="48" rx="0" fill="#e2e8f0"/>
    <!-- TOD High-rise + Green Roof -->
    <rect x="90" y="130" width="115" height="165" rx="4" fill="#cbd5e1" stroke="#475569" stroke-width="1.5"/>
    <rect x="90" y="122" width="115" height="10" rx="3" fill="#16a34a"/>
    <text x="147" y="115" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['green']}">Green Roof &amp; Solar PV</text>
    <text x="147" y="210" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">High-Density</text>
    <text x="147" y="226" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Mixed-Use</text>
    <rect x="108" y="302" width="80" height="28" rx="4" fill="{PALETTE['navy']}"/>
    <text x="148" y="320" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="#ffffff">MTR Station</text>

    <!-- Breezeway arrow -->
    <line x1="220" y1="165" x2="365" y2="165" stroke="{PALETTE['teal']}" stroke-width="3" marker-end="url(#arr-blue)"/>
    <text x="292" y="154" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['teal']}">Air Ventilation Breezeway</text>
    <text x="292" y="184" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['muted']}">(Cuts Urban Heat Island)</text>

    <!-- Permeable pavement & rain garden -->
    <rect x="370" y="280" width="180" height="16" fill="#94a3b8" stroke="#475569"/>
    <text x="460" y="272" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['blue']}">Permeable Pavement &amp; Bioswales</text>
    <line x1="410" y1="296" x2="410" y2="332" stroke="{PALETTE['blue']}" stroke-width="2" marker-end="url(#arr-blue)"/>
    <line x1="505" y1="296" x2="505" y2="332" stroke="{PALETTE['blue']}" stroke-width="2" marker-end="url(#arr-blue)"/>
    <text x="460" y="335" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['navy']}">Infiltration → Groundwater Recharge</text>

    <!-- Urban Park & Stormwater Retention Pond -->
    <path d="M 595 295 Q 655 335, 725 295 Z" fill="#38bdf8" stroke="#0284c7" stroke-width="1.5"/>
    <circle cx="775" cy="255" r="24" fill="#16a34a"/>
    <rect x="771" y="275" width="8" height="20" fill="#78350f"/>
    <circle cx="835" cy="248" r="28" fill="#15803d"/>
    <rect x="831" y="275" width="8" height="20" fill="#78350f"/>
    <text x="660" y="272" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['blue']}">Retention Pond</text>
    <text x="805" y="212" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['green']}">Urban Green Corridor</text>

    <!-- 3 Pillars bar -->
    <rect x="35" y="362" width="285" height="112" rx="8" fill="{PALETTE['blue_soft']}"/>
    <text x="52" y="384" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['navy']}">Environmental Sustainability</text>
    <text x="52" y="404" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Sponge city cuts peak runoff &amp; flooding</text>
    <text x="52" y="422" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Greening + breezeways cool UHI effect</text>
    <text x="52" y="440" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Rail + EVs + I·PARK1 cut carbon/waste</text>

    <rect x="338" y="362" width="285" height="112" rx="8" fill="{PALETTE['amber_soft']}"/>
    <text x="355" y="384" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['amber']}">Economic Sustainability</text>
    <text x="355" y="404" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Rail + Property funds transit without deficit</text>
    <text x="355" y="422" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Compact mixed-use cuts commute time</text>
    <text x="355" y="440" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Innovation hubs create diverse local jobs</text>

    <rect x="640" y="362" width="285" height="112" rx="8" fill="{PALETTE['teal_soft']}"/>
    <text x="657" y="384" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['teal']}">Social Sustainability</text>
    <text x="657" y="404" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Affordable housing + barrier-free access</text>
    <text x="657" y="422" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Public parks, heritage preservation (PMQ)</text>
    <text x="657" y="440" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Early two-way public participation</text>
    '''
    save_svg("cp4/svg-sustainable-sponge-city.svg", svg_wrap(960, 518, "Compact Transit-Oriented Development (TOD) & Sponge City Design", "Integrating mass transit, urban ventilation, permeable surfaces & the three pillars of urban sustainability", "HKDSE Geography CP4 Core Concept Synthesis", body, PALETTE["teal"]))


# 8. CP5 Farming System Model
def gen_cp5_farming_system():
    body = f'''
    <rect x="40" y="95" width="245" height="235" rx="10" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.5"/>
    <text x="162" y="122" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['brown']}">1. INPUTS</text>
    <text x="58" y="148" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Physical Inputs:</text>
    <text x="58" y="166" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Sunlight, temperature, rainfall</text>
    <text x="58" y="183" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Relief / slope, soil fertility, water</text>
    <text x="58" y="212" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Cultural / Human Inputs:</text>
    <text x="58" y="230" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Capital, labour, land tenure</text>
    <text x="58" y="247" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Technology: machinery, irrigation,</text>
    <text x="66" y="264" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">chemical fertilisers, pesticides, GM</text>
    <text x="58" y="282" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Market demand &amp; gov't subsidies</text>

    <line x1="285" y1="212" x2="345" y2="212" stroke="{PALETTE['navy']}" stroke-width="3" marker-end="url(#arr-navy)"/>

    <rect x="352" y="95" width="245" height="235" rx="10" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="1.5"/>
    <text x="474" y="122" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['blue']}">2. FARMING PROCESSES</text>
    <text x="370" y="152" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Ploughing &amp; land preparation</text>
    <text x="370" y="176" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Sowing / planting &amp; transplanting</text>
    <text x="370" y="200" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Irrigating &amp; water management</text>
    <text x="370" y="224" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Applying fertilisers &amp; pest control</text>
    <text x="370" y="248" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Weeding, pruning &amp; herding</text>
    <text x="370" y="272" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">• Harvesting, grading &amp; storage</text>
    <text x="370" y="302" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Decision-making links inputs</text>
    <text x="370" y="318" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">to scale &amp; intensity.</text>

    <line x1="597" y1="212" x2="657" y2="212" stroke="{PALETTE['navy']}" stroke-width="3" marker-end="url(#arr-navy)"/>

    <rect x="664" y="95" width="256" height="235" rx="10" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="1.5"/>
    <text x="792" y="122" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['green']}">3. OUTPUTS</text>
    <text x="682" y="150" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Useful Outputs:</text>
    <text x="682" y="168" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Crops (food &amp; cash crops)</text>
    <text x="682" y="185" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Livestock (meat, milk, wool)</text>
    <text x="682" y="202" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Farm revenue / profit &amp; seed</text>
    <text x="682" y="232" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Unwanted / Negative Outputs:</text>
    <text x="682" y="250" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Salinisation &amp; waterlogging</text>
    <text x="682" y="267" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Nitrate/phosphate eutrophication</text>
    <text x="682" y="284" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Soil erosion &amp; greenhouse gases</text>

    <!-- Feedback loop -->
    <path d="M 792 330 L 792 385 L 162 385 L 162 337" fill="none" stroke="{PALETTE['teal']}" stroke-width="2.5" marker-end="url(#arr-green)"/>
    <rect x="260" y="366" width="440" height="36" rx="18" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}"/>
    <text x="480" y="389" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['teal']}">FEEDBACK: Profit reinvested into inputs; land degradation lowers future fertility</text>

    <text x="480" y="438" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Soil Water Balance Rule:  Surplus when P &gt; Ep (Ea = Ep)   |   Deficit when P &lt; Ep (Ea &lt; Ep, never Ea &gt; Ep)</text>
    '''
    save_svg("cp5/svg-farming-system-model.svg", svg_wrap(960, 485, "The Agricultural System Model & Soil Water Balance Rule", "Open system linking physical/cultural inputs, processes, useful/unwanted outputs, and reinvestment feedback", "HKDSE Geography CP5 Core Syllabus Model", body, PALETTE["amber"]))


# 9. CP5 Sahel Low-Cost Water & Soil Conservation
def gen_cp5_sahel_conservation():
    body = f'''
    <!-- 4 panels -->
    <rect x="35" y="88" width="435" height="175" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="53" y="112" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['amber']}">1. Zaï Planting Pits (Micro-Catchments)</text>
    <path d="M 55 182 L 155 182 L 175 215 L 225 215 L 245 182 L 445 182 L 445 245 L 55 245 Z" fill="#fed7aa" stroke="#9a3412" stroke-width="1.5"/>
    <ellipse cx="200" cy="204" rx="22" ry="8" fill="#78350f"/>
    <line x1="200" y1="196" x2="200" y2="155" stroke="#15803d" stroke-width="3"/>
    <ellipse cx="192" cy="166" rx="9" ry="4" fill="#16a34a"/><ellipse cx="208" cy="162" rx="9" ry="4" fill="#16a34a"/>
    <line x1="110" y1="172" x2="165" y2="195" stroke="{PALETTE['blue']}" stroke-width="2" marker-end="url(#arr-blue)"/>
    <text x="275" y="152" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Breaks impermeable soil crust</text>
    <text x="275" y="170" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Concentrates rain + manure</text>
    <text x="275" y="205" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['teal']}">Suits Sahel: Hoe + labour only;</text>
    <text x="275" y="222" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Limit: High labour; needs manure</text>

    <rect x="490" y="88" width="435" height="175" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="508" y="112" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['amber']}">2. Contour Stone Lines (Stone Bunds)</text>
    <polygon points="510,165 900,225 900,245 510,245" fill="#fde68a" stroke="#9a3412" stroke-width="1.5"/>
    <circle cx="695" cy="190" r="8" fill="#64748b"/><circle cx="710" cy="192" r="9" fill="#475569"/><circle cx="702" cy="180" r="7" fill="#94a3b8"/>
    <line x1="560" y1="158" x2="675" y2="177" stroke="{PALETTE['blue']}" stroke-width="2.5" marker-end="url(#arr-blue)"/>
    <text x="530" y="148" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['blue']}">Sheet wash slowed → infiltrates &amp; traps silt</text>
    <text x="735" y="150" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Free local stones +</text>
    <text x="742" y="166" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">communal labour</text>
    <text x="735" y="186" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Limit: Needs nearby</text>
    <text x="742" y="202" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">stone supply</text>

    <rect x="35" y="280" width="435" height="175" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="53" y="304" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['amber']}">3. Half-Moons (Demi-Lunes) + FMNR Trees</text>
    <path d="M 95 395 A 65 45 0 0 1 225 395" fill="none" stroke="#9a3412" stroke-width="8" stroke-linecap="round"/>
    <line x1="160" y1="322" x2="160" y2="365" stroke="{PALETTE['blue']}" stroke-width="2.5" marker-end="url(#arr-blue)"/>
    <text x="160" y="422" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="600" fill="{PALETTE['brown']}">Open side upslope catches runoff</text>
    <text x="260" y="340" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Half-moons: deep soak in storms;</text>
    <text x="268" y="356" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">earth bunds must be re-cut yearly</text>
    <text x="260" y="380" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Farmer-Managed Natural</text>
    <text x="268" y="396" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Regeneration (FMNR): prune native</text>
    <text x="268" y="412" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">trees (Niger) → windbreaks &amp; shade</text>

    <rect x="490" y="280" width="435" height="175" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="508" y="304" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['teal']}">4. Subsurface Sand Dam (Zero-Evaporation Storage)</text>
    <polygon points="510,365 725,405 725,432 510,432" fill="#93c5fd" stroke="#1d4ed8"/>
    <polygon points="510,350 725,388 725,405 510,365" fill="#fde68a" stroke="#b45309"/>
    <rect x="725" y="365" width="20" height="67" fill="#475569"/>
    <text x="615" y="395" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">Water stored inside sand pores</text>
    <text x="760" y="345" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Concrete wall across</text>
    <text x="768" y="361" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">seasonal sandy river</text>
    <text x="760" y="383" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Blocks hot-climate</text>
    <text x="768" y="399" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">evaporation loss</text>
    <text x="760" y="421" font-family="{FONT}" font-size="11.5" fill="{PALETTE['muted']}">Limit: Needs firm bedrock</text>
    '''
    save_svg("cp5/svg-sahel-conservation-methods.svg", svg_wrap(960, 495, "Sahel Low-Cost Water & Soil Conservation Toolkit", "Capital-short regions trade free local stone/soil + labour to slow sheet wash, restore infiltration & cut evaporation", "FAO & Great Green Wall Initiative; CP5 Section 5.2 Revision Notes", body, PALETTE["amber"]))


# 10. CP5 Southern California Irrigation & Salinisation
def gen_cp5_socal_salinisation():
    body = f'''
    <!-- Left: Salinisation mechanism -->
    <rect x="35" y="88" width="435" height="370" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="55" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">A. How Over-Irrigation Causes Salinisation</text>
    <text x="55" y="133" font-family="{FONT}" font-size="12" fill="{PALETTE['muted']}">Hot, arid climate (Southern California Imperial &amp; San Joaquin Valleys)</text>

    <rect x="60" y="195" width="385" height="145" fill="#fde68a" stroke="#9a3412" stroke-width="1.5"/>
    <rect x="60" y="280" width="385" height="60" fill="#93c5fd" opacity="0.75"/>
    <rect x="60" y="187" width="385" height="10" fill="#f8fafc" stroke="#cbd5e1"/>
    <text x="252" y="180" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Toxic White Salt Crust Accumulates in Topsoil</text>
    <text x="252" y="315" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Raised Water Table (Excess Flood/Furrow Irrigation)</text>

    <!-- Capillary rise arrows -->
    <line x1="150" y1="285" x2="150" y2="205" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <line x1="252" y1="285" x2="252" y2="205" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <line x1="355" y1="285" x2="355" y2="205" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <text x="252" y="250" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['brown']}">Capillary Rise + Intense Evaporation</text>

    <text x="55" y="368" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">1. Unlined canals &amp; flood irrigation raise saline groundwater table.</text>
    <text x="55" y="388" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">2. High heat evaporates surface moisture → capillary action draws</text>
    <text x="68" y="404" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">dissolved salts upward; water evaporates, leaving salt crust.</text>
    <text x="55" y="424" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Distinguish: Waterlogging = root O₂ starvation; Salinisation = salt toxicity.</text>

    <!-- Right: Engineering fixes -->
    <rect x="490" y="88" width="435" height="370" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="510" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['teal']}">B. Engineering &amp; Soil-Management Solutions</text>
    <text x="510" y="133" font-family="{FONT}" font-size="12" fill="{PALETTE['muted']}">Capital-intensive fixes matched to commercial irrigation</text>

    <rect x="510" y="152" width="395" height="62" rx="7" fill="{PALETTE['blue_soft']}"/>
    <text x="525" y="173" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">1. Drip Irrigation &amp; Laser Land Levelling</text>
    <text x="525" y="192" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Delivers exact drops to roots (~90–95% efficiency); cuts evaporation</text>
    <text x="525" y="207" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">and stops water-table rise. Limit: High cost; emitters clog with salt.</text>

    <rect x="510" y="226" width="395" height="62" rx="7" fill="{PALETTE['teal_soft']}"/>
    <text x="525" y="247" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['teal']}">2. Subsurface Tile Drainage + Salt Leaching</text>
    <text x="525" y="266" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Buried perforated pipes lower the water table; excess clean water</text>
    <text x="525" y="281" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">flushes salts out. Trade-off: Pollutes Salton Sea / downstream wetlands.</text>

    <rect x="510" y="300" width="395" height="62" rx="7" fill="{PALETTE['amber_soft']}"/>
    <text x="525" y="321" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['amber']}">3. Concrete Canal Lining &amp; Water Reclamation</text>
    <text x="525" y="340" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Lining All-American Canal saves seepage; GWRS recycles urban</text>
    <text x="525" y="355" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">wastewater to recharge coastal aquifers and slow subsidence.</text>

    <rect x="510" y="376" width="395" height="64" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="525" y="397" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Key Exam Contrast (Sahel vs. Southern California):</text>
    <text x="525" y="415" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Sahel = capital-short (low-cost labour); Southern California = rainfall-</text>
    <text x="525" y="430" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">short (high-tech water efficiency + drainage to fix its own salinisation).</text>
    '''
    save_svg("cp5/svg-socal-irrigation-salinisation.svg", svg_wrap(960, 495, "Southern California: Salinisation Mechanism & Engineering Fixes", "Why arid-zone irrigation triggers capillary salt crusting and how drip, canal lining & subsurface drainage respond", "HKDSE Geography CP5 Section 5.3 Revision Notes", body, PALETTE["amber"]))


# 11. CP6 Rainforest 5-Layer Vertical Structure
def gen_cp6_vertical_layers():
    body = f'''
    <!-- Height scale -->
    <line x1="90" y1="90" x2="90" y2="430" stroke="{PALETTE['navy']}" stroke-width="2"/>
    <text x="78" y="105" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">50 m</text>
    <text x="78" y="170" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">35 m</text>
    <text x="78" y="250" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">20 m</text>
    <text x="78" y="340" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">5 m</text>
    <text x="78" y="428" text-anchor="end" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">0 m</text>

    <!-- Horizontal layer bands -->
    <rect x="92" y="90" width="830" height="72" fill="#f0fdf4" opacity="0.9"/>
    <rect x="92" y="162" width="830" height="84" fill="#dcfce7" opacity="0.9"/>
    <rect x="92" y="246" width="830" height="86" fill="#bbf7d0" opacity="0.6"/>
    <rect x="92" y="332" width="830" height="58" fill="#86efac" opacity="0.35"/>
    <rect x="92" y="390" width="830" height="40" fill="#fde68a" opacity="0.6"/>

    <!-- Trees & Buttress roots -->
    <rect x="200" y="125" width="14" height="300" fill="#78350f"/>
    <polygon points="200,425 174,425 200,382" fill="#78350f"/>
    <polygon points="214,425 240,425 214,382" fill="#78350f"/>
    <ellipse cx="207" cy="118" rx="54" ry="26" fill="#14532d"/>

    <!-- Continuous Canopy -->
    <rect x="135" y="195" width="10" height="230" fill="#78350f"/>
    <rect x="280" y="195" width="11" height="230" fill="#78350f"/>
    <rect x="360" y="195" width="10" height="230" fill="#78350f"/>
    <ellipse cx="145" cy="195" rx="46" ry="30" fill="#15803d"/>
    <ellipse cx="275" cy="195" rx="58" ry="32" fill="#16a34a"/>
    <ellipse cx="355" cy="195" rx="48" ry="29" fill="#15803d"/>

    <!-- Understorey & Shrub -->
    <rect x="242" y="280" width="7" height="145" fill="#92400e"/>
    <ellipse cx="245" cy="280" rx="26" ry="24" fill="#22c55e"/>
    <ellipse cx="315" cy="360" rx="24" ry="18" fill="#4ade80"/>

    <!-- Liana vine -->
    <path d="M 285 420 Q 250 310, 275 205" fill="none" stroke="#166534" stroke-width="2.5" stroke-dasharray="3,2"/>

    <!-- Layer descriptions on right -->
    <text x="440" y="114" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['green']}">1. Emergent Layer (40–50+ m)</text>
    <text x="440" y="132" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Isolated giant crowns; wide buttress roots anchor trees in shallow soil; waxy leaves resist heat.</text>

    <text x="440" y="186" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['green']}">2. Continuous Canopy (20–35 m)</text>
    <text x="440" y="204" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Dense umbrella blocks ~95% sunlight; home to most biodiversity; lianas &amp; epiphytes reach light.</text>
    <text x="440" y="220" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Drip-tip leaves shed heavy convectional rain quickly to prevent fungal rot.</text>

    <text x="440" y="274" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['teal']}">3. Understorey / Young Trees (10–20 m)</text>
    <text x="440" y="292" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Shade-tolerant medium trees with slender straight trunks waiting for canopy gaps.</text>

    <text x="440" y="354" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['teal']}">4. Shrub Layer (2–5 m)</text>
    <text x="440" y="372" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Palms, ferns &amp; broad-leaved shade plants adapted to dim light and high humidity.</text>

    <text x="440" y="408" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['brown']}">5. Undergrowth / Forest Floor (0–2 m)</text>
    <text x="440" y="424" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Dark, sparse ground flora; shallow spreading roots immediately absorb rapid decomposed litter.</text>
    '''
    save_svg("cp6/svg-rainforest-vertical-layers.svg", svg_wrap(960, 480, "Tropical Rainforest Five-Layer Vertical Structure & Plant Adaptations", "Stratified vegetation driven by fierce competition for sunlight, heavy year-round rain, and nutrient-poor soil", "HKDSE Geography CP6 Section 6.2 Revision Notes", body, PALETTE["green"]))


# 12. CP6 Global Rainforest Belt Schematic Map
def gen_cp6_global_map():
    body = f'''
    <rect x="40" y="88" width="880" height="350" rx="10" fill="#e0f2fe" stroke="{PALETTE['border']}"/>
    <!-- Grid lines: Equator & Tropics -->
    <line x1="40" y1="263" x2="920" y2="263" stroke="{PALETTE['red']}" stroke-width="1.6" stroke-dasharray="6,4"/>
    <text x="52" y="255" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Equator (0°)</text>
    <line x1="40" y1="190" x2="920" y2="190" stroke="#94a3b8" stroke-dasharray="3,4"/>
    <text x="52" y="184" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Tropic of Cancer (23.5°N)</text>
    <line x1="40" y1="336" x2="920" y2="336" stroke="#94a3b8" stroke-dasharray="3,4"/>
    <text x="52" y="330" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Tropic of Capricorn (23.5°S)</text>

    <!-- Simplified continents -->
    <!-- Americas -->
    <path d="M 110 120 L 245 120 L 235 215 L 185 235 L 165 220 Z" fill="#e2e8f0" stroke="#94a3b8"/>
    <path d="M 215 235 L 325 255 L 305 350 L 245 415 L 210 340 Z" fill="#e2e8f0" stroke="#94a3b8"/>
    <!-- Africa & Eurasia -->
    <path d="M 415 115 L 555 115 L 555 190 L 420 190 Z" fill="#e2e8f0" stroke="#94a3b8"/>
    <path d="M 420 200 L 560 205 L 570 280 L 520 365 L 470 365 L 445 280 L 405 255 Z" fill="#e2e8f0" stroke="#94a3b8"/>
    <!-- Asia & Maritime SE Asia / Australia -->
    <path d="M 555 115 L 840 115 L 820 225 L 690 245 L 590 215 Z" fill="#e2e8f0" stroke="#94a3b8"/>
    <path d="M 710 325 L 840 325 L 845 395 L 725 395 Z" fill="#e2e8f0" stroke="#94a3b8"/>

    <!-- Three major rainforest basins -->
    <ellipse cx="265" cy="272" rx="46" ry="26" fill="#16a34a" stroke="#14532d" stroke-width="2"/>
    <text x="265" y="276" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="#ffffff">Amazon Basin</text>
    <text x="265" y="314" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">Cattle ranching, soya, roads</text>

    <ellipse cx="490" cy="268" rx="34" ry="22" fill="#16a34a" stroke="#14532d" stroke-width="2"/>
    <text x="490" y="272" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#ffffff">Congo Basin</text>
    <text x="490" y="306" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">Logging, subsistence, mining</text>

    <ellipse cx="745" cy="268" rx="52" ry="24" fill="#16a34a" stroke="#14532d" stroke-width="2"/>
    <text x="745" y="272" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="#ffffff">SE Asia &amp; Borneo</text>
    <text x="745" y="306" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">Oil palm, pulpwood, peat fires</text>

    <text x="480" y="425" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Equatorial Belt (10°N–10°S): Hot (26–28 °C), annual range &lt;3 °C, convectional rain &gt;2,000 mm/yr</text>
    '''
    save_svg("cp6/svg-global-rainforest-belt-map.svg", svg_wrap(960, 485, "Global Distribution of Tropical Rainforests & Key Deforestation Fronts", "Concentrated between 10°N and 10°S across the Amazon, Congo Basin, and Maritime Southeast Asia", "FAO Global Forest Resources Assessment & CP6 Syllabus", body, PALETTE["green"]))


# 13. CP6 Deforestation Positive Feedback Loop
def gen_cp6_feedback():
    body = f'''
    <rect x="330" y="92" width="300" height="62" rx="9" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <text x="480" y="118" text-anchor="middle" font-family="{FONT}" font-size="13.5" font-weight="700" fill="{PALETTE['red']}">Large-Scale Deforestation &amp; Burning</text>
    <text x="480" y="138" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Canopy cleared; peatlands drained (Borneo)</text>

    <line x1="360" y1="154" x2="225" y2="215" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <line x1="600" y1="154" x2="735" y2="215" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>

    <rect x="65" y="220" width="320" height="82" rx="9" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="1.5"/>
    <text x="225" y="244" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['blue']}">Hydrological &amp; Local Cooling Loss</text>
    <text x="225" y="264" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Evapotranspiration falls → less recycled rain</text>
    <text x="225" y="282" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Higher surface albedo &amp; hotter local air</text>

    <rect x="575" y="220" width="320" height="82" rx="9" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.5"/>
    <text x="735" y="244" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['amber']}">Carbon Sink → Net Carbon Source</text>
    <text x="735" y="264" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Less photosynthesis + burning/peat oxidation</text>
    <text x="735" y="282" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Releases CO₂ &amp; CH₄ → enhances global warming</text>

    <line x1="225" y1="302" x2="360" y2="352" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <line x1="735" y1="302" x2="600" y2="352" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>

    <rect x="285" y="355" width="390" height="68" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <text x="480" y="380" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['navy']}">Hotter, Drier Regional Dry Seasons &amp; El Niño Stress</text>
    <text x="480" y="400" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Surviving forest dries out → tree dieback &amp; more severe forest/peat fires</text>

    <path d="M 285 389 L 40 389 L 40 123 L 322 123" fill="none" stroke="{PALETTE['red']}" stroke-width="2.5" stroke-dasharray="6,3" marker-end="url(#arr-red)"/>
    <text x="52" y="265" transform="rotate(-90 52 265)" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">POSITIVE FEEDBACK (AMPLIFIES FOREST LOSS)</text>
    '''
    save_svg("cp6/svg-deforestation-feedback-loop.svg", svg_wrap(960, 470, "Deforestation Positive Feedback Loop (Water, Carbon & Fire)", "Clearing forests weakens local moisture recycling and releases carbon, accelerating regional drying and fire risk", "HKDSE Geography CP6 Section 6.17 Revision Notes", body, PALETTE["green"]))


# 14. CP7 Earth's Energy Balance & Greenhouse Effect
def gen_cp7_energy_balance():
    body = f'''
    <rect x="35" y="84" width="890" height="260" rx="10" fill="#f0f9ff" stroke="{PALETTE['border']}"/>
    <rect x="35" y="135" width="890" height="90" fill="#dbeafe" opacity="0.65"/>
    <text x="52" y="156" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">ATMOSPHERE (Greenhouse Gases: CO₂, CH₄, N₂O, Water Vapour)</text>
    <rect x="35" y="295" width="890" height="49" fill="#bbf7d0" stroke="#15803d"/>
    <text x="480" y="325" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['green']}">EARTH SURFACE (Oceans &amp; Land)</text>

    <!-- Incoming shortwave -->
    <line x1="150" y1="95" x2="215" y2="290" stroke="#f59e0b" stroke-width="5" marker-end="url(#arr-amber)"/>
    <text x="95" y="112" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">Incoming Shortwave Solar (0.2–4 µm)</text>

    <!-- Albedo reflection -->
    <line x1="175" y1="170" x2="255" y2="98" stroke="#eab308" stroke-width="3" marker-end="url(#arr-amber)"/>
    <text x="262" y="114" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['brown']}">Reflected (~30% Albedo: clouds, ice, surface)</text>

    <!-- Outgoing longwave + window -->
    <line x1="455" y1="295" x2="455" y2="100" stroke="{PALETTE['red']}" stroke-width="3.5" marker-end="url(#arr-red)"/>
    <text x="466" y="114" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Atmospheric Window (8–13 µm) → Space</text>

    <!-- Absorption & downward re-emission -->
    <line x1="585" y1="295" x2="585" y2="188" stroke="{PALETTE['red']}" stroke-width="4" marker-end="url(#arr-red)"/>
    <circle cx="585" cy="180" r="14" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="2"/>
    <text x="585" y="184" text-anchor="middle" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['red']}">GHG</text>
    <line x1="598" y1="194" x2="645" y2="290" stroke="{PALETTE['red']}" stroke-width="3.5" marker-end="url(#arr-red)"/>
    <line x1="598" y1="168" x2="650" y2="102" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <text x="652" y="218" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Absorbs outgoing LONGWAVE (4–100 µm)</text>
    <text x="652" y="236" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">&amp; re-emits in ALL directions, incl. DOWNWARD</text>
    <text x="652" y="256" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">More GHGs = less escape → surplus stored as heat</text>

    <!-- 4 surface loss channels -->
    <rect x="35" y="362" width="890" height="106" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="52" y="386" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['navy']}">Four Ways the Surface Loses Energy (First Law: Energy In = Energy Out + Energy Stored)</text>
    <text x="52" y="408" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">1. Longwave radiation (direct emission)   |   2. Latent heat (evaporation — dominant over oceans &amp; rainforests)</text>
    <text x="52" y="427" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">3. Sensible heat (conduction &amp; convection into air)   |   4. Ground heat flux (conduction into soil &amp; rock)</text>
    <text x="52" y="449" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Key Exam Rule: Greenhouse gases do NOT block incoming sunlight — they slow outgoing longwave escape!</text>
    '''
    save_svg("cp7/svg-earth-energy-balance.svg", svg_wrap(960, 512, "Earth's Energy Balance & the Enhanced Greenhouse Effect", "Shortwave solar inflow, ~30% albedo reflection, outgoing longwave radiation & downward greenhouse re-emission", "IPCC AR6 & HKDSE Geography CP7 Section 7.1", body, "#0369a1"))


# 15. CP7 Positive Climate Feedback Loops
def gen_cp7_feedbacks():
    body = f'''
    <rect x="35" y="88" width="435" height="350" rx="10" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="1.5"/>
    <text x="252" y="116" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">1. Ice–Albedo Positive Feedback</text>
    <rect x="85" y="135" width="335" height="46" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/><text x="252" y="163" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Initial Atmospheric Warming</text>
    <line x1="252" y1="181" x2="252" y2="205" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>
    <rect x="85" y="210" width="335" height="50" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/><text x="252" y="232" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">Bright snow &amp; Arctic sea ice melt</text><text x="252" y="249" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['blue']}">(High Albedo 0.80 → Dark Ocean/Land 0.06)</text>
    <line x1="252" y1="260" x2="252" y2="284" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>
    <rect x="85" y="289" width="335" height="50" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/><text x="252" y="311" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">Dark surface absorbs MORE solar shortwave</text><text x="252" y="328" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">→ Further Warming &amp; Faster Melting</text>
    <text x="252" y="372" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Explains Arctic Amplification (~3–4× global average)</text>
    <text x="252" y="395" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Note: Floating sea-ice melt drives albedo feedback;</text>
    <text x="252" y="411" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">LAND ice melt + thermal expansion raise sea level.</text>

    <rect x="490" y="88" width="435" height="350" rx="10" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.5"/>
    <text x="707" y="116" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['brown']}">2. Permafrost–Methane Positive Feedback</text>
    <rect x="540" y="135" width="335" height="46" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/><text x="707" y="163" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">High-Latitude Warming</text>
    <line x1="707" y1="181" x2="707" y2="205" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>
    <rect x="540" y="210" width="335" height="50" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/><text x="707" y="232" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">Frozen Arctic permafrost thaws</text><text x="707" y="249" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['amber']}">(Microbes decompose trapped organic carbon)</text>
    <line x1="707" y1="260" x2="707" y2="284" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>
    <rect x="540" y="289" width="335" height="50" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/><text x="707" y="311" text-anchor="middle" font-family="{FONT}" font-size="12" fill="{PALETTE['ink']}">Releases Methane (CH₄) &amp; CO₂ to air</text><text x="707" y="328" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">→ Stronger Enhanced Greenhouse Effect</text>
    <text x="707" y="372" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['brown']}">CH₄ is ~28× stronger than CO₂ over 100 years</text>
    <text x="707" y="395" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Positive feedback = self-amplifying loop</text>
    <text x="707" y="411" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">pushing climate further from equilibrium.</text>
    '''
    save_svg("cp7/svg-ice-albedo-permafrost-feedback.svg", svg_wrap(960, 480, "Climate System Positive Feedback Loops: Ice–Albedo & Permafrost", "Self-amplifying physical loops that accelerate global warming once a warming threshold is crossed", "IPCC AR6 & HKDSE Geography CP7 Syllabus", body, "#0369a1"))


# 16. CP7 Urban Heat Island (UHI) Profile
def gen_cp7_uhi():
    body = f'''
    <!-- Sky & temperature curve -->
    <rect x="40" y="88" width="880" height="275" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <!-- Buildings & rural trees -->
    <circle cx="95" cy="300" r="18" fill="#16a34a"/><circle cx="135" cy="305" r="15" fill="#22c55e"/>
    <rect x="210" y="285" width="42" height="40" fill="#94a3b8"/>
    <rect x="265" y="275" width="48" height="50" fill="#94a3b8"/>
    <rect x="380" y="220" width="45" height="105" fill="#475569"/>
    <rect x="435" y="195" width="52" height="130" fill="#334155"/>
    <rect x="497" y="208" width="48" height="117" fill="#475569"/>
    <rect x="570" y="280" width="85" height="45" fill="#22c55e" opacity="0.8"/>
    <text x="612" y="307" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="#ffffff">Urban Park</text>
    <rect x="680" y="240" width="44" height="85" fill="#64748b"/>
    <circle cx="820" cy="300" r="18" fill="#16a34a"/><circle cx="860" cy="304" r="16" fill="#22c55e"/>
    <line x1="40" y1="325" x2="920" y2="325" stroke="{PALETTE['navy']}" stroke-width="2"/>

    <!-- Temp curve -->
    <path d="M 70 250 Q 170 245, 290 212 Q 435 125, 495 135 Q 570 198, 612 208 Q 665 168, 710 175 Q 785 235, 890 248" fill="none" stroke="{PALETTE['red']}" stroke-width="4"/>
    <text x="460" y="114" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['red']}">Peak Urban Heat Island (+2 to +5 °C, strongest at NIGHT)</text>
    <text x="612" y="225" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['green']}">Park Cooling Dip</text>

    <!-- Zone labels -->
    <text x="115" y="348" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['green']}">Rural (Ta Kwu Ling)</text>
    <text x="260" y="348" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['ink']}">Suburban</text>
    <text x="462" y="348" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">High-Density Core (Mong Kok / Observatory)</text>
    <text x="840" y="348" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['green']}">Rural Fringe</text>

    <!-- Causes & mitigation -->
    <rect x="40" y="376" width="430" height="92" rx="8" fill="{PALETTE['red_soft']}"/>
    <text x="58" y="398" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['red']}">Four UHI Drivers (Hong Kong Urban Core)</text>
    <text x="58" y="418" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">1. Dark asphalt &amp; concrete (low albedo, high heat capacity)</text>
    <text x="58" y="435" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">2. Wall-effect street canyons trap longwave &amp; block wind</text>
    <text x="58" y="452" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">3. Anthropogenic waste heat (AC, traffic)  4. Less vegetation</text>

    <rect x="490" y="376" width="430" height="92" rx="8" fill="{PALETTE['teal_soft']}"/>
    <text x="508" y="398" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['teal']}">Mitigation &amp; Exam Distinction</text>
    <text x="508" y="418" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Air ventilation breezeways, building setbacks &amp; green roofs</text>
    <text x="508" y="435" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Urban parks &amp; cool reflective pavements</text>
    <text x="508" y="452" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['navy']}">Exam Tip: Separate global warming from local UHI acceleration!</text>
    '''
    save_svg("cp7/svg-urban-heat-island-profile.svg", svg_wrap(960, 510, "Urban Heat Island (UHI) Temperature Profile & Hong Kong Drivers", "Why dense urban stations (e.g. HK Observatory) warm faster and record more Hot Nights than rural stations (Ta Kwu Ling)", "Hong Kong Observatory & HKDSE Geography CP4/CP7", body, "#0369a1"))


# 17. CP7 Hong Kong Climate Action Plan 2050
def gen_cp7_hk_climate():
    body = f'''
    <rect x="40" y="88" width="880" height="58" rx="9" fill="{PALETTE['navy']}"/>
    <text x="480" y="114" text-anchor="middle" font-family="{FONT}" font-size="15" font-weight="700" fill="#ffffff">Hong Kong's Climate Action Plan 2050 — Target: Carbon Neutrality Before 2050 (Interim: −50% by 2035 vs. 2005)</text>
    <text x="480" y="134" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="#cbd5e1">Local emissions come ~60%+ from electricity generation, ~18–20% from transport, and ~7–8% from waste</text>

    <!-- Four pillars -->
    <rect x="40" y="164" width="208" height="150" rx="8" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="1.2"/>
    <text x="144" y="188" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['blue']}">1. Net-Zero Electricity</text>
    <text x="54" y="212" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Phase out coal by 2035</text>
    <text x="54" y="232" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Shift to natural gas, nuclear</text>
    <text x="62" y="248" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">&amp; zero-carbon regional imports</text>
    <text x="54" y="268" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Offshore wind &amp; solar FiT</text>
    <text x="54" y="294" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Limit: High land/import reliance</text>

    <rect x="264" y="164" width="208" height="150" rx="8" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}" stroke-width="1.2"/>
    <text x="368" y="188" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['teal']}">2. Energy Saving &amp; Green</text>
    <text x="278" y="212" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Buildings use ~90% of</text>
    <text x="286" y="228" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">HK's electricity (AC/lifts)</text>
    <text x="278" y="248" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• District cooling (Kai Tak)</text>
    <text x="278" y="268" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• BEAM Plus green buildings</text>
    <text x="278" y="294" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Limit: Slow old-building retrofit</text>

    <rect x="488" y="164" width="208" height="150" rx="8" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="1.2"/>
    <text x="592" y="188" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['green']}">3. Green Transport</text>
    <text x="502" y="212" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• No new fuel-propelled</text>
    <text x="510" y="228" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">private cars by 2035</text>
    <text x="502" y="248" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• MTR rail backbone (~90%</text>
    <text x="510" y="264" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">public transit share) + E-buses</text>
    <text x="502" y="294" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Limit: Charger &amp; grid limits</text>

    <rect x="712" y="164" width="208" height="150" rx="8" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.2"/>
    <text x="816" y="188" text-anchor="middle" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['amber']}">4. Waste Reduction</text>
    <text x="726" y="212" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Cut landfill CH₄ emissions</text>
    <text x="726" y="232" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• I·PARK1 waste-to-energy</text>
    <text x="734" y="248" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">incineration + O·PARK</text>
    <text x="726" y="268" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Recycling &amp; producer schemes</text>
    <text x="726" y="294" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Limit: Low recycling rate; NIMBY</text>

    <!-- Mitigation vs Adaptation bar -->
    <rect x="40" y="334" width="430" height="118" rx="8" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="58" y="358" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['navy']}">Mitigation (Slow the Cause — Cut GHGs)</text>
    <text x="58" y="378" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Targets root cause (outgoing longwave imbalance).</text>
    <text x="58" y="396" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Suffers global free-rider &amp; MDC–LDC equity disputes.</text>
    <text x="58" y="414" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Ocean thermal inertia means warming lags decades behind net zero.</text>

    <rect x="490" y="334" width="430" height="118" rx="8" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="508" y="358" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['teal']}">Adaptation (Manage Locked-In Impacts in HK)</text>
    <text x="508" y="378" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• DSD drainage tunnels/storage tanks for fiercer black rainstorms.</text>
    <text x="508" y="396" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• CEDD higher seawalls, flood barriers &amp; coastal eco-shorelines.</text>
    <text x="508" y="414" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Heat warnings &amp; slope strengthening (GEO Landslip Preventive Programme).</text>
    '''
    save_svg("cp7/svg-hk-climate-action-2050.svg", svg_wrap(960, 495, "Hong Kong's Climate Action Plan 2050: Four Decarbonisation Pillars & Adaptation", "Why Hong Kong needs both emissions mitigation and local drainage/coastal/slope adaptation", "HKSAR Environment and Ecology Bureau (Climate Action Plan 2050)", body, "#0369a1"))


# 18. EP1 Rock Cycle Mapped to Hong Kong
def gen_ep1_rock_cycle():
    body = f'''
    <rect x="355" y="92" width="250" height="68" rx="10" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="2"/>
    <text x="480" y="118" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">IGNEOUS ROCKS (~85% of HK)</text>
    <text x="480" y="138" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Intrusive: Granite (~35%) — Lion Rock, Lamma</text>
    <text x="480" y="153" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Extrusive: Volcanic Tuff (~50%) — Sai Kung, Tai Mo Shan</text>

    <rect x="65" y="295" width="280" height="80" rx="10" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="2"/>
    <text x="205" y="321" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['brown']}">SEDIMENTARY ROCKS (~15%)</text>
    <text x="205" y="341" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Sandstone &amp; Conglomerate (Pat Sin Leng, Bluff Head)</text>
    <text x="205" y="357" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Siltstone &amp; Mudstone (Tung Ping Chau)</text>

    <rect x="615" y="295" width="280" height="80" rx="10" fill="{PALETTE['purple_soft']}" stroke="{PALETTE['purple']}" stroke-width="2"/>
    <text x="755" y="321" text-anchor="middle" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['purple']}">METAMORPHIC ROCKS (&lt;1%)</text>
    <text x="755" y="341" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Marble (Yuen Long / Tin Shui Wai / Ma On Shan)</text>
    <text x="755" y="357" text-anchor="middle" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Hornfels &amp; Quartzite (contact metamorphism)</text>

    <!-- Arrows -->
    <path d="M 355 135 Q 200 175, 200 288" fill="none" stroke="{PALETTE['amber']}" stroke-width="2.5" marker-end="url(#arr-amber)"/>
    <text x="155" y="200" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['amber']}">Weathering, erosion, transport,</text>
    <text x="155" y="216" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['amber']}">deposition &amp; lithification</text>

    <line x1="345" y1="335" x2="608" y2="335" stroke="{PALETTE['purple']}" stroke-width="2.5" marker-end="url(#arr-navy)"/>
    <text x="480" y="325" text-anchor="middle" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['purple']}">High Heat + Pressure (no melting)</text>

    <path d="M 755 295 Q 755 185, 612 135" fill="none" stroke="{PALETTE['red']}" stroke-width="2.5" marker-end="url(#arr-red)"/>
    <text x="765" y="200" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Melting → Magma →</text>
    <text x="765" y="216" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Cooling &amp; crystallisation</text>

    <rect x="45" y="395" width="870" height="58" rx="8" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="65" y="418" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Key HK Geology Fact: Most Hong Kong rocks formed in the Late Jurassic–Early Cretaceous (~165–140 Ma) volcanic eruptions &amp; granite intrusions.</text>
    <text x="65" y="438" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">Engineering link: Buried karst marble in Yuen Long/Ma On Shan requires deep foundation piling checks; weathered granite causes steep-slope landslides.</text>
    '''
    save_svg("ep1/svg-rock-cycle-hk.svg", svg_wrap(960, 495, "The Rock Cycle Mapped to Hong Kong Rock Types", "How Igneous (~85%), Sedimentary (~15%), and Metamorphic (<1%) rocks transform and shape Hong Kong's relief", "HK Civil Engineering and Development Department (CEDD) & EP1 Syllabus", body, PALETTE["brown"]))


# 19. EP1 Granite Weathering & Landslide Mechanics
def gen_ep1_granite_landslide():
    body = f'''
    <!-- Left: Spheroidal Weathering -->
    <rect x="35" y="88" width="435" height="365" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="55" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['amber']}">A. Spheroidal Weathering &amp; Tor Formation in Granite</text>
    <rect x="55" y="140" width="395" height="195" rx="6" fill="#fef3c7" stroke="#b45309"/>
    <!-- Joint grid & rounded corestones -->
    <line x1="185" y1="140" x2="185" y2="335" stroke="#92400e" stroke-dasharray="4,3"/>
    <line x1="315" y1="140" x2="315" y2="335" stroke="#92400e" stroke-dasharray="4,3"/>
    <line x1="55" y1="235" x2="450" y2="235" stroke="#92400e" stroke-dasharray="4,3"/>
    <ellipse cx="120" cy="188" rx="34" ry="26" fill="#94a3b8" stroke="#475569" stroke-width="2"/>
    <ellipse cx="250" cy="188" rx="36" ry="28" fill="#94a3b8" stroke="#475569" stroke-width="2"/>
    <ellipse cx="380" cy="188" rx="32" ry="25" fill="#94a3b8" stroke="#475569" stroke-width="2"/>
    <ellipse cx="250" cy="282" rx="44" ry="30" fill="#64748b" stroke="#334155" stroke-width="2"/>
    <text x="250" y="192" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="#ffffff">Corestone</text>
    <text x="250" y="286" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="#ffffff">Unweathered Rock</text>
    <text x="120" y="285" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['brown']}">Deep Regolith</text>
    <text x="120" y="301" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['brown']}">(Kaolin clay + quartz)</text>

    <text x="55" y="362" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Hot humid HK climate drives hydrolysis of feldspar along granite joints.</text>
    <text x="55" y="382" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Corners weather fastest (3 faces exposed) → rounded corestones.</text>
    <text x="55" y="402" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Sheet erosion washes away loose regolith → exposes tors (Lion Rock)</text>
    <text x="55" y="418" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">  and deep badlands where vegetation is stripped (Castle Peak).</text>

    <!-- Right: Slope Failure & Mitigation -->
    <rect x="490" y="88" width="435" height="365" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="510" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['red']}">B. Rain-Triggered Landslide Mechanics &amp; HK Slope Fixes</text>
    <polygon points="520,165 650,165 835,310 520,310" fill="#fde68a" stroke="#78350f" stroke-width="2"/>
    <path d="M 645 165 Q 725 200, 775 262" fill="none" stroke="{PALETTE['red']}" stroke-width="3" stroke-dasharray="6,3"/>
    <text x="720" y="182" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['red']}">Shear Plane (Slip Surface)</text>
    <!-- Soil nails & weep holes -->
    <line x1="695" y1="200" x2="620" y2="232" stroke="{PALETTE['navy']}" stroke-width="3"/>
    <line x1="740" y1="236" x2="665" y2="268" stroke="{PALETTE['navy']}" stroke-width="3"/>
    <circle cx="712" cy="214" r="4" fill="{PALETTE['blue']}"/><circle cx="755" cy="248" r="4" fill="{PALETTE['blue']}"/>
    <text x="545" y="235" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['navy']}">Soil Nails</text>
    <text x="775" y="232" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['blue']}">Weep Holes</text>
    <text x="775" y="248" font-family="{FONT}" font-size="11" fill="{PALETTE['blue']}">(drain water)</text>

    <text x="510" y="344" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Failure Condition: Shear Stress &gt; Shear Strength</text>
    <text x="510" y="366" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Intense rain saturates regolith → adds weight (higher shear stress) +</text>
    <text x="520" y="382" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">  raises pore water pressure → cuts inter-grain friction (lower strength).</text>
    <text x="510" y="404" font-family="{FONT}" font-size="11.5" font-weight="700" fill="{PALETTE['teal']}">HK GEO Slope Stabilisation:</text>
    <text x="510" y="422" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Soil nails + retaining walls (raise shear strength); surface channels &amp;</text>
    <text x="520" y="438" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">  weep holes (drain pore water); flexible debris-resisting barriers.</text>
    '''
    save_svg("ep1/svg-granite-weathering-landslide.svg", svg_wrap(960, 495, "Granite Spheroidal Weathering & Hong Kong Landslide Mechanics", "How tropical chemical weathering creates corestones/deep regolith and why rainstorms trigger slope failure", "HK Geotechnical Engineering Office (GEO) & EP1 Syllabus", body, PALETTE["brown"]))


# 20. Map & GIS: Grid Reference & Contours
def gen_maps_grid_contours():
    body = f'''
    <!-- Left: 6-figure grid reference -->
    <rect x="35" y="88" width="420" height="365" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="55" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">A. 4-Figure &amp; 6-Figure Grid Reference ("Eastings then Northings")</text>
    <rect x="105" y="145" width="220" height="220" fill="#ffffff" stroke="{PALETTE['navy']}" stroke-width="1.8"/>
    <line x1="215" y1="145" x2="215" y2="365" stroke="{PALETTE['border']}" stroke-width="1.5"/>
    <line x1="105" y1="255" x2="325" y2="255" stroke="{PALETTE['border']}" stroke-width="1.5"/>
    <!-- 10ths inside bottom-left square -->
    <line x1="182" y1="255" x2="182" y2="365" stroke="{PALETTE['blue']}" stroke-dasharray="3,3"/>
    <line x1="105" y1="321" x2="215" y2="321" stroke="{PALETTE['blue']}" stroke-dasharray="3,3"/>
    <circle cx="182" cy="321" r="6" fill="{PALETTE['red']}"/>
    <text x="190" y="314" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Point P (127 844)</text>

    <text x="105" y="384" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">12</text>
    <text x="215" y="384" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">13</text>
    <text x="325" y="384" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">14</text>
    <text x="90" y="369" text-anchor="end" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">84</text>
    <text x="90" y="259" text-anchor="end" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">85</text>
    <text x="90" y="149" text-anchor="end" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">86</text>

    <text x="55" y="410" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• 4-figure grid square: 1284 (bottom-left corner of square)</text>
    <text x="55" y="428" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• 6-figure: 7 tenths east of 12 (127), 4 tenths north of 84 (844) → 127844</text>
    <text x="55" y="444" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['blue']}">Scale check (1:20,000): 1 cm on map = 200 m on ground (5 cm = 1 km)</text>

    <!-- Right: Contour Landforms -->
    <rect x="475" y="88" width="450" height="365" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="495" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['teal']}">B. Contour Patterns, Slopes &amp; Landforms</text>

    <!-- Spur vs Valley -->
    <rect x="495" y="132" width="198" height="145" rx="6" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="594" y="150" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Spur vs. Valley</text>
    <path d="M 520 175 Q 590 220, 520 265" fill="none" stroke="{PALETTE['amber']}" stroke-width="2"/>
    <path d="M 538 188 Q 575 220, 538 252" fill="none" stroke="{PALETTE['amber']}" stroke-width="2"/>
    <text x="548" y="224" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['amber']}">Spur →</text>
    <text x="548" y="238" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">V points LOW</text>

    <path d="M 665 175 Q 605 220, 665 265" fill="none" stroke="{PALETTE['blue']}" stroke-width="2"/>
    <path d="M 650 188 Q 618 220, 650 252" fill="none" stroke="{PALETTE['blue']}" stroke-width="2"/>
    <text x="652" y="224" text-anchor="end" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['blue']}">← Valley</text>
    <text x="655" y="238" text-anchor="end" font-family="{FONT}" font-size="10" fill="{PALETTE['muted']}">V points HIGH</text>

    <!-- Saddle / Col -->
    <rect x="708" y="132" width="198" height="145" rx="6" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="807" y="150" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['navy']}">Two Peaks + Saddle (Col)</text>
    <ellipse cx="755" cy="212" rx="28" ry="20" fill="none" stroke="{PALETTE['brown']}" stroke-width="2"/>
    <ellipse cx="755" cy="212" rx="14" ry="10" fill="none" stroke="{PALETTE['brown']}" stroke-width="2"/>
    <ellipse cx="860" cy="212" rx="28" ry="20" fill="none" stroke="{PALETTE['brown']}" stroke-width="2"/>
    <ellipse cx="860" cy="212" rx="14" ry="10" fill="none" stroke="{PALETTE['brown']}" stroke-width="2"/>
    <text x="807" y="216" text-anchor="middle" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['red']}">Col</text>
    <text x="807" y="264" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Low gap between two hills</text>

    <!-- Slope gradient rules -->
    <rect x="495" y="290" width="411" height="145" rx="6" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="512" y="312" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['navy']}">Reading Slope Shape &amp; Gradient</text>
    <text x="512" y="334" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Close contours = steep slope; wide contours = gentle slope</text>
    <text x="512" y="354" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Concave slope: closely spaced uphill → wider downhill</text>
    <text x="512" y="374" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Convex slope: wider uphill → closely spaced downhill</text>
    <text x="512" y="394" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Gradient = Vertical Interval (rise) / Horizontal Equivalent (run)</text>
    <text x="512" y="416" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['teal']}">Intervisibility fails if a ridge/convex hump blocks the line of sight.</text>
    '''
    save_svg("maps_gis/svg-grid-ref-contours.svg", svg_wrap(960, 495, "Topographic Map Skills: Grid References, Scale & Contour Landforms", "Essential HKDSE Hong Kong 1:20,000 and 1:5,000 map-reading rules", "HKDSE Geography Map Reading & Skills Syllabus (M1–M4)", body, PALETTE["navy"]))


# 21. Map & GIS: Layers, Vector vs Raster
def gen_maps_gis_layers():
    body = f'''
    <!-- Left: Multi-layer stack -->
    <rect x="35" y="88" width="445" height="365" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="55" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">A. Geographic Information System (GIS) Overlay Stack</text>

    <polygon points="105,155 345,130 410,165 170,190" fill="{PALETTE['red_soft']}" stroke="{PALETTE['red']}" stroke-width="1.8"/>
    <text x="255" y="164" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['red']}">Layer 4: Hazard / Land-Use Zones</text>

    <polygon points="105,215 345,190 410,225 170,250" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}" stroke-width="1.8"/>
    <text x="255" y="224" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">Layer 3: Roads, MTR &amp; Rivers</text>

    <polygon points="105,275 345,250 410,285 170,310" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}" stroke-width="1.8"/>
    <text x="255" y="284" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['green']}">Layer 2: Vegetation / Soil / Geology</text>

    <polygon points="105,335 345,310 410,345 170,370" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}" stroke-width="1.8"/>
    <text x="255" y="344" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['brown']}">Layer 1: Digital Elevation Model (DEM)</text>

    <text x="55" y="404" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Layers share a common coordinate system → spatial overlay &amp; buffering</text>
    <text x="55" y="423" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Links spatial geometry with attribute tables (e.g. slope angle, risk)</text>

    <!-- Right: Vector vs Raster + Remote Sensing -->
    <rect x="498" y="88" width="427" height="365" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="518" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['teal']}">B. Vector vs. Raster Data &amp; Remote Sensing</text>

    <rect x="518" y="134" width="188" height="142" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="612" y="155" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['blue']}">Vector Data</text>
    <circle cx="550" cy="182" r="5" fill="{PALETTE['red']}"/><text x="564" y="186" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Point (School, well)</text>
    <line x1="542" y1="210" x2="572" y2="200" stroke="{PALETTE['blue']}" stroke-width="3"/><text x="582" y="210" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Line (Road, river)</text>
    <polygon points="542,230 568,225 574,248 544,250" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}" stroke-width="2"/><text x="582" y="242" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Polygon (Park, zone)</text>
    <text x="612" y="266" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Sharp boundaries; compact file</text>

    <rect x="718" y="134" width="188" height="142" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="812" y="155" text-anchor="middle" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['amber']}">Raster Data (Pixels)</text>
    <rect x="752" y="168" width="22" height="22" fill="#bbf7d0" stroke="#94a3b8"/>
    <rect x="774" y="168" width="22" height="22" fill="#86efac" stroke="#94a3b8"/>
    <rect x="796" y="168" width="22" height="22" fill="#93c5fd" stroke="#94a3b8"/>
    <rect x="818" y="168" width="22" height="22" fill="#60a5fa" stroke="#94a3b8"/>
    <rect x="752" y="190" width="22" height="22" fill="#86efac" stroke="#94a3b8"/>
    <rect x="774" y="190" width="22" height="22" fill="#93c5fd" stroke="#94a3b8"/>
    <rect x="796" y="190" width="22" height="22" fill="#60a5fa" stroke="#94a3b8"/>
    <rect x="818" y="190" width="22" height="22" fill="#93c5fd" stroke="#94a3b8"/>
    <rect x="752" y="212" width="22" height="22" fill="#fde68a" stroke="#94a3b8"/>
    <rect x="774" y="212" width="22" height="22" fill="#bbf7d0" stroke="#94a3b8"/>
    <rect x="796" y="212" width="22" height="22" fill="#86efac" stroke="#94a3b8"/>
    <rect x="818" y="212" width="22" height="22" fill="#93c5fd" stroke="#94a3b8"/>
    <text x="812" y="253" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['ink']}">Grid cells (Elevation, NDVI)</text>
    <text x="812" y="267" text-anchor="middle" font-family="{FONT}" font-size="10.5" fill="{PALETTE['muted']}">Satellite imagery; continuous surfaces</text>

    <rect x="518" y="290" width="388" height="145" rx="7" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <text x="535" y="313" font-family="{FONT}" font-size="12.5" font-weight="700" fill="{PALETTE['navy']}">HK Remote Sensing &amp; CSDI Applications</text>
    <text x="535" y="335" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Landsat / Sentinel-2 track Deep Bay reclamation &amp; Borneo peat fires</text>
    <text x="535" y="355" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• LiDAR &amp; aerial photos map landslide scars under dense tree cover</text>
    <text x="535" y="375" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• CSDI (Common Spatial Data Infrastructure) shares HK open map layers</text>
    <text x="535" y="400" font-family="{FONT}" font-size="11" font-weight="700" fill="{PALETTE['teal']}">Watch spatial resolution: finer pixels show detail but enlarge files.</text>
    '''
    save_svg("maps_gis/svg-gis-layers-vector-raster.svg", svg_wrap(960, 495, "GIS Data Models (Vector vs. Raster) & Multi-Layer Overlay", "How Geographic Information Systems combine spatial layers and satellite remote sensing in Hong Kong", "HKDSE Geography Map & GIS Notes (M5–M6)", body, PALETTE["navy"]))


# 22. Fieldwork Enquiry Cycle & Sampling
def gen_fieldwork_cycle():
    body = f'''
    <!-- 5-Stage Enquiry Cycle -->
    <rect x="35" y="88" width="890" height="175" rx="10" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="55" y="114" font-family="{FONT}" font-size="14" font-weight="700" fill="{PALETTE['navy']}">A. Five-Stage Geographical Enquiry Cycle (Paper 1 Section B Compulsory)</text>

    <rect x="50" y="134" width="154" height="92" rx="8" fill="{PALETTE['blue_soft']}" stroke="{PALETTE['blue']}"/>
    <text x="127" y="156" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['blue']}">1. Planning</text>
    <text x="127" y="176" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Set enquiry question,</text>
    <text x="127" y="192" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">hypothesis, site &amp;</text>
    <text x="127" y="208" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">risk assessment</text>

    <line x1="204" y1="180" x2="224" y2="180" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>

    <rect x="229" y="134" width="154" height="92" rx="8" fill="{PALETTE['teal_soft']}" stroke="{PALETTE['teal']}"/>
    <text x="306" y="156" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['teal']}">2. Data Collection</text>
    <text x="306" y="176" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Primary (transect, flow,</text>
    <text x="306" y="192" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">land-use, survey) &amp;</text>
    <text x="306" y="208" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Secondary sources</text>

    <line x1="383" y1="180" x2="403" y2="180" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>

    <rect x="408" y="134" width="154" height="92" rx="8" fill="{PALETTE['green_soft']}" stroke="{PALETTE['green']}"/>
    <text x="485" y="156" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['green']}">3. Data Processing</text>
    <text x="485" y="176" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Clean, tabulate, calculate</text>
    <text x="485" y="192" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">mean/discharge &amp; plot</text>
    <text x="485" y="208" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">graphs/transect maps</text>

    <line x1="562" y1="180" x2="582" y2="180" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>

    <rect x="587" y="134" width="154" height="92" rx="8" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['amber']}"/>
    <text x="664" y="156" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['amber']}">4. Interpretation</text>
    <text x="664" y="176" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Describe patterns,</text>
    <text x="664" y="192" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">explain anomalies &amp;</text>
    <text x="664" y="208" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">test hypothesis</text>

    <line x1="741" y1="180" x2="761" y2="180" stroke="{PALETTE['navy']}" stroke-width="2" marker-end="url(#arr-navy)"/>

    <rect x="766" y="134" width="144" height="92" rx="8" fill="{PALETTE['purple_soft']}" stroke="{PALETTE['purple']}"/>
    <text x="838" y="156" text-anchor="middle" font-family="{FONT}" font-size="12" font-weight="700" fill="{PALETTE['purple']}">5. Evaluation</text>
    <text x="838" y="176" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">Check validity,</text>
    <text x="838" y="192" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">sampling bias &amp;</text>
    <text x="838" y="208" text-anchor="middle" font-family="{FONT}" font-size="11" fill="{PALETTE['ink']}">suggest improvements</text>

    <!-- Bottom: Sampling Methods -->
    <rect x="35" y="280" width="286" height="175" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="53" y="304" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['blue']}">Random Sampling</text>
    <rect x="55" y="318" width="246" height="58" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <circle cx="88" cy="336" r="5" fill="{PALETTE['red']}"/><circle cx="156" cy="360" r="5" fill="{PALETTE['red']}"/><circle cx="195" cy="332" r="5" fill="{PALETTE['red']}"/><circle cx="240" cy="355" r="5" fill="{PALETTE['red']}"/><circle cx="275" cy="338" r="5" fill="{PALETTE['red']}"/>
    <text x="55" y="396" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Unbiased random number selection</text>
    <text x="55" y="414" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Risk: May cluster or miss rare sub-zones</text>

    <rect x="337" y="280" width="286" height="175" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="355" y="304" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['teal']}">Systematic Sampling</text>
    <rect x="357" y="318" width="246" height="58" fill="#ffffff" stroke="{PALETTE['border']}"/>
    <line x1="370" y1="347" x2="590" y2="347" stroke="{PALETTE['border']}" stroke-width="2"/>
    <circle cx="385" cy="347" r="5" fill="{PALETTE['teal']}"/><circle cx="435" cy="347" r="5" fill="{PALETTE['teal']}"/><circle cx="485" cy="347" r="5" fill="{PALETTE['teal']}"/><circle cx="535" cy="347" r="5" fill="{PALETTE['teal']}"/><circle cx="585" cy="347" r="5" fill="{PALETTE['teal']}"/>
    <text x="357" y="396" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Regular intervals (every 10 m / 5th shop)</text>
    <text x="357" y="414" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Best for transects along slopes/coasts/streets</text>

    <rect x="639" y="280" width="286" height="175" rx="9" fill="{PALETTE['panel']}" stroke="{PALETTE['border']}"/>
    <text x="657" y="304" font-family="{FONT}" font-size="13" font-weight="700" fill="{PALETTE['amber']}">Stratified Sampling</text>
    <rect x="659" y="318" width="120" height="58" fill="{PALETTE['green_soft']}" stroke="{PALETTE['border']}"/>
    <rect x="781" y="318" width="124" height="58" fill="{PALETTE['amber_soft']}" stroke="{PALETTE['border']}"/>
    <circle cx="695" cy="340" r="5" fill="{PALETTE['green']}"/><circle cx="740" cy="356" r="5" fill="{PALETTE['green']}"/>
    <circle cx="815" cy="336" r="5" fill="{PALETTE['amber']}"/><circle cx="848" cy="358" r="5" fill="{PALETTE['amber']}"/><circle cx="878" cy="342" r="5" fill="{PALETTE['amber']}"/>
    <text x="659" y="396" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Proportional quota per subgroup/zone</text>
    <text x="659" y="414" font-family="{FONT}" font-size="11.5" fill="{PALETTE['ink']}">• Ensures small sub-groups are represented</text>
    <text x="659" y="434" font-family="{FONT}" font-size="10.5" font-weight="700" fill="{PALETTE['navy']}">2027 FBQ: Industry, Coasts &amp; Sustainable City</text>
    '''
    save_svg("fieldwork/svg-enquiry-cycle-sampling.svg", svg_wrap(960, 495, "Geographical Fieldwork Enquiry Cycle & Sampling Methods", "Paper 1 Section B fieldwork methodology and 2027 assessment modules (Industry, Coastal Environment, Sustainable City)", "HKEAA HKDSE Geography 2027 Assessment Framework & FBQ Manual", body, PALETTE["navy"]))


def main():
    gen_cp2_river_long_profile()
    gen_cp2_river_engineering()
    gen_cp2_coastal_lsd()
    gen_cp3_industrial_factors()
    gen_cp4_bid_rent()
    gen_cp4_hk_map()
    gen_cp4_sponge_city()
    gen_cp5_farming_system()
    gen_cp5_sahel_conservation()
    gen_cp5_socal_salinisation()
    gen_cp6_vertical_layers()
    gen_cp6_global_map()
    gen_cp6_feedback()
    gen_cp7_energy_balance()
    gen_cp7_feedbacks()
    gen_cp7_uhi()
    gen_cp7_hk_climate()
    gen_ep1_rock_cycle()
    gen_ep1_granite_landslide()
    gen_maps_grid_contours()
    gen_maps_gis_layers()
    gen_fieldwork_cycle()
    svgs = list(ASSETS.rglob("*.svg"))
    print(f"Generated {len(svgs)} SVG diagrams/maps.")


if __name__ == "__main__":
    main()
