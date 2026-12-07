# Addon visual overhaul: progress

Plan: [2026-12-addon-visual.md](2026-12-addon-visual.md), section 12.2. One phase per session.

| # | Phase | State |
|---|---|---|
| 1 | Repair | **done** (5.112 confirmed 2026-12-05) |
| 2 | Theme and weight cut | **done** (confirmed in game 2026-12-05; released with phase 1 as 0.92.0; 5.114 closed as covered by the automated test) |
| 3 | Codex foundation | **done** after the button fix (re-tests 5.116 to 5.119 confirmed 2026-12-05; released as 0.93.0) |
| 4 | Shell | **done** (confirmed in game 2026-12-05; released as 0.93.0) |
| 5 | Traveller's Page | **done** except 5.127 (welcome, fresh install, first try inconclusive; confirmed 2026-12-06: 5.124 to 5.126, 5.128, 5.129) |
| 6 | Talents and class identity | **done** (5.130 to 5.134 confirmed in game 2026-12-06; unreleased) |
| 7 | Tweaks | **done** (confirmed in game 2026-12-06 and 2026-12-07; unreleased) |
| 8 | HUD | **done** except 5.144 (needs a fresh account file; unreleased) |
| 9 | Training, Macros, dialogs | **done** (5.147 to 5.150 confirmed in game; unreleased) |
| 10 | Polish and release prep | **built, waiting for in-game test** (5.155 and 5.156 open; 5.151 to 5.154 confirmed; release 0.94.0 prepared, not tagged) |

## Phase 10: Polish and release prep

### Done
- Motion: `UI.Motion` / `UI.Fade`; window 150 ms, pages 120 ms, spec painting 350 ms, talent ring 250 ms, reminder pulse 400 ms; none in a fight except the reminder pulse; **Reduce motion** switch. Sounds: **Interface sounds** switch (off on a new install, existing profiles keep theirs), one sound a second, a tick or chime per talent point.
- Logo: `logo.svg` recoloured (stone disc, bronze rim, gold road and infinity sign), `logo64.tga` / `logo128.tga` re-exported (title bar and minimap). A gold dot on our own minimap button while a spell or talent point waits (not on a LibDBIcon button).
- New installs: arrow at y 260. README, addons page and ARCHITECTURE rewritten for the finished UI; ADDON_PLAN section 23.
- Readability: a test fails for any Codex font under 12 and for an opacity floor under 70 %; layout check at scales 0.64, 1.0 and 1.5 for Priest, Shaman and Hunter: 0 findings.

### Deviations and corrections to the review
- 2.1 HUD clamping: the new-install HUD pieces already sit at y -140 to +190 (phase 8); only the arrow default (369) was near the edge, changed for new installs only.
- 8.11 "AnimationGroup only": the effects run from one hidden frame's `OnUpdate` that is hidden when idle (easier to test and to switch off); same result, no game frames touched.
- 8.12 sounds: the existing page-turn and tab sounds were always on; they now follow the switch (existing profiles keep them on).
- 7.12 dot: shown on our own button only; a LibDBIcon button (another addon's copy) is left alone, the tooltip carries the same information.
- Not done here: final screenshots of every window (the owner takes them in game), the release (version, tag), art crossfade on the Home painting (only Talents has one).

- After the Claude Desktop review of the screenshots: wrong group labels in `data.py` fixed, padlock tile for unnamed icons, taller meters, Home spacing. Left: Tweaks pages with few rows keep empty space, and "Reset page" stays beside the title (it already asks first).

### Needs in-game verification
5.151 to 5.156 in `addon/dev/TESTING.md`; the logo and the padlock tile need a full client restart.

### Checks (2026-12-07)
- Tests 34458+ passed, 0 failed. luacheck 64 files, 0 warnings. Layout findings 0 at 0.64, 1.0 and 1.5 (Priest, Shaman, Hunter).

### Screenshots wanted
Minimap button and title bar with the new logo; Settings with the two new boxes; then the final set: every window in Codex and Classic.

## Phase 9: Training, Macros, dialogs

### Done
- `Deco.Dialog` / `Deco.Box` / `UI.Dialog`: one skin for Confirm, name prompt, Copy, Import, chat copy box, HUD edit bar and the context menu (stone, panel frame, no stock backdrop in Codex; Classic unchanged). A test forbids a bare `DialogFrame` outside `Widgets.lua`. No new texture, so `/reload` is enough.
- Training: one list with right-aligned coin-icon costs, header plate (count, cost, money in `good` / `bad`, follows `PLAYER_MONEY`), pinned block heading, "Later" folded by default, scroll position kept, "~" tooltip, per-spell hide (`cdb.training.hidden`, additive) that also leaves Home and the minimap counts, "Show hidden (n)".
- Macros: named section tabs under the class picker, 3 x 6 grid (18 a page), unlearned-spell entries last, two thin slot meters, one footer line, wheel paging. Theme roles `good`, `bad`.

### Deviations and corrections to the review
- 7.5 "3 columns x 6 rows": kept after the owner compared both in game (5.150): three columns look better; the longest names (16 letters) can be cut, accepted.
- 7.5 "class crests same component and position as Talents": Talents has no crest component; the picker was restyled in place (Codex slot art is unchanged).
- 7.5 "real spell icon desaturated for learn-later": the client cannot name an unlearned spell by name; the macro's own icon or the question mark stays (BACKLOG).
- 7.5 "paragraph into the class crest tooltips": the tooltips already carried the counts, so the paragraph was removed and `OTHER_CLASSES` deleted.
- 7.4 "sticky headers": a pinned label that follows the scroll offset (scroll frames cannot pin a child); it does not get pushed off by the next heading.
- 7.4 "per-row hide": counted everywhere (Home, minimap, level-up line) by filtering in `Training.All`; a toggle shows hidden ones again.
- Money text uses coin icons only on the Training tab; `Gameplay.Money` (letters) stays elsewhere.
- The layout exception for the slot-art margin on Training is gone (the icon moved 6 px in).

### Needs in-game verification
5.147 to 5.150 in `addon/dev/TESTING.md`. Coin icon textures and the money event on client 16001; `InputScrollFrameTemplate` border pieces hidden through `GetRegions`.

### Checks (2026-12-07)
- Tests 34247 passed, 0 failed. luacheck 64 files, 0 warnings. Release tree ok (136 files). Layout findings: Priest 0, Shaman 0 (the Training exception was removed).

### Screenshots wanted
Codex: Import, a question, a menu, the name box; Training (top, scrolled with a pinned heading, Later open, hidden shown); Macros (own class, a preview). Classic: a question and Training.

## Phase 8: HUD

### Done
- `Reminders.lua`: one slot (40 px, 2 px frame, state colour from Theme roles, outlined count), edit mode (`EditStart` / `EditEnd` / `ResetPositions`, bar with Done, Revert, Reset positions), 8 px snap, ends on combat. Reachable by `/r2f move` and the "Move reminders" button at the top of the Reminders list.
- `Library.lua`: `Library.HudPos` (one table of default places) and `seedHud`, run only when there is no saved data (`fresh`): everything off, locked, sounds off, centred row at y -140, procs above centre. Existing profiles go through the old defaults and keep every value.
- `Theme.lua`: roles `hudMissing`, `hudWarn`, `hudReady`, `hudIdle`, `hudPlate`; fonts `R2FHudCount`, `R2FHudBanner`, `R2FHudTimer`, `R2FHudDist`, `R2FHudPlace` (outlined; Classic keeps the game's faces and gets the outline).
- All reminder modules, the banner marker and the timers paint their frame with `Reminders.SetState`; flight timer plate; arrow text and the "right-click to clear" hint (first three waypoints, counted in `nav.hintCount`, an additive key).

### Deviations and corrections to the review
- 7.8 "all reminders off": only for NEW installs; an existing profile keeps what it has (the review's own rule).
- 7.9 "soft ellipse": a plain dark plate (no new texture, no new file, so `/reload` is enough).
- 7.8 "one 400 ms pulse on appearing": not done (optional, no acceptance test); no animation exists.
- 2.1 default HUD clamping at UI scale 1.0 stays with phase 9/10; defaults are all within +-300 / +-400 of the centre (tested).
- Lock boxes still live inside each reminder's unfold; edit mode is the one button that moves everything.
- Old colour tests were switched to the Theme role (the border colour now follows the look).

### Needs in-game verification
5.142 to 5.146 in `addon/dev/TESTING.md`. `/reload` is enough (no new files).

### Checks (2026-12-07)
- Tests 34167 passed, 0 failed. luacheck 64 files, 0 warnings. Release tree ok (136 files). Layout findings: Priest 0 -> 0, Shaman 0 -> 0; accepted exceptions 105 / 85, unchanged.

### Screenshots wanted
Edit mode with a few icons and the bar; icons in Codex and Classic; banner; flight timer; arrow with its hint.

## Size job (between phase 7 and phase 8)

Owner request, 2026-12-06: shrink the addon without starting phase 8. Result: addon 13.02 MB to 7.93 MB (`media/` 6.54 MB), release zip about 4.9 to 5.0 MB. Done with RLE and by dropping alpha on opaque files only (`addon/art/tga_rle.py`); pixels identical to before, nothing resized. Not done: the 512 px arrow sheet (its 102 px cells are already below the 115 px the Large size shows, so it would blur) and a lower painting resolution (they are shown 204 px wide, so 128 x 128 is not allowed by the brief). 5.141 confirmed in game 2026-12-06. If the owner wants the addon under 6 MB, the only step left is a smaller painting (for example 128 x 256, about 2.4 MB less).

## Phase 7: Tweaks

Started after phase 6 was confirmed (5.130 to 5.134, 2026-12-06); phase 5 still has 5.124 to 5.128 open.

### Done
- `UI/Gameplay.lua` rewritten: a text rail (Quests, Vendors and mail, Chat and screen, Bags, Action bars, Alerts, Reminders, Arrow, Game) with an "on" count per category; page header with the title and a small danger "Reset page" that asks first; rows as wide as the page.
- Options unfold behind a chevron and show only while the feature is on: alert size and outline (state saved in `settings.hudOpen`, an additive key).
- `UI/Reminders.lua` rewritten as one list: name, "on screen / off", chevron; unfolded: Lock, size, second slider; group buffs as a class-crest grid of icon toggles (`Buffs.lua` checks now carry `icon` and `key`).
- Arrow page: size, look and a live preview.
- A category with nothing the client can serve is left off the rail and falls back to Quests.

### Deviations and corrections to the review
- 7.6 "Move reminders": phase 8 (edit mode); the Lock box stays inside each reminder's unfold until then.
- 7.6 "hide rows that cannot apply to the class": features carry no class; only reminders and buffs are class-specific and were already filtered.
- 7.6 "icon preview" per reminder row: not done (reminders have no icon field of their own); the buff grid has icons.
- 7.9: only two arrow looks exist since phase 2, so nothing to cut; the size is already a three-step choice.
- The rail is plain text with a gold bar (Codex and Classic alike); class-colour scroll thumbs are not done (the Tweaks scroll bar is the game's template).
- Old tests for page buttons and fold-out headers were replaced, not deleted: the features they covered changed shape.

### Needs in-game verification
- Class crest texture (`UI-CharacterCreate-Classes`) and `CLASS_ICON_TCOORDS` on client 16001.
- The stray icons on the scroll bar of a page that fits (seen on phase 5 screenshots) are expected gone; not reproducible in the layout preview.

### Checks (2026-12-06)
- Tests 33621 passed, 0 failed. luacheck 64 files, 0 warnings. Layout findings: Priest 0 -> 0, Shaman 0 -> 0 (Hunter 0, Druid 0); accepted exceptions unchanged (105 / 85).

### Screenshots wanted
Tweaks: Quests, Alerts with the options unfolded, Reminders (one unfolded, and the group buff grid), Arrow, Game; each in Codex, plus one in Classic.

## Phase 6: Talents and class identity

Started at the owner's request with phase 5 still waiting (5.124 to 5.129 open).

### Done
- Art pipeline (`addon/art/specs_css.py`, `make_spec_art.py`): 27 paintings and a 27-sigil atlas from the site's art; `build.py` writes `SpecData.lua`.
- Talents: leading tree with relic frame, spec-hue rim and full brightness; ledger line; "Save current..." in Loadouts; Reset apart from Learn; a reason when Learn is greyed; Codex cells in our slot.
- Title bar sigil, Home plate painting, class colour on the tab mark and plate edge.

### Deviations and corrections to the review
- 8.5: paintings are 256 x 256, not 256 x 512 (27 of those would be about 10.6 MB and break the 15 MB budget). The whole addon is 13.0 MB.
- Section 9: `specs.css` has no class sigils, so with no points the logo and class circle stay.
- Macros section tabs do not exist yet (phase 9); scroll thumbs in class colour wait for phase 7; the art crossfade for phase 10.
- Classic keeps the game's tree paintings and node art; the leading tree is only brighter there.
- Menu buttons carry no arrow glyph (not certain the bundled faces have it).

### Needs in-game verification
- 24-bit TGA at 256 x 256 on client 16001; desaturating and tinting the tab mark.

### Checks (2026-12-05)
- Tests 33474 passed, 0 failed. Release tree ok (136 files). luacheck 64 files, 0 warnings. Layout findings: Priest 0 -> 0, Shaman 0 -> 0.

### Screenshots wanted
Talents in Codex (own class with a build, another class), Talents in Classic, Home with spent talents, the title bar, the Loadouts menu.

## Phase 5: Traveller's Page

### Done
- Home: character plate (class circle, spec and points, level, experience), Train now and Next talent cards, three shortcuts, version footer, empty states with a button, one relic frame.
- Settings page: Look, In combat, Minimap, Macros, Maintenance; Alts and class setup (hidden for classes without one). `SetupTab.lua` and `Settings.lua` are now its section builders.
- Quick settings are Tweaks > Game (no Reset there). Setup tab removed; `/r2f setup` still runs the setup.
- First-login welcome (`settings.welcomed`), size 70 to 130%, opacity 70 to 100%, minimap tooltip lines, body font for the Talents level line.
- Layout check at 0 findings; the CI step now blocks.

### Deviations and corrections to the review
- The plate shows the game's class circle; spec art is phase 6.
- No sound settings yet (phase 10). No category rail yet (phase 7), so Game is an ordinary Tweaks page.
- The narrower size and opacity ranges change what an old saved value means; it is clamped and tested. HUD positions are untouched.
- Remove all on the settings page is labelled "Remove all macros" (full wording in its tooltip).

### Open points
- The preview draws no game textures, so icon rows and the class circle need the in-game look.

### Checks (2026-12-05)
- Tests 32616+ passed, 0 failed. Release tree ok. luacheck 0 warnings. Layout findings: Priest 4 -> 0, Shaman 4 -> 0.

### Screenshots wanted
Home (Codex and Classic), Home with a followed build, the settings page on a Hunter or Druid and on another class, Tweaks > Game, the minimap tooltip.

## Phase 3: Codex foundation

### Done
- `Theme.lua`: two looks (Codex default, Classic), explicit colour roles for both, font objects with size and face (review 8.2, 8.3).
- Fonts: Cinzel SemiBold (static cut), Marcellus SC, Alegreya Sans Regular and Bold, with OFL files.
- 22 textures from `addon/art/make_codex.py` (8.5).
- `UI/Deco.lua` rewritten: buttons (primary, secondary, danger, segment), tabs, close button, switches, inputs, sliders, icon slots, three frame tiers, window shell.
- All pages and own dialogs use them. Azeroth layout code removed; art moved to `archive/themes/`.
- Migration (6.3): `settings.themeRev`, everyone to Codex once, one chat line.

### Deviations and corrections to the review
- 8.3 "delete the other eleven fonts" was already done in phase 2.
- 6.3: the chat line points to the Home tab (there is no Settings page yet); only players with a saved look see it.
- 6.2 (skins never change layout) is enforced now, normally phase 4: Codex uses the Classic layout; Azeroth's width, Home layout, own close button and nav icons are gone.
- 7.12: the quest log box is no longer skinned. Buttons on Blizzard windows (bag sort, professions) stay stock.
- Azeroth art moved, not deleted. "Export professions" is secondary (one primary per screen).
- Classic greys secondary buttons; Tweaks page choosers are text tabs there.

### Found while checking
- The frame pieces were anchored so that a corner would have stretched over half the window. Seen by drawing the real textures over the preview's geometry; fixed, with a test.
- Talent tree frames started below their headings; moved. The loadout delete confirm got the danger button.

### Open points
- Nothing was run in the game: static fonts, textures, hover layer, slider art and plain-button tabs are only tested against stubs.
- Relic frame tier and `codex_glow` are made but not used yet. Dialog backdrops and multi-line boxes: phase 9. Disabled-reason-in-row and reset-page confirm: phase 7. Opacity floor: phase 5.

### Checks (2026-12-05)
- Tests 31920 passed, 0 failed (31438 before). Release tree ok (101 files). luacheck: 61 files, 0 warnings.
- Layout findings: Priest 7 to 4, Shaman 10 to 7. No new ones. Left: Home training lines (both classes); two Shaman reminder labels (3 findings across the two looks).

### In-game screenshots (2026-12-05)
- Fonts, textures, frames, tabs, sliders, check boxes and Classic look as intended.
- Fault: in Codex the game's red button still showed under secondary buttons (see-through plate), so they looked close to danger. Cause: tinting the hidden stock art with a four-value vertex colour set its alpha back to 1. Fixed; the test stubs now behave like the game here.
- Fault: a hovered sidebar entry showed the game's blue highlight. Fixed.
- Seen, left for later phases: stock backdrop on the Import dialog (9); Home's cut "Train now" line (5); the look buttons crowd the "Minimap" heading (also before this phase); the two lines under "Next point" on Talents sit close.
- Tests after the fix: 31926 passed, 0 failed; release tree and luacheck clean; layout findings unchanged. Re-test: 5.117.

### Button fix (after the second look at the screenshots)
- Secondary is an opaque stone face with a bronze rim and a gold300 label (the review's 8.6 asked for see-through stone and a vellum label; the owner asked for this instead). Primary stays bronze, danger is the only red one with a vellum label, the chosen segment is bronze.
- Codex has its own close button (`codex_close`, `codex_close_hover`, a glow under the mouse). Two new textures: full client restart.
- The layout preview now draws our Codex textures, so button colours can be judged without the game; a test measures the three faces.
- A test fails if the danger kind appears anywhere outside the list below.

| Kind | Buttons |
|---|---|
| Primary | Learn this build; Import (turns danger while "Replace my library" is ticked); Setup's class-setup button; the accept button of ordinary questions (learn, class setup, general settings, reload) and of the name prompt and its Cancel's partner |
| Secondary | Reload UI; Export professions; Load; Copy link; the two build-order arrows; Stop; Save loadout; Loadouts; Recommended; Share; Tidy up; Options; Copy text (macro menu); Setup's Undo, Save and Apply; Cancel / Keep in every dialog |
| Danger | Talents Reset; Tweaks Reset page; macro menu Remove and its question; Tidy up and Remove all questions; delete-loadout question; replace-my-edited-macro question; Import with "Replace my library" ticked |
| Segment | Codex / Classic; Tweaks choosers (outline, arrow size, arrow look) |
| Tab | the sidebar entries; the Tweaks pages |
| Left as the game's | buttons placed on Blizzard windows (bag sort, professions copy, mail) |

### Screenshots wanted
In Codex: Home; Builds & talents (own class, build on board); Training; Macros; Setup; Tweaks > Waypoint arrow and Alerts; a confirm dialog and the Import dialog. In Classic: Home and Tweaks > Waypoint arrow.

## Phase 4: Shell

### Done
- `UI/MainWindow.lua`: 680 x 560; title bar 34 (logo, page name, cog, close), tab strip 26, combat band 14, one page rectangle `UI.CONTENT` 656 x 480. Sidebar and per-page sizes removed.
- New `UI/Options.lua` behind the cog: Codex/Classic, Size, Opacity, close in combat (on), open again (off), Reload UI.
- Size clamped to 85% of the screen height (the saved choice is kept). Window clamped to the screen.
- Combat: closes by default; kept or opened in a fight it fades to 60% and shows the band. The per-page "In combat" lines are gone.
- All pages reflowed. Saved data: additive `combatClose`, `combatReopen`, `shellRev`; `windowPos` cleared once; HUD positions untouched (tested).

### Deviations and corrections to the review
- Six tabs, not five: Setup stays until phase 5 folds it into Settings.
- 7.7's Settings page is phase 5, but 7.1 moves controls there now: a first, small settings page exists. Quick settings and minimap switches stay on Home until phase 5.
- 7.1's numbers do not fit with a 12px margin all round once the combat band has a fixed place: the bottom margin is 6px.
- The title bar shows the addon logo; spec sigils are phase 6. Size and opacity ranges are unchanged (opacity floor: phase 5).
- Talent rows are 42px apart (were 44). The talent hint line is shorter so it stays on one line.

### Open points
- Nothing was run in the game: the cog art, the band, closing in a fight and the clamp are only tested against stubs.
- Done criterion "every page fits at UI scale 1.0": no page sticks out; the two Home training lines are still cut (phase 5), so the CI layout check stays non-blocking until then.

### Checks (2026-12-05)
- Tests 32347 passed, 0 failed. Release tree ok (106 files). luacheck: 62 files, 0 warnings.
- Layout findings: Priest 4 to 4, Shaman 7 to 4. No new ones. Left: the Home training lines.

### Screenshots wanted
In Codex: Home; Talents (own class, build on board); Training; Macros; Setup; Tweaks > Class icons and Waypoint arrow; the settings page; the window kept open in a fight (band). In Classic: Home, Talents and the settings page.

### First in-game round (2026-12-05, screenshots)
- Every page fits in both looks; the window closed in a fight and reopened afterwards.
- Fixed: the divider's centre ornament sat under the Macros tab and looked like a second selected mark; bottom buttons raised clear of Classic's border; talent rank numbers use the body font.
- Still open: the band when the window is kept open, the drag position after `/reload`, size 150% (5.120 to 5.123). Home's cut "Next" line is phase 5.
- Checks after the fixes: 32347 passed, 0 failed; release tree ok; luacheck 0 warnings; layout findings Priest 4, Shaman 4 (unchanged).

### Second in-game round (2026-12-05)
- Confirmed: window position after `/reload`, 150% size, all three combat behaviours, no divider ornament, Classic bottom buttons.
- Still open: Opacity slider and Reload UI button (5.121), the combat band (5.122), talent rank numbers (5.123).

### Third in-game round (2026-12-05)
- Opacity, the combat band and the rank numbers confirmed. Phase 4 done.
- Seen: on Talents the "points: reached at level" line uses the heading font, where 11 reads like II (for phase 5 or 6).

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

## Phase 2: Theme and weight cut

### Done
- Tag `archive/themes` on 0c1038d (pushed). Five looks, the gallery, ten fonts with licences, six arrow sheets and their art sources moved to `archive/themes/`.
- Two looks, Classic (default) and Azeroth Reforged, chosen with two buttons on Home.
- Arrows: Gilded (default) and Flat.
- Saved data: a cut look loads as Azeroth, junk as Classic, a cut arrow as Gilded; a Flat choice, arrow and window places, sizes are kept (`test_removed_looks`).
- Dead code removed from `Theme`, `UI/Deco`, `UI/Home`, `UI/MainWindow`, `UI/Settings`, `Nav`, `Locale`. Addon folder 39 MB to 7.3 MB.
- Layout preview: gallery page dropped, size budget for other looks lowered to 980 x 704. Both accepted exceptions still apply.

### Deviations and corrections to the review
- 6.1 counts 11 font files saved; it is 10 (12 shipped, Cinzel and Alegreya Sans stay).
- 3.2 / 6.1 say about 6.6 MB of theme art; the five looks plus the gallery were about 5 MB.
- 6.3 sends removed keys to `codex`, which does not exist yet: they go to Azeroth, and phase 3's migration moves them on.
- 6.2 (a skin never changes layout) is not true yet: Azeroth still has its own Home placement and a wider window. That goes with phases 3 to 5.
- `media/arrow_gilded.tga` (65 KB) is referenced by no code, but it was kept at the owner's request in 0.61.0, so it stays.
- The rest of 7.9 (arrow text, size control) is not part of this phase.

### Open points
- Nothing was run in the game.
- 2026-12-05 in game: two looks, two arrows and the talent check confirmed. Two older faults showed and are fixed: Classic kept Azeroth's fonts after switching back; an empty scroll bar on a fitting Tweaks page. Both fixes confirmed the same day.
- 2026-12-05: the first screenshots sent for 5.113 and 5.115 showed the pre-phase-2 build (the game folder had not been updated), so those tests stay open.
- Layout findings left, all older than this phase: Home training lines cut (both looks); "Apply my general settings" and "Save loadout" too wide in Azeroth; the Copy dialog hint (1 each side, estimate); two Shaman reminder labels past the Tweaks scroll area.

### Checks (2026-12-04)
- Tests 31435 passed, 0 failed (31550 before; the cut looks' and gallery's checks went with them). Release tree ok (115 files). luacheck: 61 files, 0 warnings. `build.py`: no generated addon file changed; `Images.lua` regenerated by its generator.
- Layout findings: Priest 8 to 7, Shaman 11 to 10 (the gone one: the Azeroth theme button label). No new ones.

### Screenshots wanted
Home in Classic and in Azeroth; Builds & talents and Tweaks > Waypoint arrow in Azeroth; the Gilded and the Flat arrow on screen; the Talents page and chat lines for 5.112.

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

### Phase 5, first in-game round (2026-12-05)

- Screenshots seen: Home (Codex, Classic), settings page (class without a setup), Tweaks > Game, minimap tooltip.
- Found: the followed build was never saved (since 0.56.2), so the next talent point could not show. Fixed; talents outside the build now give their own line on Home. Test 5.129.
- Seen: the Tweaks scroll bar shows on pages that fit, in Codex, as odd small icons (also in an older Waypoint screenshot; look at in phase 7).
- Still open: Home with a followed build, settings page on a Hunter or Druid.
