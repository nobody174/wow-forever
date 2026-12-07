# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
No new or removed files in 5.107 or 5.144. **5.155 and 5.156 need the game closed when copying and a full restart** (`logo64dot.tga` and `codex_locked.tga` were added, the logo files changed).


- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.144 New install defaults (phase 8, unreleased, needs a character that never logged in, or the addon data moved away with the game closed):** a new profile should show no reminders at all and play no proc sound. When you switch some on, they should sit in a row below the character, and the Shaman procs one above the other above the centre; nothing off screen or on top of each other. A profile that already exists must keep every place and every setting exactly as it was (check one of your own: icons did not move).

- **5.156 Macros and Home polish (phase 10, unreleased, full restart):** on Macros an entry whose spell you have not learned (or another class's macro in a preview) shows a bronze padlock tile instead of the question mark, greyed; the two slot meters are taller with a thin track and the numbers above them still read. Resto Shaman: "NaturSwiftHeal" says Mouseover healing, the cure macro says Cleanse. Home: no empty band under the three shortcut buttons, and the experience bar runs the full width of the plate. On Training, hide every spell: no error, the plate says nothing new to train and Home says the same; scroll a long list: the pinned heading names the block you are in without flicker.
- **5.155 New logo and minimap dot (phase 10, unreleased, full restart; second try):** your minimap button comes from another addon's LibDBIcon, so it now swaps its own picture instead of drawing a dot on it. The minimap button should be the stone disc with a bronze rim and the gold road and infinity sign, and show a gold dot in its top right while you have a talent point to spend or a spell to train (you have both now). The title bar shows your spec sigil once points are spent, so the new logo only shows there on a character with no points. Screenshot of the minimap button please.

## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish) · 13.9 Druid Starsurge / Sunfire / Starfall / Lacerate macros · 13.11 Dire Bear Form at 40 · 14.1 Hunter Strider Kick · 14.2 Paladin Twist of Light seal swap · 14.4 Shaman Elemental Mastery
