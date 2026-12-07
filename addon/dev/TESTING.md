# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
No new or removed files in 5.107, 5.144 or 5.150: `/reload` is enough after copying.


- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.144 New install defaults (phase 8, unreleased, needs a character that never logged in, or the addon data moved away with the game closed):** a new profile should show no reminders at all and play no proc sound. When you switch some on, they should sit in a row below the character, and the Shaman procs one above the other above the centre; nothing off screen or on top of each other. A profile that already exists must keep every place and every setting exactly as it was (check one of your own: icons did not move).
- **5.150 Macros page, second look (phase 9, unreleased; the first look was good, long names were cut in three columns):** the sections (Universal, General, your specs) are named tabs in a row under the class buttons, no icons on the right edge. 12 macros a page in 2 columns of 6; the longest names (16 letters) should now fit. Macros for spells you have not learned come last and are greyed. At the bottom, one line: Tidy up, Options, two thin bars for character and account slots (red when full) and the page arrows; the mouse wheel over the page turns it. No "You also have macros for ..." paragraph any more; hover a class button for its count. Screenshot of your class and of a preview.

## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish) · 13.9 Druid Starsurge / Sunfire / Starfall / Lacerate macros · 13.11 Dire Bear Form at 40 · 14.1 Hunter Strider Kick · 14.2 Paladin Twist of Light seal swap · 14.4 Shaman Elemental Mastery
