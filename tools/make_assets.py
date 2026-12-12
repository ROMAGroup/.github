#!/usr/bin/env python3
"""Writes the org profile's animated SVGs (profile/assets/*.svg).

Standard library only. Run from the repo root: python3 tools/make_assets.py
Every SVG is self-contained: no scripts, no external fonts or images, CSS
animation only, and a prefers-reduced-motion path. GitHub shows them through
<img>, which allows exactly that.
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "profile" / "assets"

THEMES = {
    "dark": dict(bg="#0b0f14", edge="#1f2731", ink="#ece7dc", muted="#a3adb8",
                 accent="#ff7a3d", on_accent="#0b0f14", line="#3a4552"),
    "light": dict(bg="#f6f3ec", edge="#e2dccf", ink="#14181d", muted="#4b5560",
                  accent="#c2410c", on_accent="#ffffff", line="#b9b2a4"),
}

SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI','Noto Sans',Helvetica,Arial,sans-serif"
EASE = "cubic-bezier(0.16,1,0.3,1)"

# 5x7 block letters, drawn for this wordmark.
GLYPHS = {
    "R": ["11110", "10001", "10001", "11110", "10100", "10010", "10001"],
    "O": ["01110", "10001", "10001", "10001", "10001", "10001", "01110"],
    "M": ["10001", "11011", "10101", "10101", "10001", "10001", "10001"],
    "A": ["01110", "10001", "10001", "11111", "10001", "10001", "10001"],
}


def banner(t):
    w, h = 1200, 340
    tile, cell = 20, 24
    x0, y0 = 72, 56
    rects = []
    col_base = 0
    for letter in "ROMA":
        rows = GLYPHS[letter]
        for r, row in enumerate(rows):
            for c, bit in enumerate(row):
                if bit != "1":
                    continue
                col = col_base + c
                x = x0 + col * cell
                y = y0 + r * cell
                # Tiles land column by column, bottom row first, like blocks placed.
                drop = 0.15 + col * 0.045 + (6 - r) * 0.025
                glint = 2.4 + col * 0.06
                rects.append(
                    f'<rect class="t" x="{x}" y="{y}" width="{tile}" height="{tile}" rx="3" '
                    f'style="animation-delay:{drop:.3f}s,{glint:.2f}s"/>'
                )
        col_base += 7  # 5 columns of glyph + 2 of space
    word_w = (col_base - 2) * cell - (cell - tile)
    # A block cursor after the wordmark, placed last, then blinking.
    cx = x0 + word_w + 28
    cy = y0 + 6 * cell
    css = f"""
.t{{fill:{t['ink']};animation:drop .7s {EASE} backwards,glint 9s linear infinite}}
.c{{fill:{t['accent']};animation:place .5s {EASE} 1.55s backwards,blink 1.1s steps(1) 2.1s infinite}}
.tag{{font:600 30px {SANS};fill:{t['ink']}}}
.sub{{font:400 20px {SANS};fill:{t['muted']}}}
.f{{animation:fade .8s ease-out 1.2s backwards}}
@keyframes drop{{from{{transform:translateY(-36px);opacity:0}}to{{transform:none;opacity:1}}}}
@keyframes place{{from{{transform:translateY(-36px);opacity:0}}}}
@keyframes glint{{0%,6%,100%{{fill:{t['ink']}}}3%{{fill:{t['accent']}}}}}
@keyframes blink{{50%{{opacity:0}}}}
@keyframes fade{{from{{opacity:0;transform:translateY(8px)}}}}
@media (prefers-reduced-motion:reduce){{.t,.c,.f{{animation:none}}}}
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">ROMA: an agent-led game development studio building its own game development system, then the games</title>
<style>{css}</style>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t['bg']}" stroke="{t['edge']}"/>
<g>{''.join(rects)}</g>
<rect class="c" x="{cx}" y="{cy}" width="{tile}" height="{tile}" rx="3"/>
<g class="f">
<text class="tag" x="{x0}" y="{y0 + 7*cell + 62}">We build our own game development system, then our games.</text>
<text class="sub" x="{x0}" y="{y0 + 7*cell + 96}">An agent-led game development studio in Texas · our own version control, studio app and agent evals</text>
</g>
</svg>
"""


def system(t):
    w, h = 1200, 400
    left, right = 196, 1128
    gap = 24
    # Games row: Driftlight first, then outlines of bigger games to come.
    base = 176
    sizes = [(140, 80), (170, 96), (230, 118), (344, 140)]
    total = sum(s[0] for s in sizes) + gap * (len(sizes) - 1)
    x = right - total
    games = []
    stems_up = []
    for i, (gw, gh) in enumerate(sizes):
        y = base - gh
        if i == 0:
            games.append(
                f'<rect x="{x}" y="{y}" width="{gw}" height="{gh}" rx="10" fill="{t["accent"]}"/>'
                f'<text class="gn" x="{x+16}" y="{y+34}">Driftlight</text>'
                f'<text class="gs" x="{x+16}" y="{y+58}">practice game</text>'
            )
        else:
            delay = 0.4 * i
            games.append(
                f'<rect class="fut" x="{x+1}" y="{y+1}" width="{gw-2}" height="{gh-2}" rx="10" '
                f'style="animation-delay:0s,{delay:.1f}s"/>'
            )
        stems_up.append(x + gw // 2)
        x += gw + gap
    lx = right - sizes[-1][0] + 20
    games.append(f'<text class="lab" x="{lx}" y="{base - sizes[-1][1] + 34}">next: games of every size,</text>'
                 f'<text class="lab" x="{lx}" y="{base - sizes[-1][1] + 58}">up to the largest</text>')

    # System row.
    names = [("SourceControl", "version control for agents"),
             ("Dashboard", "the studio in one view"),
             ("AgentEvals", "measures our AI agents"),
             ("Handbook", "how we build")]
    bw = (right - left - gap * 3) // 4
    by, bh = 268, 92
    boxes = []
    stems_down = []
    for i, (n, s) in enumerate(names):
        bx = left + i * (bw + gap)
        boxes.append(
            f'<rect x="{bx+0.5}" y="{by+0.5}" width="{bw-1}" height="{bh-1}" rx="10" fill="{t["bg"]}" stroke="{t["line"]}"/>'
            f'<text class="bn" x="{bx+18}" y="{by+40}">{n}</text>'
            f'<text class="bs" x="{bx+18}" y="{by+66}">{s}</text>'
        )
        stems_down.append(bx + bw // 2)
    bus = 222
    xs = stems_down + stems_up
    lines = [f'<path class="bus" d="M{min(xs)} {bus}H{max(xs)}"/>']
    for sx in stems_down:
        lines.append(f'<path class="stem" d="M{sx} {by}V{bus}"/>')
    for sx in stems_up:
        lines.append(f'<path class="stem" d="M{sx} {bus}V{base}"/>')
    pulses = []
    for i, sx in enumerate(stems_down):
        pulses.append(f'<rect class="p" x="{sx-4}" y="{by-8}" width="8" height="8" rx="1.5" style="animation-delay:{i*0.55:.2f}s"/>')
    css = f"""
.gn{{font:700 21px {SANS};fill:{t['on_accent']}}}
.gs{{font:400 15px {SANS};fill:{t['on_accent']}}}
.bn{{font:700 21px {SANS};fill:{t['ink']}}}
.bs{{font:400 15px {SANS};fill:{t['muted']}}}
.row{{font:600 14px {SANS};fill:{t['muted']};letter-spacing:.12em}}
.lab{{font:400 17px {SANS};fill:{t['muted']}}}
.fut{{fill:none;stroke:{t['line']};stroke-width:2;stroke-dasharray:8 8;animation:march 2.4s linear infinite,breathe 4.8s ease-in-out infinite}}
.bus{{fill:none;stroke:{t['line']};stroke-width:2;stroke-dasharray:4 10;animation:march 1.6s linear infinite}}
.stem{{fill:none;stroke:{t['line']};stroke-width:2}}
.p{{fill:{t['accent']};animation:rise 2.2s {EASE} infinite backwards}}
@keyframes march{{to{{stroke-dashoffset:-16}}}}
@keyframes breathe{{0%,100%{{stroke-opacity:.55}}50%{{stroke-opacity:1}}}}
@keyframes rise{{0%{{transform:translateY(0);opacity:0}}15%{{opacity:1}}70%{{opacity:1}}100%{{transform:translateY(-{by-bus-4}px);opacity:0}}}}
@media (prefers-reduced-motion:reduce){{.fut,.bus,.p{{animation:none}}.p{{opacity:0}}}}
"""
    return f"""<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img" aria-labelledby="title">
<title id="title">The ROMA system (SourceControl, Dashboard, AgentEvals, Handbook) feeds the games: Driftlight first, then games of every size</title>
<style>{css}</style>
<rect x="0.5" y="0.5" width="{w-1}" height="{h-1}" rx="16" fill="{t['bg']}" stroke="{t['edge']}"/>
<text class="row" x="40" y="{base-10}">GAMES</text>
<text class="row" x="40" y="{by+52}">SYSTEM</text>
{''.join(lines)}
{''.join(pulses)}
{''.join(games)}
{''.join(boxes)}
</svg>
"""


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    for name, t in THEMES.items():
        (OUT / f"banner-{name}.svg").write_text(banner(t))
        (OUT / f"system-{name}.svg").write_text(system(t))
    for p in sorted(OUT.glob("*.svg")):
        print(f"{p.name}: {p.stat().st_size} bytes")


if __name__ == "__main__":
    main()
