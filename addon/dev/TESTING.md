# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
- **5.175 Maelstrom Weapon count (unreleased, 2026-12-12, Shaman):** with the Maelstrom warning switched on, build stacks on a target: the icon shows 1/5, 2/5, 3/5, 4/5 under it, then "MAELSTROM x5!" with the sound, and disappears when the buff is gone. In a fight the game hides the buff, so the count is worked out from the Lightning Bolt cast time (about 20% shorter per stack, compared with the cast time seen with no stacks out of combat; first stand out of combat for a few seconds after login so it can learn that base). Check that the count in a fight matches the real stacks (compare out of combat afterwards), and if it is off, run `/r2f debug maelstrom` in the fight and send the lines. In Tweaks the box "Count the stacks up to 5" turns the count off. Report whether the count works in combat.
- **5.174 BiZMe! in combat and prices (unreleased, 2026-12-10, after 5.172):** open the BiZMe! tab and start a fight (loot or a bag change during it): the list stays as it was, it does not switch to the "not in combat" line. After the fight it refreshes by itself. The price line at the bottom still names your own region and faction after a reload.

- **5.173 BiZMe! item links (unreleased, 2026-12-10, after 5.170):** Shift-click a row: the suggested item's link goes into the chat box (open or not), so you can send it. Shift-click the "FMB's best for this slot" line: that item's link. Ctrl-click a row: the dressing room shows the item on your character. A plain click does nothing. Hovering shows "Shift-click: link it in chat. Ctrl-click: try it on."

- **5.172 BiZMe! auction house prices (unreleased, 2026-12-10, after 5.170):** the line at the bottom of the tab says "Prices from AHledger (Normal Alliance EU, <date>)" (or Horde, or US). A bind-on-equip upgrade under both caps shows the chip "Auction house" and "Auction house, about Xg"; compare the price with the auction house. Move the gold slider below that price: the row changes. With little gold on you, an affordable-by-cap item shows greyed (icon grey, "more than you should spend now"). Reload: both sliders keep their values.

- **5.171 BiZMe! route details (unreleased, 2026-12-10, after 5.170):** accept a quest that FMB lists a reward for: its row's chip says "In your quest log". Stand in the zone of a quest giver FMB lists: "On your route". A row whose source line ends "(FMB replaces it by level N)" is one FMB drops soon; among equally easy items it comes last. With two empty ring or trinket slots (or two equal choices), the two rows never suggest the same item.

- **5.169 BiZMe! tab without ForeverMyBIS (unreleased, 2026-12-10):** with FMB not installed, open `/r2f bizme`. The tab strip shows seven tabs (BiZMe! between Training and PvP, all labels readable), and the page says "Install ForeverMyBIS to use this tab" with no Lua error. Then install FMB but untick it at character select: the page says it is turned off.

- **5.170 BiZMe! tab with ForeverMyBIS (unreleased, 2026-12-10):** with FMB installed, open `/r2f bizme` (or the tab). The header shows your spec ("from talents" or "chosen in FMB"), level and FMB version. Every slot has a row: an item with icon, how to get it, an effort chip, and "FMB's best for this slot". Check that a suggestion is never worse than what you wear (compare with `/fmb`), raid and rep items never appear, and a quest whose giver is in your zone shows "On your route". Hover a row: item tooltip. Untick Quests / Dungeons: the rows change. Press Pin on a quest or dungeon row: the arrow points at the giver or the entrance; in combat Pin refuses. Swap an item, loot something, accept a quest: the list follows within a second. Tell me any row that looks wrong (slot, item, what it said).

- **5.168 Saved-file cleanup (unreleased, 2026-12-09, review finding 4; back up first with `python addon/tools/backup_wtf.py`):** log in once and `/reload`. Nothing visibly changes: your settings, reminders, window and bar positions, saved builds and macros are all as before. Afterwards `WTF\Account\<name>\SavedVariables\RoadToForever.lua` should be about 500 KB smaller and contain no `recorder`, `bizQuality`, `bizProbe` (and `talentDump` only if you ran that command in the last week). Tell me if anything you had is missing.

- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.144 New install defaults (phase 8, unreleased, needs a character that never logged in, or the addon data moved away with the game closed):** a new profile should show no reminders at all and play no proc sound. When you switch some on, they should sit in a row below the character, and the Shaman procs one above the other above the centre; nothing off screen or on top of each other. A profile that already exists must keep every place and every setting exactly as it was (check one of your own: icons did not move).


## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish)
