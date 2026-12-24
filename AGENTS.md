# .github

ROMAGroup's organization settings, and the public page shown on
https://github.com/ROMAGroup. Anything on `main` in `profile/` is what every
visitor sees.

How ROMA works: read
https://github.com/ROMAGroup/DevelopmentHandbook/blob/main/AGENTS.md first. It is
enough to start, and says when to open more. This file adds to it.
Only this file holds agent instructions here; `CLAUDE.md` and `GEMINI.md`
import it.

## Build and test
```sh
python3 tools/make_assets.py   # writes profile/README.md and the SVGs
python3 tools/check.py         # CI runs this and the handbook's repo-standard check
```
After an SVG changes, run `tools/make_pngs.mjs` too; its header says how.

## Repo-specific rules
- Edit `tools/make_assets.py`, never `profile/README.md` or an SVG. Reason:
  `tools/check.py` fails unless they are exactly what the script writes.
- The page is meant for people outside the studio, so new words on it need the
  studio lead's yes. Reason: the handbook's rule on publishing.
- `tools/check.py` can't see whether a PNG is older than its SVG. Look at the
  page at phone and computer width, light and dark, before calling a visual
  change done.
