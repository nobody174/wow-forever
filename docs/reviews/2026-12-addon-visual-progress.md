# Addon visual overhaul: progress

Plan: [2026-12-addon-visual.md](2026-12-addon-visual.md), section 12.2. One phase per session.

| # | Phase | State |
|---|---|---|
| 1 | Repair | **waiting for in-game test** (2026-12-04) |
| 2 to 10 | | not started |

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

### Checks (2026-12-04)
- Tests 31195 passed, 0 failed. `build.py` ran, no generated file changed. Release tree ok. luacheck 1.2.0: 64 files, 0 warnings.
- Nothing was run in the game.

### Screenshots wanted (0.91.0 plus this phase)
Builds & talents (own class, build on board); Tweaks > Alerts, Class icons, Quests; Home in Classic and in Azeroth Reforged.
