#!/usr/bin/env python3
"""Checks the org profile page. Run from anywhere: python3 tools/check.py

profile/README.md and the SVGs must be exactly what make_assets.py writes, and
each SVG must have a whole PNG, 1200 pixels wide. What the script writes must
name each picture once by its full address, keep SVGs to devices with a mouse,
and have a text link per repo. It can't see whether a PNG is older than its SVG
or whether a linked repo exists. Standard library only.
"""
import contextlib
import io
import re
import sys
import tempfile
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))
import make_assets  # noqa: E402

RAW = "https://raw.githubusercontent.com/ROMAGroup/.github/main/profile/"
PROFILE = Path(__file__).resolve().parent.parent / "profile"


def whole_png(path):
    data = path.read_bytes() if path.is_file() else b""
    return (data.startswith(b"\x89PNG\r\n\x1a\n") and data.endswith(b"IEND\xaeB`\x82")
            and int.from_bytes(data[16:20], "big") == 1200)


def errors():
    with tempfile.TemporaryDirectory() as tmp, contextlib.redirect_stdout(io.StringIO()):
        make_assets.OUT = Path(tmp) / "assets"
        make_assets.main()
        want = {p.relative_to(tmp).as_posix(): p.read_bytes() for p in Path(tmp).rglob("*") if p.is_file()}
    pngs = {n.replace(".svg", ".png") for n in want if n.endswith(".svg")}
    have = {p.relative_to(PROFILE).as_posix() for p in PROFILE.rglob("*") if p.is_file()}
    out = [f"{n}: not what make_assets.py writes" for n in sorted(want)
           if n not in have or (PROFILE / n).read_bytes() != want[n]]
    out += [f"{n}: missing, or not a whole PNG 1200 pixels wide" for n in sorted(pngs) if not whole_png(PROFILE / n)]
    out += [f"{n}: nothing here uses it" for n in sorted(have - want.keys() - pngs)]
    page = want["README.md"].decode()
    if sorted(re.findall(r'src(?:set)?="([^"]+)"', page)) != sorted(RAW + n for n in want.keys() - {"README.md"} | pngs):
        out.append("README.md: the pictures aren't each named once by full address")
    if set(re.findall(r'href="([^"]+)"><pic', page)) != set(re.findall(r'href="([^"]+)">[^<]', page)):
        out.append("README.md: a picture has no text link")
    if page.count(" and (pointer: fine)") != page.count(".svg"):
        out.append("README.md: an SVG without the mouse test")
    return out


if __name__ == "__main__":
    found = errors()
    print("\n".join(found) or "profile page: ok")
    sys.exit(bool(found))
