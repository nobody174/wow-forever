# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
No new or removed files in 5.107 or 5.142 to 5.146: `/reload` is enough after copying.


- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.142 Move reminders (phase 8, unreleased):** on Tweaks > Reminders press **Move reminders** (or type `/r2f move`). Every reminder that is switched on should show with its name under it, and a small bar should appear near the top with Done, Revert and Reset positions. Drag one icon: it should jump in steps (a grid of 8). **Done** keeps the places and locks everything; **Revert** puts them back to where they were when you pressed Move; **Reset positions** asks first, then puts the ones that are on back in their default row. Starting a fight should close the mode by itself and keep what you placed. Send a screenshot of the mode with a few icons on.
- **5.143 Same look on every icon (phase 8, unreleased):** every reminder icon (stance, aspect, ammo, repair, buffs, timers, procs) should be the same size (40) with a thin frame: red when something is missing, amber when running out, gold when ready. The numbers should have an outline and be easy to read. Check Codex and Classic (colours differ, shapes do not).
- **5.144 New install defaults (phase 8, unreleased, needs a character that never logged in, or the addon data moved away with the game closed):** a new profile should show no reminders at all and play no proc sound. When you switch some on, they should sit in a row below the character, and the Shaman procs one above the other above the centre; nothing off screen or on top of each other. A profile that already exists must keep every place and every setting exactly as it was (check one of your own: icons did not move).
- **5.145 Banner, flight timer (phase 8, unreleased):** "Entering Combat" / "Leaving Combat" in large outlined serif letters; the flight timer on a flight path with a thin dark plate behind the time (needs a flight).
- **5.146 Arrow text (phase 8, unreleased):** set an arrow (`/way`): the distance in bold with outline, the place name under it, and a soft dark plate behind. For the first three waypoints a line "Right-click the arrow to clear it." shows under the place; after the third it is gone (the tooltip still says it). Screenshot please.

## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish) · 13.9 Druid Starsurge / Sunfire / Starfall / Lacerate macros · 13.11 Dire Bear Form at 40 · 14.1 Hunter Strider Kick · 14.2 Paladin Twist of Light seal swap · 14.4 Shaman Elemental Mastery
