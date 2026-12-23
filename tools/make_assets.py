#!/usr/bin/env python3
"""Writes the org profile: profile/README.md and its animated SVGs
(profile/assets/*.svg). make_pngs.mjs then writes a still PNG of each SVG.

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
                 muted="#a7a7ad", faint="#2c2c32", accent="#ff2e3f", glow=0.40, mote="#ffffff"),
    "light": dict(bg="#f6f6f5", panel="#ffffff", edge="#dadadc", ink="#0d0d10",
                  muted="#4f4f56", faint="#dcdcdf", accent="#d90f24", glow=0.16, mote="#8a8a92"),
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


# Wordmark: heavy geometric capitals drawn as paths (no font), cut by a red
# blade between O and M. Units: cap height 100. (width, path)
GLYPHS2 = {
    "R": (96, "M0 0H60A33 33 0 0 1 60 66H62L96 100H64L32 66H26V100H0Z"
              "M26 24H60A9 9 0 0 1 60 42H26Z"),
    "O": (100, "M50 0A50 50 0 1 1 49.99 0ZM50 26A24 24 0 1 0 50.01 26Z"),
    "M": (120, "M0 100V0H28L60 50L92 0H120V100H94V44L68 84H52L26 44V100Z"),
    "A": (104, "M0 100L38 0H66L104 100H76L69 80H35L28 100ZM42 58H62L52 30Z"),
}

OM_GAP = 44  # wider gap where the blade cuts


def motes(t, w, h, n=46, seed=7):
    """Light motes that drift up behind the wordmark and never stop, so the
    hero keeps moving after its reveal. Each loops on its own period with a
    negative delay, so the field is already full when it fades in. Mostly
    soft points in the ink colour, a few red embers near the blade."""
    rnd = random.Random(seed)
    out = []
    for i in range(n):
        red = i % 4 == 0
        x = rnd.uniform(40, w - 40) if not red else rnd.gauss(w / 2, 150)
        y = rnd.uniform(h * 0.25, h - 20)
        r = rnd.choice([1.1, 1.4, 1.8, 2.4, 3.2])
        dur = rnd.uniform(9, 17)
        kind = rnd.randrange(3)
        op = rnd.uniform(0.35, 0.8) if r < 2 else rnd.uniform(0.2, 0.45)
        fill = "url(#me)" if red else "url(#mi)"
        out.append(f'<circle class="m m{kind}" cx="{x:.0f}" cy="{y:.0f}" r="{r * 2.2:.1f}" fill="{fill}" '
                   f'fill-opacity="{op:.2f}" style="animation-duration:{dur:.1f}s;animation-delay:-{rnd.uniform(0, dur):.1f}s"/>')
    return "".join(out)


def hero(t):
    w, h = 1200, 440
    k, gap = 1.62, 20             # scale and letter gap (units)
    widths = [GLYPHS2[c][0] for c in "ROMA"]
    total = (sum(widths) + gap * 2 + OM_GAP) * k
    x0, y0 = (w - total) / 2, 96
    xs, x = [], x0
    for i, wd in enumerate(widths):
        xs.append(x)
        x += (wd + (OM_GAP if i == 1 else gap)) * k
    letters = "".join(f'<path transform="translate({xx:.1f} {y0}) scale({k})" d="{GLYPHS2[c][1]}" fill-rule="evenodd"/>'
                      for xx, c in zip(xs, "ROMA"))
    # The blade: a slanted band in the O|M gap, longer than the letters.
    gx = xs[2] - OM_GAP * k / 2   # centre of the O|M gap
    top, bot = y0 - 38, y0 + 100 * k + 24
    lean, bw, cut = 30, 20, 7     # horizontal lean, blade width, clear space
    tx, bx = gx + lean, gx - lean
    blade = f"M{tx - bw/2:.1f} {top}H{tx + bw/2:.1f}L{bx + bw/2:.1f} {bot}H{bx - bw/2:.1f}Z"
    lclip = f"M0 0H{tx - bw/2 - cut:.1f}L{bx - bw/2 - cut:.1f} {h}H0Z"
    rclip = f"M{tx + bw/2 + cut:.1f} 0H{w}V{h}H{bx + bw/2 + cut:.1f}Z"
    flash_op = 0.18 if t["ink"].lower() > "#8" else 0.0
    ty = y0 + 100 * k + 62
    css = f"""
.word{{fill:{t['ink']}}}
.lh{{animation:inl .9s {EASE} .62s backwards}}
.rh{{animation:inr .9s {EASE} .62s backwards}}
.shake{{animation:shake .32s linear .6s}}
.blade{{fill:{t['accent']};transform-box:fill-box;transform-origin:top;animation:strike .55s cubic-bezier(.9,0,.6,1) .08s backwards}}
.g{{transform-box:fill-box;transform-origin:center;animation:charge 1.6s cubic-bezier(.7,0,.3,1) backwards,breathe 7s ease-in-out 1.6s infinite}}
.ml{{animation:fade 2.4s ease-out 1.2s backwards}}
.m{{animation:m0 12s linear infinite}}
.m1{{animation-name:m1}}
.m2{{animation-name:m2}}
.fl{{fill:{t['accent']};opacity:0;animation:flash .5s ease-out .6s}}
.wh{{fill:#fff;opacity:0;animation:flash2 .35s ease-out .6s}}
.sw{{animation:sweep 1s cubic-bezier(.6,0,.4,1) 1.5s backwards}}
.cap{{font:800 21px {SANS};fill:{t['ink']};letter-spacing:.42em;animation:track 1s {EASE} 1.05s backwards}}
.sub{{font:600 14px {SANS};fill:{t['muted']};letter-spacing:.5em;animation:fade .8s ease-out 1.35s backwards}}
@keyframes strike{{from{{transform:scaleY(0)}}}}
@keyframes inl{{from{{transform:translateX(-90px);opacity:0;filter:blur(14px)}}}}
@keyframes inr{{from{{transform:translateX(90px);opacity:0;filter:blur(14px)}}}}
@keyframes shake{{0%,100%{{transform:none}}20%{{transform:translate(-5px,3px)}}40%{{transform:translate(4px,-3px)}}60%{{transform:translate(-3px,2px)}}80%{{transform:translate(2px,-1px)}}}}
@keyframes charge{{0%{{opacity:0;transform:scale(.4)}}40%{{opacity:.35;transform:scale(.7)}}45%{{opacity:1;transform:scale(1.15)}}100%{{opacity:.6;transform:none}}}}
@keyframes flash{{0%{{opacity:.22}}100%{{opacity:0}}}}
@keyframes flash2{{0%{{opacity:{flash_op}}}100%{{opacity:0}}}}
@keyframes sweep{{from{{transform:translateX(-300px)}}to{{transform:translateX(1500px)}}}}
@keyframes track{{from{{opacity:0;letter-spacing:1.1em}}}}
@keyframes fade{{from{{opacity:0}}}}
@keyframes breathe{{0%,100%{{opacity:.6;transform:none}}50%{{opacity:.85;transform:scale(1.04)}}}}
@keyframes m0{{0%{{transform:translate(0,0);opacity:0}}20%,75%{{opacity:1}}100%{{transform:translate(18px,-140px);opacity:0}}}}
@keyframes m1{{0%{{transform:translate(0,0);opacity:0}}25%,70%{{opacity:1}}50%{{transform:translate(-14px,-80px)}}100%{{transform:translate(6px,-170px);opacity:0}}}}
@keyframes m2{{0%{{transform:translate(0,0);opacity:0}}30%,80%{{opacity:1}}100%{{transform:translate(-22px,-110px);opacity:0}}}}
"""
    body = f"""<defs>
<radialGradient id="glow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="{t['accent']}" stop-opacity="{t['glow']}"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></radialGradient>
<linearGradient id="band" x1="0" x2="1"><stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset=".5" stop-color="#fff" stop-opacity=".7"/><stop offset="1" stop-color="#fff" stop-opacity="0"/></linearGradient>
<clipPath id="lc"><path d="{lclip}"/></clipPath>
<clipPath id="rc"><path d="{rclip}"/></clipPath>
<clipPath id="wc">{letters}</clipPath>
<radialGradient id="mi"><stop offset="0" stop-color="{t['mote']}"/><stop offset=".35" stop-color="{t['mote']}" stop-opacity=".55"/><stop offset="1" stop-color="{t['mote']}" stop-opacity="0"/></radialGradient>
<radialGradient id="me"><stop offset="0" stop-color="{t['accent']}"/><stop offset=".35" stop-color="{t['accent']}" stop-opacity=".6"/><stop offset="1" stop-color="{t['accent']}" stop-opacity="0"/></radialGradient>
</defs>
<rect width="{w}" height="{h}" rx="18" fill="{t['bg']}"/>
<ellipse class="g" cx="{gx:.0f}" cy="{y0+81}" rx="540" ry="210" fill="url(#glow)"/>
<g class="ml">{motes(t, w, h)}</g>
<g class="shake">
<g class="word" clip-path="url(#lc)"><g class="lh">{letters}</g></g>
<g class="word" clip-path="url(#rc)"><g class="rh">{letters}</g></g>
<path class="blade" d="{blade}"/>
<g clip-path="url(#wc)"><rect class="sw" x="0" y="{y0-20}" width="160" height="{100*k+40:.0f}" fill="url(#band)" transform="skewX(-17)" opacity="{0.5 if flash_op else 0}"/></g>
</g>
<rect class="fl" width="{w}" height="{h}" rx="18"/>
<rect class="wh" width="{w}" height="{h}" rx="18"/>
<text class="cap" x="{w/2 + 9}" y="{ty}" text-anchor="middle">AGENT-LED GAME DEVELOPMENT STUDIO</text>
<text class="sub" x="{w/2 + 7}" y="{ty+34}" text-anchor="middle">TEXAS</text>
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


# The page: per picture, the repo it opens, the name in the text link (the
# hero has none), its width and what it says to someone who can't see it.
PAGE = [
    ("hero", "About", "", "100%", "ROMA, agent-led game development studio, Texas"),
    ("card-sourcecontrol", "SourceControl", "SourceControl", "49%", "SourceControl: version control built for AI agents; private files stay encrypted. Source-available."),
    ("card-driftlight", "Driftlight", "Driftlight", "49%", "Driftlight: fast 2D fighter on an arena you dig and build mid-fight. Source-available."),
    ("card-dashboard", "Dashboard", "Dashboard", "49%", "Dashboard: the studio app. Open source, Apache-2.0."),
    ("card-agentevals", "AgentEvals", "AgentEvals", "49%", "AgentEvals: benchmarks AI agents on studio work. Open source, BSD-2."),
    ("card-handbook", "DevelopmentHandbook", "Handbook", "49%", "Handbook: how every ROMA repo is built. Open source, BSD-2."),
    ("card-about", "About", "About", "49%", "About: what ROMA is, its priorities and decisions. Open source, BSD-2."),
]
ORG = "https://github.com/ROMAGroup/"
# Full addresses: the GitHub app doesn't seem to find relative ones here.
RAW = "https://raw.githubusercontent.com/ROMAGroup/.github/main/profile/assets/"


def picture(slug, repo, width, alt):
    """A mouse means a computer: it gets the animated SVG at any window size.
    Phones and tablets get the PNG, because the app may not draw SVGs. The
    SVGs come first: for people who fix GitHub's theme, GitHub drops the
    pointer test and the first match wins."""
    u = RAW + slug
    return (f'<a href="{ORG}{repo}"><picture>'
            f'<source media="(prefers-color-scheme: dark) and (pointer: fine)" srcset="{u}-dark.svg">'
            f'<source media="(prefers-color-scheme: light) and (pointer: fine)" srcset="{u}-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="{u}-dark.png">'
            f'<img src="{u}-light.png" width="{width}" alt="{alt}"></picture></a>')


def page():
    hero_, *cards = [picture(slug, repo, width, alt) for slug, repo, _, width, alt in PAGE]
    # Text shows even where no picture does.
    links = " ·\n".join(f'<a href="{ORG}{repo}">{name}</a>' for _, repo, name, _, _ in PAGE if name)
    return (f'<p align="center">\n{hero_}\n</p>\n\n<p align="center">\n' + "\n".join(cards)
            + f'\n</p>\n\n<p align="center"><sub>\n{links}\n</sub></p>\n')


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT.parent / "README.md").write_text(page(), encoding="utf-8")
    for theme, t in THEMES.items():
        (OUT / f"hero-{theme}.svg").write_text(hero(t), encoding="utf-8")
        for slug, name, lines, tag, motif in CARDS:
            (OUT / f"card-{slug}-{theme}.svg").write_text(card(t, name, lines, tag, motif), encoding="utf-8")
    for p in sorted(OUT.glob("*.svg")):
        print(f"{p.name}: {p.stat().st_size} bytes")


if __name__ == "__main__":
    main()
