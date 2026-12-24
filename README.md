# .github

ROMAGroup's organization settings. `profile/README.md` is the page shown on
https://github.com/ROMAGroup.

`python3 tools/make_assets.py` (standard library only) writes that page and its
animated pictures in `profile/assets/`, a hero and one linked card per repo.
Edit the script, not the page or the SVGs. Each SVG is self-contained (CSS
animation, system fonts, no scripts or external files) because GitHub shows
README images through `<img>`, and it has a reduced-motion path.

Phones and tablets get a still PNG of each picture instead, and the page ends
with plain text links, which show even where no picture does. After an SVG
changes, run `tools/make_pngs.mjs` too (its header says how). The picture
addresses name `main`, so a branch shows `main`'s pictures.

Check: `python3 tools/check.py`, which CI runs.

Every change is a pull request with a recorded review that passed, as in every
ROMA repo:
[review-before-merge.md](https://github.com/ROMAGroup/DevelopmentHandbook/blob/main/standards/review-before-merge.md).

BSD 2-Clause, like [About](https://github.com/ROMAGroup/About): see [LICENSE](LICENSE).
