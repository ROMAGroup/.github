#!/usr/bin/env python3
"""Writes the org profile's animated SVGs (profile/assets/*.svg).

Standard library only. Run from the repo root: python3 tools/make_assets.py
Every SVG is self-contained: no scripts, no external fonts or images, CSS
animation only, and a prefers-reduced-motion path. GitHub shows them through
<img>, which allows exactly that.
"""
import random
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "profile" / "assets"

THEMES = {
    "dark": dict(bg="#07090c", panel="#0d1116", edge="#222a33", ink="#f3eee4",
                 muted="#a1abb6", faint="#2a333d", accent="#ff6a2b", glow=0.42),
    "light": dict(bg="#f5f2eb", panel="#fbfaf6", edge="#d9d2c4", ink="#101318",
                  muted="#48515b", faint="#d8d1c3", accent="#c8410b", glow=0.22),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
EASE = "cubic-bezier(0.16,1,0.3,1)"
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"

# Heavy block letters, two cells thick, drawn for this wordmark.
GLYPHS = {
    "R": ["111110", "110011", "110011", "111110", "110110", "110011", "110011"],
    "O": ["011110", "110011", "110011", "110011", "110011", "110011", "011110"],
    "M": ["1100011", "1110111", "1111111", "1101011", "1100011", "1100011", "1100011"],
    "A": ["011110", "110011", "110011", "111111", "110011", "110011", "110011"],
}


def svg(w, h, title, css, body):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{title}">'
            f'<title>{title}</title><style>{css}{RM}</style>{body}</svg>\n')


def hero(t):
    w, h, cell = 1200, 460, 30
    widths = [len(GLYPHS[c][0]) for c in "ROMA"]
    total = (sum(widths) + 3) * cell
    x0, y0 = (w - total) // 2, 74
    cells, col0 = [], 0
    for letter in "ROMA":
        for r, row in enumerate(GLYPHS[letter]):
            for c, bit in enumerate(row):
                if bit == "1":
                    col = col0 + c
                    d = 0.1 + col * 0.035 + (6 - r) * 0.03
                    cells.append((x0 + col * cell, y0 + r * cell, d))
        col0 += len(GLYPHS[letter][0]) + 1
    s = cell + 0.6  # overlap hides seams between blocks
    base = "".join(f'<rect class="b" x="{x}" y="{y}" width="{s}" height="{s}" style="animation-delay:{d:.2f}s"/>'
                   for x, y, d in cells)
    clip = "".join(f'<rect x="{x}" y="{y}" width="{s}" height="{s}"/>' for x, y, _ in cells)
    rnd = random.Random(7)
    embers = "".join(
        f'<rect class="e" x="{rnd.randint(60, w-60)}" y="{rnd.randint(300, 430)}" width="{sz}" height="{sz}" '
        f'style="animation-duration:{rnd.uniform(4,7):.1f}s;animation-delay:{rnd.uniform(0,6):.1f}s"/>'
        for sz in [rnd.choice([4, 5, 6, 8]) for _ in range(30)])
    k, m = 26, 22  # corner bracket inset and length
    br = (f'M{k} {k+m}V{k}H{k+m} M{w-k-m} {k}H{w-k}V{k+m} '
          f'M{w-k} {h-k-m}V{h-k}H{w-k-m} M{k+m} {h-k}H{k}V{h-k-m}')
    yb = y0 + 7 * cell
    css = f"""
.b{{fill:{t['ink']};animation:slam .6s {EASE} backwards}}
.sw{{animation:sweep 6s cubic-bezier(.6,0,.4,1) 1.6s infinite backwards}}
.g{{animation:pulse 5s ease-in-out infinite}}
.e{{fill:{t['accent']};opacity:0;animation:rise 5s linear infinite}}
.br{{fill:none;stroke:{t['accent']};stroke-width:3;animation:in .8s ease-out 1.2s backwards}}
.cap{{font:800 24px {SANS};fill:{t['ink']};letter-spacing:.32em;animation:in .8s ease-out 1.1s backwards}}
.sub{{font:600 15px {SANS};fill:{t['muted']};letter-spacing:.42em;animation:in .8s ease-out 1.3s backwards}}
@keyframes slam{{from{{transform:translateY(-60px);opacity:0}}60%{{opacity:1}}}}
@keyframes sweep{{0%{{transform:translateX(-500px)}}55%,100%{{transform:translateX(1400px)}}}}
@keyframes pulse{{0%,100%{{opacity:.55}}50%{{opacity:1}}}}
@keyframes rise{{0%{{opacity:0;transform:translateY(0)}}15%{{opacity:.9}}100%{{opacity:0;transform:translateY(-160px)}}}}
@keyframes in{{from{{opacity:0}}}}
"""
    body = f"""<defs>
<radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{t['accent']}" stop-opacity="{t['glow']}"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></radialGradient>
<linearGradient id="band" x1="0" x2="1"><stop offset="0" stop-color="{t['accent']}" stop-opacity="0"/><stop offset=".5" stop-color="{t['accent']}"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></linearGradient>
<clipPath id="word">{clip}</clipPath>
</defs>
<rect width="{w}" height="{h}" rx="18" fill="{t['bg']}"/>
<ellipse class="g" cx="{w/2}" cy="{y0+105}" rx="560" ry="230" fill="url(#glow)"/>
{embers}
<g>{base}</g>
<g clip-path="url(#word)"><rect class="sw" x="0" y="{y0-20}" width="260" height="{7*cell+40}" fill="url(#band)" transform="skewX(-18)"/></g>
<path class="br" d="{br}"/>
<text class="cap" x="{w/2}" y="{yb+72}" text-anchor="middle">AGENT-LED GAME DEVELOPMENT STUDIO</text>
<text class="sub" x="{w/2}" y="{yb+108}" text-anchor="middle">TEXAS</text>
"""
    return svg(w, h, "ROMA, agent-led game development studio", css, body)


# --- Repo cards -------------------------------------------------------------

def motif_sourcecontrol(t):
    commits = [(400, 150), (440, 150), (500, 150), (560, 150)]
    sq = "".join(f'<rect class="c" x="{x-7}" y="{y-7}" width="14" height="14" rx="2" style="animation-delay:{i*0.35:.2f}s"/>'
                 for i, (x, y) in enumerate(commits))
    return (f'<path class="ln" d="M380 150H580"/>'
            f'<path class="br" d="M440 150C460 150 460 92 480 92H500C520 92 520 150 540 150" pathLength="100"/>'
            f'<rect class="c a" x="483" y="85" width="14" height="14" rx="2" style="animation-delay:.6s"/>{sq}'
            f'<rect class="tr" x="376" y="146" width="8" height="8" rx="1"/>'), f"""
.ln{{stroke:{t['faint']};stroke-width:4;fill:none}}
.br{{stroke:{t['accent']};stroke-width:4;fill:none;stroke-dasharray:100;animation:draw 3.6s {EASE} infinite}}
.c{{fill:{t['ink']};transform-box:fill-box;transform-origin:center;animation:pop 3.6s {EASE} infinite}}
.a{{fill:{t['accent']}}}
.tr{{fill:{t['accent']};animation:run 3.6s linear infinite}}
@keyframes draw{{0%{{stroke-dashoffset:100}}40%,100%{{stroke-dashoffset:0}}}}
@keyframes pop{{0%{{transform:scale(0)}}12%,100%{{transform:scale(1)}}}}
@keyframes run{{from{{transform:translateX(0)}}to{{transform:translateX(200px)}}}}
"""


def motif_dashboard(t):
    rnd = random.Random(3)
    bars = []
    for i in range(9):
        x = 392 + i * 20
        hgt = rnd.randint(40, 110)
        cls = "bar a" if i == 6 else "bar"
        bars.append(f'<rect class="{cls}" x="{x}" y="{176-hgt}" width="12" height="{hgt}" rx="2" '
                    f'style="animation-delay:{i*0.12:.2f}s;animation-duration:{rnd.uniform(1.8,2.8):.1f}s"/>')
    return (f'<path d="M384 182H572" stroke="{t["faint"]}" stroke-width="3"/>' + "".join(bars)), f"""
.bar{{fill:{t['ink']};transform-box:fill-box;transform-origin:bottom;animation:eq 2.2s ease-in-out infinite alternate}}
.a{{fill:{t['accent']}}}
@keyframes eq{{from{{transform:scaleY(.35)}}to{{transform:scaleY(1)}}}}
"""


def motif_agentevals(t):
    rnd = random.Random(11)
    cells = []
    for r in range(5):
        for c in range(7):
            x, y = 400 + c * 24, 70 + r * 24
            v = rnd.random()
            cls = "q a" if v > 0.82 else ("q" if v > 0.25 else "q o")
            cells.append(f'<rect class="{cls}" x="{x}" y="{y}" width="18" height="18" rx="3" '
                         f'style="animation-delay:{(r*7+c)*0.06:.2f}s"/>')
    return "".join(cells), f"""
.q{{fill:{t['ink']};animation:tick 4.2s steps(1) infinite backwards}}
.a{{fill:{t['accent']}}}
.o{{fill:none;stroke:{t['faint']};stroke-width:2}}
@keyframes tick{{0%{{opacity:.12}}8%,85%{{opacity:1}}100%{{opacity:.12}}}}
"""


def motif_driftlight(t):
    blocks = []
    for i in range(9):
        x = 384 + i * 22
        cls = "blk dig" if i == 3 else "blk"
        blocks.append(f'<rect class="{cls}" x="{x}" y="160" width="20" height="20" rx="2"/>')
    return ("".join(blocks)
            + '<rect class="blk put" x="516" y="138" width="20" height="20" rx="2"/>'
            + f'<rect class="f1" x="410" y="126" width="18" height="30" rx="3"/>'
            + f'<rect class="f2" x="474" y="126" width="18" height="30" rx="3"/>'), f"""
.blk{{fill:{t['ink']}}}
.dig{{animation:dig 3s steps(1) infinite}}
.put{{fill:{t['accent']};opacity:.0;animation:put 3s {EASE} infinite}}
.f1{{fill:{t['accent']};animation:hop 1.5s {EASE} infinite}}
.f2{{fill:{t['ink']};animation:hop 1.5s {EASE} .75s infinite}}
@keyframes dig{{0%,40%{{opacity:1}}45%,95%{{opacity:0}}}}
@keyframes put{{0%,45%{{opacity:0;transform:translateY(-30px)}}60%,95%{{opacity:1;transform:none}}100%{{opacity:0}}}}
@keyframes hop{{0%,100%{{transform:none}}35%{{transform:translateY(-38px)}}}}
"""


def motif_handbook(t):
    ws = [170, 140, 176, 110, 150]
    lines = "".join(f'<rect class="l{" a" if i == 0 else ""}" x="396" y="{72+i*24}" width="{wd}" height="10" rx="3" '
                    f'style="animation-delay:{i*0.4:.1f}s"/>' for i, wd in enumerate(ws))
    return lines, f"""
.l{{fill:{t['ink']};transform-box:fill-box;transform-origin:left;animation:type 4s {EASE} infinite backwards}}
.a{{fill:{t['accent']}}}
@keyframes type{{0%{{transform:scaleX(0)}}25%,90%{{transform:scaleX(1)}}100%{{transform:scaleX(0)}}}}
"""


def motif_about(t):
    rings = "".join(f'<rect class="r" x="440" y="80" width="80" height="80" rx="6" style="animation-delay:{i*1.0:.1f}s"/>'
                    for i in range(3))
    return (rings + f'<rect x="466" y="106" width="28" height="28" rx="3" fill="{t["accent"]}"/>'), f"""
.r{{fill:none;stroke:{t['ink']};stroke-width:3;transform-box:fill-box;transform-origin:center;opacity:0;animation:ping 3s ease-out infinite}}
@keyframes ping{{0%{{transform:scale(.4);opacity:0}}20%{{opacity:.9}}100%{{transform:scale(1.6);opacity:0}}}}
"""


CARDS = [
    ("sourcecontrol", "SourceControl", ["Version control built for AI agents.", "Private files reach the server encrypted."], "SOURCE-AVAILABLE", motif_sourcecontrol),
    ("driftlight", "Driftlight", ["Fast 2D fighter on an arena you dig", "and build mid-fight. Practice game."], "SOURCE-AVAILABLE", motif_driftlight),
    ("dashboard", "Dashboard", ["The studio app: notes, meetings, goals", "and milestones in one view."], "OPEN SOURCE · APACHE-2.0", motif_dashboard),
    ("agentevals", "AgentEvals", ["Benchmarks AI agents on studio work", "and catches regressions."], "OPEN SOURCE · BSD-2", motif_agentevals),
    ("handbook", "Handbook", ["How every ROMA repo is written,", "tested, reviewed and shipped."], "OPEN SOURCE · BSD-2", motif_handbook),
    ("about", "About", ["What ROMA is, its priorities", "and its decisions."], "OPEN SOURCE · BSD-2", motif_about),
]


def card(t, name, lines, tag, motif):
    w, h = 600, 260
    art, art_css = motif(t)
    tw = len(tag) * 9.4 + 28
    css = f"""
.n{{font:800 38px {SANS};fill:{t['ink']};letter-spacing:-.01em}}
.d{{font:400 18px {SANS};fill:{t['muted']}}}
.tg{{font:700 12px {SANS};fill:{t['muted']};letter-spacing:.14em}}
.go{{fill:none;stroke:{t['accent']};stroke-width:3;stroke-linecap:square;animation:nudge 2.4s ease-in-out infinite}}
@keyframes nudge{{0%,100%{{transform:none}}50%{{transform:translateX(5px)}}}}
{art_css}"""
    desc = "".join(f'<text class="d" x="36" y="{122+i*26}">{ln}</text>' for i, ln in enumerate(lines))
    body = f"""<rect x="1" y="1" width="{w-2}" height="{h-2}" rx="16" fill="{t['panel']}" stroke="{t['edge']}" stroke-width="2"/>
<text class="n" x="36" y="80">{name}</text>
{desc}
<rect x="36" y="196" width="{tw:.0f}" height="28" rx="6" fill="none" stroke="{t['edge']}" stroke-width="1.5"/>
<text class="tg" x="50" y="214.5">{tag}</text>
<path class="go" d="M536 210H560M550 200L560 210L550 220"/>
<g>{art}</g>"""
    return svg(w, h, f"{name}: {' '.join(lines)} Open the repository.", css, body)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for theme, t in THEMES.items():
        (OUT / f"hero-{theme}.svg").write_text(hero(t))
        for slug, name, lines, tag, motif in CARDS:
            (OUT / f"card-{slug}-{theme}.svg").write_text(card(t, name, lines, tag, motif))
    for p in sorted(OUT.glob("*.svg")):
        print(f"{p.name}: {p.stat().st_size} bytes")


if __name__ == "__main__":
    main()
