# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
- **5.167 Auto turn-in leaves quests that cost gold (unreleased, 2026-12-09, review finding 1; tick Auto-accept and Auto turn-in first):** (a) A hand-in that takes items, such as the Runecloth quartermaster: completes by itself as before (tell me if it loops). (b) A quest that costs gold: stops at its window until you click Complete. (c) An ordinary finished quest with no item or gold cost still hands in by itself, and a single reward is still taken. (d) Two or more rewards: the window stays open, as before. (e) Auto-accept still picks up repeatables; tell me if one reappears right after a hand-in. Shift still pauses. Optional: at a giver with a quest on offer, `/dump C_GossipInfo.GetAvailableQuests()` and send the output.

- **5.168 Saved-file cleanup (unreleased, 2026-12-09, review finding 4; back up first with `python addon/tools/backup_wtf.py`):** log in once and `/reload`. Nothing visibly changes: your settings, reminders, window and bar positions, saved builds and macros are all as before. Afterwards `WTF\Account\<name>\SavedVariables\RoadToForever.lua` should be about 500 KB smaller and contain no `recorder`, `bizQuality`, `bizProbe` (and `talentDump` only if you ran that command in the last week). Tell me if anything you had is missing.

- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.144 New install defaults (phase 8, unreleased, needs a character that never logged in, or the addon data moved away with the game closed):** a new profile should show no reminders at all and play no proc sound. When you switch some on, they should sit in a row below the character, and the Shaman procs one above the other above the centre; nothing off screen or on top of each other. A profile that already exists must keep every place and every setting exactly as it was (check one of your own: icons did not move).


## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish)
