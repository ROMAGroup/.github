#!/usr/bin/env python3
"""Checks the org profile page. Run from anywhere: python3 tools/check.py

- the SVGs are what tools/make_assets.py writes,
- each SVG has a PNG, 1200 pixels wide,
- every picture in profile/README.md has the four full addresses, in the order
  README.md explains, and each names a file in this checkout,
- the page ends with a text link for every repo that has a picture.
It can't see whether a PNG is older than its SVG. Standard library only.
"""
import re
import struct
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_assets  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "profile" / "assets"
BASE = "https://raw.githubusercontent.com/ROMAGroup/.github/main/profile/assets/"
WIDE = " and (min-width: 700px)"


def picture(slug):
    return (f'<picture><source media="(prefers-color-scheme: dark){WIDE}" srcset="{BASE}{slug}-dark.svg">'
            f'<source media="(prefers-color-scheme: light){WIDE}" srcset="{BASE}{slug}-light.svg">'
            f'<source media="(prefers-color-scheme: dark)" srcset="{BASE}{slug}-dark.png">'
            f'<img src="{BASE}{slug}-light.png"')


def errors(page, assets=ASSETS):
    out = []
    with tempfile.TemporaryDirectory() as tmp:
        make_assets.OUT = Path(tmp)
        make_assets.main()
        fresh = {p.name: p.read_bytes() for p in Path(tmp).glob("*.svg")}
    there = {p.name: p.read_bytes() for p in assets.glob("*.svg")}
    out += [f"{n}: not what make_assets.py writes" for n in sorted(fresh.keys() | there.keys())
            if fresh.get(n) != there.get(n)]
    for name in sorted(there):
        png = assets / name.replace(".svg", ".png")
        head = png.read_bytes()[:24] if png.is_file() else b""
        if head[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">I", head[16:20])[0] != 1200:
            out.append(f"{png.name}: missing, or not a PNG 1200 pixels wide")
    slugs = sorted({re.sub(r"-(dark|light)\.svg$", "", n) for n in fresh})
    for slug in slugs:
        if page.count(picture(slug)) != 1:
            out.append(f"profile/README.md: {slug} isn't there once with its four addresses in order")
    if page.count("<picture") != len(slugs) or page.count("<img") != len(slugs):
        out.append("profile/README.md: a picture that make_assets.py doesn't write")
    pictured = set(re.findall(r'<a href="([^"]+)"><picture', page))
    texts = set(re.findall(r'<a href="([^"]+)">[^<]+</a>', page))
    out += [f"profile/README.md: no text link to {u}" for u in sorted(pictured - texts)]
    return out


if __name__ == "__main__":
    found = errors((ROOT / "profile" / "README.md").read_text())
    print("\n".join(found) or "profile page: ok")
    sys.exit(bool(found))
