# Addon visual overhaul: progress

Plan: [2026-12-addon-visual.md](2026-12-addon-visual.md), section 12.2. One phase per session.

| # | Phase | State |
|---|---|---|
| 1 | Repair | **waiting for in-game test** (2026-12-04; only 5.112 left) |
| 2 to 10 | | not started |

## Rule for every later phase
Run `python addon/tools/layout_preview.py --check` (see [ARCHITECTURE.md](../../addon/ARCHITECTURE.md)) and attach the PNGs
of the pages the phase touched. The CI step is allowed to fail for now; **it becomes blocking once phase 4 (Shell) is done**
(remove `continue-on-error` in `.github/workflows/ci.yml`).

## Layout preview tool (2026-12-04, not a phase)
Test tool only; no addon code changed. Proof: on the commit before phase 1's fix (`bf7dd1d`) it reports the Talents page
sticking out of the window by 20 at the bottom, and the Tweaks scroll view by 61 at the right.

Open findings on the current addon (default run: Priest, Classic and Azeroth, UI scale 1.0; not fixed here):

| Page | Look | Finding | Where |
|---|---|---|---|
| Home | both | "Train now" and "Next" lines are cut after 2 lines (4 to 7 needed; level 40 with nothing trained) | `UI/Home.lua` |
| Home | Azeroth | "Theme: Azeroth Reforged" is wider than its button | `UI/Settings.lua` |
| Setup | Azeroth | "Apply my general settings" is wider than its button | `UI/SetupTab.lua` |
| Talents | Azeroth | "Save loadout" is wider than its button | `UI/TalentPanel.lua` |
| Copy dialog | Azeroth | the hint line is 1 wider than the dialog on each side (estimate, may be fine) | `UI/Widgets.lua` |
| Tweaks, Class icons (Shaman) | both | "Remind me when my weapon has no imbue" (4 to 24) and, in Azeroth, "Warn at 5 stacks of Maelstrom Weapon" stick out of the scroll area | `UI/Reminders.lua` |

Also seen: at UI scale 1.5 the screen is 512 units high and the 664 window cannot fit (the check only judges 1.0; phase 4's
scale clamp covers it). Two accepted exceptions are in `layout_budget.json` (Azeroth's hanging banner, the transparent margin
of the game's slot art on Training).

## Phase 1: Repair

### Done
- Talents page: 600 high (was 630, ending 20 below the 664 window); its contents moved up 24.
- Tweaks: own page area 650 x 600; scroll view 612 x 452 inside it (was 660 wide on a page placed at x 215, so the bar fell outside); the bar hides on pages that fit; Alerts text options in a second column.
- Countdown removed: Home cards, strings, per-second update, countdown-only helpers in `Deco.lua` / `DecoToy.lua`, tests. Classic's right column and Azeroth's left column moved up.
- Empty "Next talent point" heading fixed.
- Talent read: grey "Reading your talents..." during up to 8 retries one second apart, red after the last; a talent event or reopening the tab starts over.
- Leftovers (0.3): footer and Home descriptions, `media/upgrade.tga` and its export step, `bizBack`, the `bis` tab key, "BiZNav" in text and comments, the stale `/r2f plan` help line. `/bizway` kept.

### Deviations and corrections to the review
- 7.3 asks for a retry on `TRAIT_CONFIG_UPDATED` and a timed retry: both already existed. The faults were the immediate red line and that used-up retries never restarted.
- The `/r2f plan` help line for a removed tab was not listed in 0.3.
- Alerts' second column is a small layout change, made so the page no longer clips.

### Open points
- Class icons can still be taller than the view (depends on class and open groups). It scrolls; the real layout is phase 7.
- The screenshot of the red talent line showed a full board; whether this client ever gives the data is for test 5.112.
- Scribe, Ember, Frost, Obsidian and Gnomish have an empty area on Home where the countdown was (removed in phase 2). Their countdown art is still in `media/` until then.
- Leftover not touched: `Deco.TabPanel`'s comment history; the function is in use.
- Section 3/6 of the review counts 13 font files; there are 12.

### In-game result (2026-12-04)
- 5.109, 5.110, 5.111 confirmed (Classic).
- 5.112: the grey line works, then red stayed on a Priest. Cause: a second Holy Specialization parked at posY 21300 passed the stray-node filter, giving an eighth row. Fixed (row limit 3 times the median); the owner's dump now reads 18 / 17 / 17 with a matching share-code hash. Re-test pending.
- Home's "Train now" line is cut off in game too, as the layout preview reported (phase 5).

### Stray-node filter hardened (before phase 2)
- Skipped only if past the median limit AND detached (see the comment in `Talents.lua`). In real dumps the last row is 1.72 times the median (2.7 was a theoretical worst case); strays start at 6.4.
- Tested on all nine classes' grids and four real dumps. No real positions yet for Druid, Mage, Rogue, Warlock, Warrior: a `/r2f debug talentdump` on those would add them.

### Checks (2026-12-04)
- Tests 31195 passed, 0 failed. `build.py` ran, no generated file changed. Release tree ok. luacheck 1.2.0: 64 files, 0 warnings.
- Nothing was run in the game.

### Screenshots wanted (0.91.0 plus this phase)
Builds & talents (own class, build on board); Tweaks > Alerts, Class icons, Quests; Home in Classic and in Azeroth Reforged.
