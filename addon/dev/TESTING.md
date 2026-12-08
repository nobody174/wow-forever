# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
5.162 adds a file: close the game fully and start it again, `/reload` is not enough.

- **5.164 PvP tab (unreleased, 2026-12-08, needs a full game restart):** the window has a PvP tab between Training and Macros, and all six tab names fit. It shows your counted match and the way to Exalted. After the next match a row appears with time, result, reputation, time inside, killing blows, honor kills and deaths; compare the last three with the scoreboard.

- **5.163 Quiet in battlegrounds (unreleased, 2026-12-08):** in a battleground, die and come back: no tracking, buff, food or other upkeep reminder appears; stance and procs still do. After leaving, the reminders are back. Tick "Also in battlegrounds" (Tweaks > Reminders) and they show inside too.

- **5.162 Alterac Valley counter (unreleased, 2026-12-08):** tick Tweaks > Alerts > Alterac Valley counter on the character. `/r2f av` shows 0 matches and the reputation left to Exalted (check it against your reputation panel: 42000 minus what you have from Neutral). Play a match and leave: chat says won or lost with the reputation gained (compare with the combat log), and `/r2f av` counts it. Leaving a match early counts nothing.




- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.144 New install defaults (phase 8, unreleased, needs a character that never logged in, or the addon data moved away with the game closed):** a new profile should show no reminders at all and play no proc sound. When you switch some on, they should sit in a row below the character, and the Shaman procs one above the other above the centre; nothing off screen or on top of each other. A profile that already exists must keep every place and every setting exactly as it was (check one of your own: icons did not move).


## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish)
