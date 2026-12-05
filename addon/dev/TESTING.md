# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.108 New macro tabs and level 60 builds (0.90.0):** log in after updating and check the chat line about updated macros. Macros tab: your class shows General plus one tab per spec, with icons; drag a few new macros to a bar and cast them, starting with ones that use a cooldown and then a spell (Inner Focus, Nature's Swiftness, Presence of Mind). Macros you had already made should still work. Talents > Recommended: the list fits on screen, names start with the spec, and picking one fills the board.

- **5.116 Codex look after the update (next release, phase 3; needs a full client restart: new fonts and textures):** close the game, update the addon, log in with your usual character. Chat says once that Road to Forever has a new look (log in again: it stays quiet). The window is dark stone with a leather top strip and a bronze frame; the title and headings use the new fonts (no missing letters, no default game font), and no texture is solid green or white. No Lua errors.

- **5.117 Codex widgets (re-test; needs a full client restart for the new close-button textures. First round showed the red game button under ordinary buttons and a blue hover on the sidebar; since fixed: ordinary buttons are stone with gold text, only reset, remove, delete and replace are red, and the X is bronze and gold with a glow):** go through every tab and Tweaks page. No stock red button on our window or our own dialogs. The chosen window tab and Tweaks page tab stand out clearly; the one main button (e.g. "Learn this build") is bronze-gold, others dark, reset and delete buttons dark red. Hovering lights a button; a disabled one is grey. Choosers (arrow size and look, Codex/Classic behind the cog) show which is picked. Check boxes, the Size and Opacity sliders behind the cog (drag them), Tweaks size sliders, the talent link box (click into it) and the icon frames on Home, Macros and Training look right. Talents: a bronze frame around each tree with its heading inside. Open a confirm (Macros > right-click a macro > Remove from library, then Cancel) and the Copy and Import dialogs; their buttons and X work.

- **5.118 Classic still complete:** click Classic on the settings page (cog): the whole window goes back to the game's own style (red buttons and fonts, normal sliders and check boxes), nothing from Codex is left behind, every page works. Switch back and forth twice, then `/reload`: the choice is kept.

- **5.119 Nothing moved:** after the update your moved reminder icons, the waypoint arrow and the minimap button are where you left them. Open the window in combat on a dummy: no errors, no "action blocked".

- **5.120 The new window (next release, phase 4; needs a full client restart: new file and textures):** the window is smaller (680 x 560), with the tabs Home, Talents, Training, Macros, Tweaks and Setup along the top, a cog and the X. It opens in the middle once; drag it, `/reload`, and it stays where you put it. Go through every tab and Tweaks page in Codex and Classic: nothing sticks out of the window, overlaps or is cut off (the two training lines on Home still are). Talents: trees, point lines and bottom buttons all fit, with and without a build loaded.

- **5.121 The settings page behind the cog:** switch the look both ways, drag Size and Opacity (they apply when you let go), and press Reload UI. At 150% the window must stay within the screen.

- **5.122 Combat, the rest (on a dummy; closing and reopening are confirmed):** with "Open it again after the fight" off, the window stays closed after the fight. With "Close the window when a fight starts" off it stays, fades a little and shows "In combat: changes are paused" under the tabs; open it during a fight too. No errors, no "action blocked".

- **5.123 Three fixes from the phase 4 screenshots (needs a full client restart: changed texture):** no gold ornament under the Macros tab; in Classic the bottom buttons on Talents and "Reset page" on Tweaks sit clear of the border; the rank numbers on talent icons are easy to read.

## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish) · 13.9 Druid Starsurge / Sunfire / Starfall / Lacerate macros · 13.11 Dire Bear Form at 40 · 14.1 Hunter Strider Kick · 14.2 Paladin Twist of Light seal swap · 14.4 Shaman Elemental Mastery
