# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
The looks (Home > Theme > "Open the gallery") were checked by the owner on 2026-11-09: "the themes look good". Only report a look that breaks on a tab you open.

- **5.103 Gear tab on each look (unreleased, pilot of the theme redesign, 2026-11-22):** open Gear (Mr.BiZ) and go through the looks in the gallery (Home > Theme). Frost & Void, Obsidian Night, Gnomish Workshop and Azeroth Reforged now draw a card behind the paper doll + filters and another behind the slot list on the right; Classic, Ember & Iron and Scribe's Tome stay as they were. Check for each look: do the cards sit behind the doll and the list (nothing sticks out of the window, no slot or text half outside a card), is the text readable on them, and do the Wishlist / Next upgrades / Set views still look fine. Send a screenshot of any look that is off, with its name.

- **5.104 Maelstrom Weapon warning (unreleased):** on a Shaman with the talent, fight until the buff has 5 stacks: an icon with "MAELSTROM x5!" should appear above the middle of the screen, with one raid warning sound, and vanish when you cast Lightning Bolt. If nothing appears, type `/r2f debug maelstrom` while still in the fight with stacks up and send the line. Tweaks > Class icons (or `/r2f maelstrom lock`) unlocks it for moving.

- **5.105 Maelstrom Weapon in combat (unreleased, 2026-12-02):** all four ways of reading the buff are hidden in combat (owner debug output). A fifth reads Lightning Bolt cast time: instant means 5 stacks. In a fight, does the icon appear at 5 stacks now (and vanish after you cast)? If not, `/r2f debug maelstrom` in combat with 5 stacks, send all lines.

- **5.106 Weapon imbue reminder (unreleased, 2026-12-02):** on a Shaman with a weapon equipped, remove the imbue (or wait for it to run out): a red "No imbue" icon should appear above the screen centre, in and out of combat; cast Windfury / Rockbiter / Frostbrand / Flametongue Weapon and it disappears. It stays quiet when mounted or dead. Reminders tab (or `/r2f imbue lock`) unlocks it for moving. Main hand only.

## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish) · 13.9 Druid Starsurge / Sunfire / Starfall / Lacerate macros · 13.11 Dire Bear Form at 40 · 14.1 Hunter Strider Kick · 14.2 Paladin Twist of Light seal swap · 14.4 Shaman Elemental Mastery
