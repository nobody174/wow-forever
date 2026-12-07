# Handoff 2026-12-07: addon visual overhaul, after phase 8

Read first: `CLAUDE.md`, `addon/ARCHITECTURE.md`, `addon/HARDENING.md`, `docs/reviews/2026-12-addon-visual.md` (design bible, phase table 12.2)
and `docs/reviews/2026-12-addon-visual-progress.md` (what each phase did, deviations, open points).

## State
- Phases 1 to 7 and the size job are done and confirmed in game. Phase 8 (HUD) is built, pushed to `main`, and mostly confirmed:
  5.142 (edit mode), 5.143 (icon style), banner and arrow text confirmed. Open: 5.145 flight timer plate (fixed to follow the text
  width in the last commit, needs a flight to confirm), 5.144 new-install defaults (only apply when there is NO saved account file;
  needs the account `RoadToForever.lua` and `.bak` moved away with the game closed), 5.107 Clearcasting (needs Elemental Focus).
- Addon is unreleased after 0.93.0: no tag, no TOC change unless the owner asks. Tests 34167 passed, luacheck 0 warnings,
  layout Priest 0 / Shaman 0 (accepted exceptions 105 / 85).
- Screenshots: `addon/art/screenshots/` was cleaned on 2026-12-07 (the 23-shot audit set is gone, in git history).

## Next
- Phase 9 and 10 per review 12.2 (not started). Read the review rows first, then post the plan (files to touch, 5 to 10 bullets,
  anything in the review found wrong) BEFORE coding. Also still listed under later work: default HUD clamping at UI scale 1.0 (2.1).
- BACKLOG: automatic first-login welcome on a fresh profile is unproven (retry + `/r2f welcome` exist).

## How we work (reminders)
- Every phase: tests (`python build.py`, `python addon/tests/run_tests.py`, `check_release_tree.py`, `run_luacheck.py <luacheck/src> <argparse/src>`,
  `layout_preview.py --check` and `--class SHAMAN`), docs (CHANGELOGs, BACKLOG, news.json, progress file, `addon/dev/TESTING.md` then
  `cd addon/dev && python ../../tools/testing_html.py`), commit in steps, push to main, copy `addon/RoadToForever/.` into the game's
  AddOns folder (game closed if files were added or removed, otherwise `/reload`), then summary + screenshot list + reviewer block.
- Rules: hooks only, no game-state writes in combat, never move saved HUD positions, no hand-edits of generated files, text in
  Locale.lua, colours and fonts via Theme roles, two skins only, no Blizzard art, nothing from `archive/`.
- Many files are CRLF: patch with scripts that normalise and restore line endings.
- Owner tests in game and sends screenshots to `addon/art/screenshots/`; answers come as "5.xxx confirmed / not working: ...".
