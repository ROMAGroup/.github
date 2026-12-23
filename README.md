# .github

ROMAGroup's organization settings. `profile/README.md` is the page shown on
https://github.com/ROMAGroup.

The animated pictures (a hero and one linked card per repo) in `profile/assets/` are written by
`python3 tools/make_assets.py` (standard library only). Edit the script, not
the SVGs. Each SVG is self-contained (CSS animation, system fonts, no
scripts or external files) because GitHub shows README images through
`<img>`, and it has a reduced-motion path.

Every change is a pull request with a recorded review that passed, as in every
ROMA repo:
[review-before-merge.md](https://github.com/ROMAGroup/DevelopmentHandbook/blob/main/standards/review-before-merge.md).
