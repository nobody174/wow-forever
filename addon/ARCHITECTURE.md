# Road to Forever addon: architecture in one page

Read this first; `ADDON_PLAN.md` is the design history (read one section at a time), `HARDENING.md` the safety rules and decisions.
It sits outside `RoadToForever/`, so it never ships.

## Shape
- One namespace: each file starts `local _, R2F = ...` and adds a table (`R2F.Talents`, `R2F.Training` ...). Modules call each other as `R2F.X.Y(...)`
  **at call time**, so the order of `RoadToForever.toc` is the integration contract: data and helpers first, features next, UI later,
  `UI\MainWindow.lua`, `Minimap.lua` and `Core.lua` last. `Core.lua` owns events, `PLAYER_LOGIN` (each module's `Init`) and the slash commands.
- Saved data: `R2FDB` (account) and `R2FCharDB` (character), defaults and `DB_VERSION` in `Library.lua`. Additive keys only so far; a rename needs a
  migration there plus a test (BACKLOG 5b).
- Text: every player-facing string is in `Locale.lua` (`R2F.L.KEY`). Theme colours and fonts go through `Theme.lua` (`R2F.Theme.PaintText`); a test
  forbids hard-coded text colours in `UI/*.lua`.

## Layers (load order)
1. **Plumbing**: `Locale`, `Util` (shared helpers such as `isSecret`), `ItemApi`, `Base64`, `Library` (DB, macro library), `Import`.
2. **Data**: generated, never hand-edit (see `docs/pipeline.md`): `MacroData`, `TalentData`, `TrainingData`, `SpecData` (from the site's `specs.css`). Hand-kept: `FlightData` (flight times learned by the flight timer, shipped as a fallback).
3. **Features**: macros (`Ranks`, `Macros`, `Setup`, `General`, `Bundle`), talents (`Talents`, `TalentCalc`, `Spec`: leading tree, painting, sigil, hue), `Professions`, waypoints (`Waypoint`, `Nav`), BiZMe! (`UI/BiZMe` the tab; `FmbAdapter`: the only reader of the ForeverMyBIS global, read only, version gate; `BiZMe`: effort ranking, no own scores; plan in `docs/plans/bizme-tab-plan.md`), `Training`.
4. **Tweaks and reminders**: `Gameplay` (the registry: `R2F.Gameplay.Register{key, group, title, tip}`), `GameplayExtras/Quests/Chat`, `ActionBars`, `Bags`,
   and the reminder family on `R2F.Reminders.NewIcon` (`Stance`, `Ammo`, `Repair`, `Pet`, `Aspect`, `Timers`, `Rested`, `CombatBanner`, `Tracking`, `Buffs`);
   `QuickSettings` holds every CVar read and write.
5. **Observation**: `Diagnostics`, `Version` (addon-message version check).
6. **UI**: `UI/Widgets`, one file per tab (`Home`, `TalentPanel`, `Training`, `MacroBook`, `Gameplay`), the blocks `Settings` (game and minimap switches) and `SetupTab` (alts, class setup), the two looks
   Codex and Classic (`Theme` colour and font roles, generated `Images`, `UI/Deco` the skin engine), then `Options` (the page
   behind the cog) and `MainWindow` (680 x 560: title bar, tab strip, combat band, one page rectangle `UI.CONTENT`). Cut looks: git tag `archive/themes`.

## Motion and sound
`UI.Motion` (`UI/Widgets.lua`) runs our own short fades and pulses from one hidden frame that only updates while something moves: window
open 150 ms, page change 120 ms, spec painting crossfade 350 ms, talent ring pulse 250 ms, reminder pulse 400 ms (the only motion in a
fight). `settings.reduceMotion` makes every effect jump to its end state. `UI.PlaySound` plays only when `settings.sounds` is on (off on
a new install, kept on for a profile that existed) and never more than one sound a second. Both switches are on the settings page.

## Rules that hold everywhere
- **Hooks only**: `hooksecurefunc` / `HookScript`; never replace a game function, never write into a game-owned table or frame field.
- **No writes in combat**: anything that changes game state checks `R2F.InCombat()` first and refuses (does not queue); multi-step flows re-check between steps.
- **Secret values**: unit data and auras go through `pcall` and `issecretvalue` before use.
- **Everything optional is off until ticked**; irreversible actions (learning talents) ask first.
- Input from other players (addon messages) is validated like pasted text and only saved, never applied.

## Adding things
- **A tab**: `UI/<Name>.lua` with `Build(page)` and `Refresh()`, entries in `UI/MainWindow.lua` (TABS, STRIP, TITLES, LABELS), `Locale` keys, toc line. Every page is built into
  `UI.CONTENT` (656 x 480); the strip has five tabs (settings go behind the cog, game settings on Tweaks > Game).
- **A Tweaks switch**: `Gameplay.Register` puts it on a page of `UI/Gameplay.lua` (`Tab.PAGES`, `RAIL_ORDER`); options that only matter while it is on go in an unfolding block (`openTable()`), not on the page. Reminder rows come from `Reminders.Register` and need no UI edit.
- **A reminder**: copy `Aspect.lua` (small) - `R2F.Reminders.NewIcon`, db defaults in `Library.lua`, a `Gameplay.Register`, an `Init` call in `Core.lua`.
- **A widget**: make it with `UI.Button(parent, kind)` (primary, secondary, danger, segment, tab), `UI.Slider`, `UI.CloseButton`; skin switches, edit boxes,
  icon slots and frames through `R2F.Deco`. A look changes textures, fonts and colours, never layout or which widgets exist.
- **Codex art**: edit `art/make_codex.py`, run it, then `python addon/art/slices_to_tga.py codex` (writes `media/codex/` and `Images.lua`). TGA, power-of-two. Spec paintings and sigils: `art/make_spec_art.py`, then the same converter. Every art script saves through `art/tga_rle.py` (RLE, alpha dropped when opaque); the media budget is `MEDIA_BUDGET_BYTES` in the tests.
- **Generated data**: change the source, run `python build.py`; the tests fail if the output is stale.
- Tests: `addon/tests/run_tests.py` runs the real `.toc` under Lua stubs (`wow_stubs.lua`); CI also runs luacheck and `check_release_tree.py`.

## Layout preview (between the unit tests and the in-game test)
`addon/tools/layout_preview.py` loads the addon like the tests do, plus `addon/tests/layout_stubs.lua` (anchors, sizes,
scale, scroll areas, estimated text sizes), opens every tab, Tweaks page and own dialog, and resolves where each frame ends up.

```
python addon/tools/layout_preview.py                     pictures, index.html and layout.json in addon/tools/out/ (not committed)
python addon/tools/layout_preview.py --check             exit 1 on layout bugs
  --scale 0.64|1.0|1.5   --skin classic|codex|all   --page talents|gameplay-*|dialog-*
  --class HUNTER --spec 2   --addon <other addon folder>   --out <folder>
```

It checks: something sticking out of its window, scroll area or clipping parent; text that does not fit its box or button;
the main window against the screen (UI scale 1.0) and the size budget; sibling buttons overlapping; anchors that cannot be
resolved. Limits and accepted exceptions (each with a reason) are in `addon/tools/layout_budget.json`.
In the pictures: white window, blue frames, green buttons, yellow text, purple textures, cyan scroll areas; orange = outside
its parent or a finding, red = truncated.

It cannot see: real fonts (widths are character counts, so a near miss may be wrong either way), what textures look like
(or their transparent margins), combat, timing, the game's own templates beyond a rough size, or the on-screen HUD pieces,
menus and tooltips. Checks depend on the data shown: try more than one `--class` when a page differs per class.
