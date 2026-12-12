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
    "dark": dict(bg="#08080a", panel="#0e0e11", edge="#26262b", ink="#f5f5f3",
                 muted="#a7a7ad", faint="#2c2c32", accent="#ff2e3f", glow=0.40),
    "light": dict(bg="#f6f6f5", panel="#ffffff", edge="#dadadc", ink="#0d0d10",
                  muted="#4f4f56", faint="#dcdcdf", accent="#d90f24", glow=0.16),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
EASE = "cubic-bezier(0.16,1,0.3,1)"
RM = "@media (prefers-reduced-motion:reduce){*{animation:none!important}}"  # final frame only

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


# Wordmark: heavy, extended, chamfered capitals drawn as paths (no font).
# Units: cap height 160. Each entry is (width, outer path, counter paths).
LETTERS = [
    (150, "M0 0H112L150 38V78L124 100L150 160H108L86 110H38V160H0Z",
     ["M38 36H100L112 48V66L100 76H38Z"]),
    (160, "M38 0H122L160 38V122L122 160H38L0 122V38Z",
     ["M54 38H106L122 54V106L106 122H54L38 106V54Z"]),
    (190, "M0 160V0H44L95 70L146 0H190V160H152V62L95 138L38 62V160Z", []),
    (160, "M0 160V38L38 0H122L160 38V160H122V108H38V160Z",
     ["M38 54L54 38H106L122 54V72H38Z"]),
]
A_BAR = (38, 72, 84, 36)  # x, y, w, h inside the A: the red crossbar


def hero(t):
    w, h = 1200, 440
    gap, scale = 30, 1.0
    total = sum(lw for lw, _, _ in LETTERS) + gap * (len(LETTERS) - 1)
    x0, y0 = (w - total) / 2, 92
    groups, x = [], x0
    for i, (lw, outer, holes) in enumerate(LETTERS):
        d = outer + "".join(holes)
        groups.append(f'<g class="l" style="animation-delay:{0.95 + i*0.09:.2f}s">'
                      f'<path transform="translate({x:.0f} {y0})" d="{d}" fill-rule="evenodd"/></g>')
        ax = x
        x += lw + gap
    bx, by, bw, bh = A_BAR
    bar = f'<rect class="bar" x="{ax+bx:.0f}" y="{y0+by}" width="{bw}" height="{bh}"/>'
    clip = "".join(f'<path transform="translate({xx:.0f} {y0})" d="{o}{"".join(hs)}" fill-rule="evenodd"/>'
                   for xx, (lw, o, hs) in zip(
                       [x0 + sum(L[0] for L in LETTERS[:i]) + gap * i for i in range(len(LETTERS))], LETTERS))
    ty = y0 + 160 + 44
    css = f"""
.l{{fill:{t['ink']};animation:land .9s {EASE} backwards}}
.bar{{fill:{t['accent']};transform-box:fill-box;transform-origin:left;animation:punch .45s cubic-bezier(.7,0,.2,1) 1.45s backwards}}
.trk{{fill:{t['faint']};animation:fadeout .5s ease-in 1.2s forwards}}
.fill{{fill:{t['accent']};transform-box:fill-box;transform-origin:left;animation:ramp 1s cubic-bezier(.75,0,.25,1) .1s backwards,shrink .5s cubic-bezier(.7,0,.2,1) 1.2s forwards}}
.g{{animation:flash 1.6s ease-out .95s backwards}}
.sw{{animation:sweep 1.1s cubic-bezier(.6,0,.4,1) 1.9s backwards}}
.cap{{font:800 22px {SANS};fill:{t['ink']};letter-spacing:.42em;animation:up .7s {EASE} 1.6s backwards}}
.sub{{font:600 14px {SANS};fill:{t['muted']};letter-spacing:.5em;animation:up .7s {EASE} 1.75s backwards}}
@keyframes land{{from{{opacity:0;transform:translateY(26px) scale(1.02);filter:blur(10px)}}to{{opacity:1;transform:none;filter:blur(0)}}}}
@keyframes punch{{from{{transform:scaleX(0)}}}}
@keyframes ramp{{from{{transform:scaleX(0)}}}}
@keyframes shrink{{to{{transform:scaleX(0);opacity:0}}}}
@keyframes fadeout{{to{{opacity:0}}}}
@keyframes flash{{0%{{opacity:0}}15%{{opacity:1}}100%{{opacity:.55}}}}
@keyframes sweep{{from{{transform:translateX(-400px)}}to{{transform:translateX(1500px)}}}}
@keyframes up{{from{{opacity:0;transform:translateY(10px)}}}}
@media (prefers-reduced-motion:reduce){{.trk,.fill{{display:none}}.sw{{display:none}}}}
"""
    body = f"""<defs>
<radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{t['accent']}" stop-opacity="{t['glow']}"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></radialGradient>
<linearGradient id="band" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".85"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="word">{clip}</clipPath>
</defs>
<rect width="{w}" height="{h}" rx="18" fill="{t['bg']}"/>
<ellipse class="g" cx="{w/2}" cy="{y0+80}" rx="520" ry="200" fill="url(#glow)"/>
<rect class="trk" x="{x0:.0f}" y="{y0+78}" width="{total}" height="4"/>
<rect class="fill" x="{x0:.0f}" y="{y0+78}" width="{total}" height="4"/>
{''.join(groups)}
{bar}
<g clip-path="url(#word)"><rect class="sw" x="0" y="{y0-10}" width="180" height="180" fill="url(#band)" transform="skewX(-20)" opacity="{0.55 if t['ink'] != '#0d0d10' else 0.0}"/></g>
<text class="cap" x="{w/2 + 9}" y="{ty+28}" text-anchor="middle">AGENT-LED GAME DEVELOPMENT STUDIO</text>
<text class="sub" x="{w/2 + 7}" y="{ty+62}" text-anchor="middle">TEXAS</text>
"""
    return svg(w, h, "ROMA, agent-led game development studio, Texas", css, body)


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
.q{{fill:{t['ink']};animation:tick 4.2s ease-in-out infinite}}
.a{{fill:{t['accent']}}}
.o{{fill:none;stroke:{t['faint']};stroke-width:2}}
@keyframes tick{{0%,78%{{opacity:1}}84%{{opacity:.12}}100%{{opacity:1}}}}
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
.l{{fill:{t['ink']};transform-box:fill-box;transform-origin:left;animation:type 4s ease-in-out infinite}}
.a{{fill:{t['accent']}}}
@keyframes type{{0%,72%{{transform:scaleX(1)}}80%{{transform:scaleX(0)}}100%{{transform:scaleX(1)}}}}
"""


def motif_about(t):
    rings = "".join(f'<rect class="r" x="440" y="80" width="80" height="80" rx="6" style="animation-delay:{i*1.0:.1f}s"/>'
                    for i in range(3))
    return (rings + f'<rect x="466" y="106" width="28" height="28" rx="3" fill="{t["accent"]}"/>'), f"""
.r{{fill:none;stroke:{t['ink']};stroke-width:3;transform-box:fill-box;transform-origin:center;opacity:0;animation:ping 3s ease-out infinite}}
@keyframes ping{{0%{{transform:scale(.4);opacity:0}}20%{{opacity:.9}}100%{{transform:scale(1.6);opacity:0}}}}
"""


CARDS = [
    ("sourcecontrol", "SourceControl", ["Version control built for AI agents.", "Private files stay encrypted."], "SOURCE-AVAILABLE", motif_sourcecontrol),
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
