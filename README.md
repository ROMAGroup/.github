# .github

ROMAGroup's organization settings. `profile/README.md` is the page shown on
https://github.com/ROMAGroup.

The animated pictures (a hero and one linked card per repo) in `profile/assets/` are written by
`python3 tools/make_assets.py` (standard library only). Edit the script, not
the SVGs. Each SVG is self-contained (CSS animation, system fonts, no
scripts or external files) because GitHub shows README images through
`<img>`, and it has a reduced-motion path.

Phones get still PNGs of the same pictures, written from the SVGs by
`tools/make_pngs.mjs` (its header says how to run it): rerun it when an SVG
changes. `profile/README.md` gives every picture its full address, because the
GitHub app doesn't seem to find relative ones on an organization page (not
confirmed by GitHub), and ends with plain text links, which show
even where no picture does. `main` is in those addresses, so a branch shows
`main`'s pictures. Keep the SVG sources first in each `<picture>`: for people
who fix GitHub's theme, it drops the width test and takes the first match.

Check: `python3 tools/check.py`, which CI runs.
