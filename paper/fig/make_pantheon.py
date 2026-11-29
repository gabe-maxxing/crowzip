"""Pantheon figure: seats and problems as figures from antiquity and the Renaissance.
Original drawings (simple emblems), no vendor logos. Seat rings use each vendor's brand colour.
Writes paper/fig/pantheon.svg (+ .pdf if cairosvg is installed)."""
import os
H = os.path.dirname(os.path.abspath(__file__))
INK, GOLD, PAPER, PAPER2 = "#4a3b2a", "#b08d57", "#f4ead3", "#efe2c4"

# brand colours: DeepSeek #4D6BFE, Qwen #615CED, Claude #D97757 from published palettes;
# OpenAI / xAI are monochrome brands; Z.ai and Kimi hexes are approximations (not published).
SEATS = [
    ("Codex", "Sisyphus", "ITERVM ET ITERVM", "relentless builder", "#0d0d0d", "boulder"),
    ("Claude", "The Fool", "RIDENDO DICERE VERVM", "creative partner, reviewer", "#d97757", "jester"),
    ("Grok", "Diogenes", "HOMINEM QVAERO", "blunt critic", "#5a5a5a", "lantern"),
    ("DeepSeek", "Archimedes", "DA MIHI VBI CONSISTAM", "cheap, deep leverage", "#4d6bfe", "lever"),
    ("Qwen", "Euclid", "ORDINE GEOMETRICO", "numbered steps", "#615ced", "compass"),
    ("GLM", "Herodotus", "CAVSAS RERVM", "context first", "#1f2a5c", "scroll"),
    ("Kimi", "Themis", "SVVM CVIQVE", "the neutral judge", "#1783ff", "scales"),
    ("Orchestrator", "Corvus", "NVNTIVS OMNIVM", "Apollo's messenger", INK, "crow"),
]
PROBLEMS = [
    ("P1 Scarcity", "Daedalus", "EX PAVCIS ALAE", "wings from feathers and wax", "wings"),
    ("P2 Fragmentation", "The Hydra", "MVLTA CAPITA", "many heads, no centre", "hydra"),
    ("P3 Babel", "Tower of Babel", "CONFVSIO LINGVARVM", "one tower, split tongues", "tower"),
    ("P4 Decompression", "Hermes", "INTERPRES", "the interpreter", "caduceus"),
    ("P5 One-size output", "Procrustes", "VNA MENSVRA OMNIBVS", "one bed for every guest", "bed"),
    ("P6 Cold prompting", "Pygmalion", "ARS DAT VITAM", "the sculptor who shapes", "statue"),
]


def emblem(kind, cx, cy, c):
    s = f'stroke="{c}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"'
    f = f'fill="{c}"'
    E = {
        "boulder": f'<path d="M{cx-30} {cy+22} L{cx+30} {cy-14}" {s}/><circle cx="{cx+6}" cy="{cy-8}" r="12" {f}/><path d="M{cx-10} {cy+14} l-6 -12 m6 12 l6 -8" {s}/>',
        "jester": f'<path d="M{cx-24} {cy+14} Q{cx-30} {cy-18} {cx-14} {cy-24} Q{cx-4} {cy-6} {cx} {cy-28} Q{cx+4} {cy-6} {cx+14} {cy-24} Q{cx+30} {cy-18} {cx+24} {cy+14} Z" {f}/><circle cx="{cx-14}" cy="{cy-28}" r="4" fill="{GOLD}"/><circle cx="{cx}" cy="{cy-32}" r="4" fill="{GOLD}"/><circle cx="{cx+14}" cy="{cy-28}" r="4" fill="{GOLD}"/><path d="M{cx-26} {cy+18} H{cx+26}" {s}/>',
        "lantern": f'<path d="M{cx} {cy-30} v6 M{cx-8} {cy-30} h16" {s}/><rect x="{cx-14}" y="{cy-22}" width="28" height="38" rx="4" {s}/><path d="M{cx} {cy-10} q8 10 0 18 q-8 -8 0 -18" fill="{GOLD}"/><path d="M{cx-18} {cy+18} h36" {s}/>',
        "lever": f'<path d="M{cx-34} {cy+4} L{cx+34} {cy-14}" {s}/><path d="M{cx-6} {cy+20} L{cx+2} {cy-4} L{cx+10} {cy+20} Z" {f}/><circle cx="{cx+26}" cy="{cy-26}" r="10" {s}/><path d="M{cx+16} {cy-26} h20 M{cx+26} {cy-36} v20" stroke="{c}" stroke-width="1.2"/>',
        "compass": f'<path d="M{cx} {cy-28} L{cx-18} {cy+22} M{cx} {cy-28} L{cx+18} {cy+22}" {s}/><circle cx="{cx}" cy="{cy-28}" r="4" {f}/><path d="M{cx-26} {cy+22} A 26 26 0 0 1 {cx+26} {cy+22}" stroke="{GOLD}" stroke-width="2" fill="none"/>',
        "scroll": f'<rect x="{cx-22}" y="{cy-20}" width="44" height="40" {s}/><circle cx="{cx-22}" cy="{cy-20}" r="5" {f}/><circle cx="{cx+22}" cy="{cy+20}" r="5" {f}/><path d="M{cx-12} {cy-8} h24 M{cx-12} {cy} h24 M{cx-12} {cy+8} h16" stroke="{c}" stroke-width="1.4"/>',
        "scales": f'<path d="M{cx} {cy-28} v48 M{cx-14} {cy+22} h28 M{cx-30} {cy-18} h60" {s}/><path d="M{cx-30} {cy-18} l-8 18 h16 z M{cx+30} {cy-18} l-8 18 h16 z" {f}/>',
        "crow": f'<path d="M{cx-30} {cy+6} Q{cx-10} {cy-2} {cx} {cy-14} Q{cx+10} {cy-24} {cx+22} {cy-18} L{cx+32} {cy-16} L{cx+22} {cy-12} Q{cx+16} {cy+4} {cx+2} {cy+12} L{cx-8} {cy+26} L{cx-10} {cy+12} Q{cx-22} {cy+12} {cx-30} {cy+6} Z" {f}/><circle cx="{cx+18}" cy="{cy-17}" r="1.8" fill="{GOLD}"/>',
        "wings": f'<path d="M{cx-2} {cy+18} Q{cx-34} {cy+4} {cx-34} {cy-24} Q{cx-16} {cy-8} {cx-2} {cy+18} Z M{cx+2} {cy+18} Q{cx+34} {cy+4} {cx+34} {cy-24} Q{cx+16} {cy-8} {cx+2} {cy+18} Z" {f}/><path d="M{cx-24} {cy-6} l10 10 M{cx-28} {cy+4} l12 6 M{cx+24} {cy-6} l-10 10 M{cx+28} {cy+4} l-12 6" stroke="{PAPER}" stroke-width="1.4"/>',
        "hydra": f'<path d="M{cx} {cy+24} Q{cx} {cy} {cx-22} {cy-18} M{cx} {cy+24} Q{cx} {cy-4} {cx-6} {cy-28} M{cx} {cy+24} Q{cx} {cy-4} {cx+8} {cy-28} M{cx} {cy+24} Q{cx} {cy} {cx+24} {cy-16}" {s}/><circle cx="{cx-22}" cy="{cy-18}" r="4.5" {f}/><circle cx="{cx-6}" cy="{cy-28}" r="4.5" {f}/><circle cx="{cx+8}" cy="{cy-28}" r="4.5" {f}/><circle cx="{cx+24}" cy="{cy-16}" r="4.5" {f}/>',
        "tower": f'<path d="M{cx-28} {cy+24} h56 l-6 -12 h-44 z M{cx-22} {cy+12} h44 l-6 -12 h-32 z M{cx-16} {cy} h32 l-6 -12 h-20 z M{cx-10} {cy-12} h20 l-5 -12 h-10 z" {f} stroke="{PAPER}" stroke-width="1.6"/><path d="M{cx-4} {cy-24} l3 -6 l3 6" {s}/>',
        "caduceus": f'<path d="M{cx} {cy-30} v56" {s}/><path d="M{cx-8} {cy+20} Q{cx+14} {cy+10} {cx} {cy+2} Q{cx-14} {cy-6} {cx} {cy-14} Q{cx+10} {cy-20} {cx+4} {cy-24} M{cx+8} {cy+20} Q{cx-14} {cy+10} {cx} {cy+2} Q{cx+14} {cy-6} {cx} {cy-14} Q{cx-10} {cy-20} {cx-4} {cy-24}" stroke="{c}" stroke-width="2" fill="none"/><path d="M{cx} {cy-26} q-16 -10 -26 -2 q14 0 26 6 M{cx} {cy-26} q16 -10 26 -2 q-14 0 -26 6" {f}/>',
        "bed": f'<rect x="{cx-30}" y="{cy-4}" width="60" height="12" {f}/><path d="M{cx-30} {cy-16} v34 M{cx+30} {cy-10} v28" {s}/><path d="M{cx-24} {cy-12} v6 M{cx-12} {cy-12} v4 M{cx} {cy-12} v6 M{cx+12} {cy-12} v4 M{cx+24} {cy-12} v6" stroke="{GOLD}" stroke-width="1.6"/>',
        "statue": f'<circle cx="{cx}" cy="{cy-20}" r="8" {f}/><path d="M{cx-12} {cy+8} Q{cx-12} {cy-10} {cx} {cy-10} Q{cx+12} {cy-10} {cx+12} {cy+8} Z" {f}/><rect x="{cx-18}" y="{cy+8}" width="36" height="8" {f}/><path d="M{cx+20} {cy-24} l10 -8 M{cx+22} {cy-14} l12 -2" stroke="{GOLD}" stroke-width="2"/>',
    }
    return E[kind]


def medal(x, y, title, figure, motto, role, ring, kind, r=66):
    p = f'<g><circle cx="{x}" cy="{y}" r="{r+8}" fill="{ring}"/><circle cx="{x}" cy="{y}" r="{r+3}" fill="{GOLD}"/>'
    p += f'<circle cx="{x}" cy="{y}" r="{r}" fill="{PAPER2}"/><circle cx="{x}" cy="{y}" r="{r-7}" fill="none" stroke="{GOLD}" stroke-width="1" stroke-dasharray="2 3"/>'
    p += f'<path id="arc{x}{y}" d="M{x-r+12} {y} A {r-12} {r-12} 0 0 1 {x+r-12} {y}" fill="none"/>'
    p += f'<text font-size="8.5" letter-spacing="1.2" fill="{INK}"><textPath href="#arc{x}{y}" startOffset="50%" text-anchor="middle">{motto}</textPath></text>'
    p += emblem(kind, x, y + 6, ring if ring not in ("#0d0d0d",) else INK)
    p += f'<text x="{x}" y="{y+r+30}" text-anchor="middle" font-size="15" font-variant="small-caps" fill="{INK}" font-weight="bold">{figure}</text>'
    p += f'<text x="{x}" y="{y+r+47}" text-anchor="middle" font-size="12" fill="{ring if ring != INK else INK}" font-weight="bold">{title}</text>'
    p += f'<text x="{x}" y="{y+r+62}" text-anchor="middle" font-size="10.5" font-style="italic" fill="{INK}">{role}</text></g>'
    return p


def build():
    W, Hh = 1200, 760
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {Hh}" font-family="Georgia, \'Times New Roman\', serif">',
         f'<rect width="{W}" height="{Hh}" fill="{PAPER}"/>',
         f'<rect x="10" y="10" width="{W-20}" height="{Hh-20}" fill="none" stroke="{GOLD}" stroke-width="2"/>',
         f'<rect x="18" y="18" width="{W-36}" height="{Hh-36}" fill="none" stroke="{GOLD}" stroke-width="0.8"/>',
         f'<text x="{W/2}" y="58" text-anchor="middle" font-size="24" font-variant="small-caps" letter-spacing="3" fill="{INK}">The Seats</text>',
         f'<text x="{W/2}" y="414" text-anchor="middle" font-size="24" font-variant="small-caps" letter-spacing="3" fill="{INK}">The Problems</text>']
    for i, (t, fg, mo, ro, col, k) in enumerate(SEATS):
        o.append(medal(90 + i * 145, 170, t, fg, mo, ro, col, k, r=58))
    for i, (t, fg, mo, ro, k) in enumerate(PROBLEMS):
        o.append(medal(130 + i * 188, 530, t, fg, mo, ro, INK, k, r=62))
    o.append(f'<text x="{W/2}" y="{Hh-30}" text-anchor="middle" font-size="10" font-style="italic" fill="{INK}">Archetypes are a readable interface to observed behaviour, not claims about inner life. Ring colours follow each vendor where published.</text>')
    o.append("</svg>")
    return "\n".join(o)


if __name__ == "__main__":
    svg = build()
    open(f"{H}/pantheon.svg", "w").write(svg)
    try:
        import cairosvg
        cairosvg.svg2pdf(bytestring=svg.encode(), write_to=f"{H}/pantheon.pdf")
    except ImportError:
        print("cairosvg missing: only SVG written")
    print("pantheon ok")
