# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
- **5.162 Alterac Valley counter (0.95.0):** tick Tweaks > Alerts > Alterac Valley counter on the character. `/r2f av` shows 0 matches and the reputation left to Exalted (check it against your reputation panel: 42000 minus what you have from Neutral). Play a match and leave: chat says won or lost with the reputation gained (compare with the combat log), and `/r2f av` counts it. Leaving a match early counts nothing.


- **5.167 Auto turn-in leaves quests that cost something (unreleased, 2026-12-09, review finding 1; tick Auto-accept and Auto turn-in first):** (a) a repeatable hand-in that takes items, such as the Runecloth quartermaster with 40+ in your bags: the progress window opens and stays open until you click Complete; nothing is handed in by itself and it does not loop. (b) A quest that takes gold: also stops at its window. (c) An ordinary finished quest with no item or gold cost still hands in by itself, and a single reward is still taken. (d) Two or more rewards: the window stays open, as before. (e) Auto-accept still picks up repeatables; tell me if one reappears right after a hand-in. Shift still pauses. Optional: at a giver with a quest on offer, `/dump C_GossipInfo.GetAvailableQuests()` and send the output.

- **5.166 Version check removed, corpse arrow and TomTom stand-in off by default (unreleased, 2026-12-09, review findings 6 and 9):** (a) Home has no gold "Update available" line, `/r2f update` is unknown, Tweaks > Chat and screen has no "Tell me when a newer version exists". (b) A new character: Tweaks > Arrow shows "Arrow to corpse when you die" and "Let other addons use this arrow", both unticked, and the rail shows no number on "Arrow". (c) An existing character that had the corpse arrow on keeps it on (die once: the arrow points at the corpse); one that unticked it keeps it off. (d) **What breaks by default:** with TomTom not installed, Questie's Ctrl+click and "Set TomTom Target" buttons and Books-on-map no longer send waypoints to our arrow, on every profile (the stand-in was never saved, so nobody keeps it). Tick "Let other addons use this arrow", then Ctrl+click a Questie icon: the arrow points there; untick and `/reload`: it does nothing. With real TomTom installed the box changes nothing.

- **5.165 Review fixes (unreleased, 2026-12-09):** (a) Tailoring or any profession: tick "Have materials", type "bolt" in the search box, close and reopen the window: both stay. Press Export on the window: the filter and search clear, chat says "saved N recipes", the copy box opens. (b) A Shaman on an existing profile with no reminders ticked: `/console scriptProfile 1`, reload, play a minute: the addon's CPU is near zero out of combat; tick Clearcasting, it rises a little; untick, it drops. (c) Hunter in a battleground with Aspect of the Cheetah up, fight: the red daze warning shows; with no aspect at all it stays quiet. (d) Leave the window on the PvP tab, `/reload`: it reopens on PvP. (e) A character with an old profile: log in and check that no reminder has switched itself on and no proc sound plays.

- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.144 New install defaults (phase 8, unreleased, needs a character that never logged in, or the addon data moved away with the game closed):** a new profile should show no reminders at all and play no proc sound. When you switch some on, they should sit in a row below the character, and the Shaman procs one above the other above the centre; nothing off screen or on top of each other. A profile that already exists must keep every place and every setting exactly as it was (check one of your own: icons did not move).


## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish)
