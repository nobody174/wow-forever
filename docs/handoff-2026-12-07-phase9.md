# Handoff 2026-12-07: addon visual overhaul, after phase 9

Read first: `CLAUDE.md`, `addon/ARCHITECTURE.md`, `addon/HARDENING.md`, `docs/reviews/2026-12-addon-visual.md` (design bible, phase table 12.2)
and `docs/reviews/2026-12-addon-visual-progress.md` (what each phase did, deviations, open points).

## State
- Phases 1 to 8 and the size job are done and confirmed in game (5.144, new-install defaults, is open: needs a fresh account file). Phase 9 (dialog skin, Training list with hide, Macros tabs and 3 x 6 grid) is built, pushed to `main` and copied to the game folder; open tests 5.147 to 5.150 (`/reload` is enough). 5.107 (Clearcasting) is also open.
- Addon is unreleased after 0.93.0: no tag, no TOC change unless the owner asks. Tests 34247 passed, luacheck 0 warnings (run it with `addon/tests/run_luacheck.py <luacheck-1.2.0/src> <dir with argparse.lua>`), layout Priest 0 / Shaman 0, no accepted exceptions left.
- Screenshots: `addon/art/screenshots/` is empty; the owner sends new ones there.

## Next
- Phase 10 per review 12.2 (readability pass at 0.64 / 1.0 / 150 %, README and addon page text, final screenshots, art crossfade, logo and minimap, default HUD clamping at UI scale 1.0 (2.1)). Read the review rows, then post the plan BEFORE coding.
- BACKLOG: automatic first-login welcome on a fresh profile is unproven; learn-later spell icons (needs spell ids).

## How we work (reminders)
- Every phase: tests (`python build.py`, `python addon/tests/run_tests.py`, `check_release_tree.py`, `run_luacheck.py <luacheck/src> <argparse/src>`,
  `layout_preview.py --check` and `--class SHAMAN`), docs (CHANGELOGs, BACKLOG, news.json, progress file, `addon/dev/TESTING.md` then
  `cd addon/dev && python ../../tools/testing_html.py`), commit in steps, push to main, copy `addon/RoadToForever/.` into the game's
  AddOns folder (game closed if files were added or removed, otherwise `/reload`), then summary + screenshot list + reviewer block.
- Rules: hooks only, no game-state writes in combat, never move saved HUD positions, no hand-edits of generated files, text in
  Locale.lua, colours and fonts via Theme roles, two skins only, no Blizzard art, nothing from `archive/`.
- Many files are CRLF: patch with scripts that normalise and restore line endings.
- Owner tests in game and sends screenshots to `addon/art/screenshots/`; answers come as "5.xxx confirmed / not working: ...".
