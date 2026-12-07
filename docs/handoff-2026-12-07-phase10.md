# Handoff 2026-12-07: addon visual overhaul, after phase 10

Read first: `CLAUDE.md`, `addon/ARCHITECTURE.md`, `addon/HARDENING.md`, `docs/reviews/2026-12-addon-visual.md` (design bible, phase table 12.2)
and `docs/reviews/2026-12-addon-visual-progress.md` (what each phase did, deviations, open points).

## State
- Phases 1 to 9 and the size job are done and confirmed in game. Phase 10 (motion, interface sounds, new logo and minimap dot, new-install arrow default, README and addons page) is built, pushed and copied to the game folder; open tests 5.151 to 5.155 (5.155 needs a FULL client restart: logo files changed). Still open from before: 5.144 (fresh account file) and 5.107 (Elemental Focus).
- Addon is unreleased after 0.93.0: no version change, no tag. The release prompt from Claude Desktop asks to prepare version, changelog and news; the owner said earlier "no release or version change unless I ask", so ask first.
- Tests 34458 passed, luacheck 0 warnings (`addon/tests/run_luacheck.py <luacheck-1.2.0/src> <dir with argparse.lua>`), layout 0 findings at 0.64 / 1.0 / 1.5 for Priest, Shaman, Hunter.

## Next
- Owner: in-game results of 5.151 to 5.155 and the final screenshots (every window, Codex and Classic) into `addon/art/screenshots/`.
- Then the release: version in the TOC and `Home` version line, addon CHANGELOG, tag `r2f-vX.Y.Z` after CI is green on that exact commit (see `docs/maintainers.md`).
- BACKLOG: first-login welcome unproven; learn-later spell icons (needs spell ids).

## How we work (reminders)
- Every phase: tests (`python build.py`, `python addon/tests/run_tests.py`, `check_release_tree.py`, `run_luacheck.py <luacheck/src> <argparse/src>`,
  `layout_preview.py --check` and `--class SHAMAN`), docs (CHANGELOGs, BACKLOG, news.json, progress file, `addon/dev/TESTING.md` then
  `cd addon/dev && python ../../tools/testing_html.py`), commit in steps, push to main, copy `addon/RoadToForever/.` into the game's
  AddOns folder (game closed if files were added or removed, otherwise `/reload`), then summary + screenshot list + reviewer block.
- Rules: hooks only, no game-state writes in combat, never move saved HUD positions, no hand-edits of generated files, text in
  Locale.lua, colours and fonts via Theme roles, two skins only, no Blizzard art, nothing from `archive/`.
- Many files are CRLF: patch with scripts that normalise and restore line endings.
- Owner tests in game and sends screenshots to `addon/art/screenshots/`; answers come as "5.xxx confirmed / not working: ...".
