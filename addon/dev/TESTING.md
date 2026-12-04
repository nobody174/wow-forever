# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.108 New macro tabs and level 60 builds (0.90.0):** log in after updating and check the chat line about updated macros. Macros tab: your class shows General plus one tab per spec, with icons; drag a few new macros to a bar and cast them, starting with ones that use a cooldown and then a spell (Inner Focus, Nature's Swiftness, Presence of Mind). Macros you had already made should still work. Talents > Recommended: the list fits on screen, names start with the spec, and picking one fills the board.

- **5.112 Priest talents read (overhaul phase 1 plus the stray-node fix and the safer stray-talent rule, which now skips a node only when it is past the row limit and also far from every kept one; unreleased; a `/reload` is enough on its own, but see 5.113):** on a Priest, out of combat: `/r2f talentcheck` no longer says it can't read and lists one ignored talent (Holy Specialization). Builds & talents with your followed build on the board shows no red line, and "Learn this build" can be clicked when you have free points. Screenshot the Talents page and the chat lines. On other classes, `/r2f talentcheck` should read as before with nothing new ignored.

- **5.113 Two looks (overhaul phase 2, unreleased; files were removed and the file list changed: close the game completely, replace the whole `RoadToForever` folder, start again):** no Lua error at login. Home shows two buttons, **Classic** and **Azeroth**, the one in use in gold. Click each: the window changes at once, nothing overlaps, the buttons stay inside the panel, and the choice survives a `/reload`. In Azeroth the title, close button, sidebar art, sliders, switches and buttons look as before. Open every tab in both looks. Screenshots: Home in both.

- **5.114 A saved cut look (phase 2):** if any of your accounts or a teammate's still had Obsidian, Ember, Frost, Scribe or Gnomish selected, the window opens as Azeroth Reforged, in the same place and size as before. Skip if nobody used one.

- **5.115 Waypoint arrow looks (phase 2):** Tweaks > Waypoint arrow shows only **Gilded** and **Flat**. Set a waypoint (`/bizway` or Ctrl+click a Questie icon) and switch between them: Gilded turns with perspective, Flat rotates; neither is a green or missing square. An arrow you had set to a removed look is now Gilded, at the same spot and size. Screenshot of each.

## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish) · 13.9 Druid Starsurge / Sunfire / Starfall / Lacerate macros · 13.11 Dire Bear Form at 40 · 14.1 Hunter Strider Kick · 14.2 Paladin Twist of Light seal swap · 14.4 Shaman Elemental Mastery
