# Road to Forever changelog

## 0.100.5 (2026-12-22)
- New command `/r2f honor fix <points>`: takes rank points that were booked twice off today, this week and the newest "something else" line, and keeps your matches (for the +1,350 that 0.100.3 booked, `/r2f honor fix 600`).

## 0.100.4 (2026-12-22)
- PvP tab: passing a rank no longer books too many rank points (the game reports the new rank a moment before the points into it, so the total read too high; it is now read half a second later). A quest reward that arrives just before the turn-in is credited to the quest. Big numbers have thousands separators; a single-line Next text sits in the middle of its box; the rank 14 estimate note fits on one line. Counters that went wrong before this: `/r2f honor reset`.

## 0.100.3 (2026-12-22)
- PvP tab, Standing, redrawn after a design review: the rank is the headline (crest, "Rank 4" in large type, points to go, the bar), the Next box has the gold frame and says when a turn-in ranks you up ("You reach rank 5, with 495 / 1,500 toward rank 6"), the part a finished weekly adds is green, the cards have big numbers in a face whose digits cannot be mistaken for letters, and the bars have more room. The tracking box moved to the button row.
- Battlegrounds: the notes follow the last row; "more than a win" is only said once a win is recorded. Alterac Valley: "Left to Exalted" and "Matches left" go away once there is nothing left, 0 reputation shows as "-", and the averages are named reputation.

## 0.100.2 (2026-12-22)
- PvP tab: killing blows and deaths are read from the scoreboard in more ways (the new records and the old rows, names with the realm), and the board is asked for when a match ends. New `/r2f debug honorprobe score` shows what the client gives.
- Standing: the first bar says "Rank 2 to rank 3: 155 to go"; the road to rank 14 says in which week the weekly cap reaches it, and its estimate uses only matches that paid rank points (three needed).
- A match you leave early is listed in "Did it count?" (not in the averages). Quest rewards turned in inside a battleground count as the quest's, not the match's. Turning the counter off and on no longer books what you earned in between. The old Alterac Valley counter is switched off when the new one takes over, so a match is printed once.

## 0.100.1 (2026-12-22)
- PvP tab: the chosen page button keeps its label when the mouse is over it, a lost match is red in "Did it count?", the bars have more room between them, the Battlegrounds columns no longer touch, and the "battlegrounds left to rank 14" line counts a finished weekly quest.

## 0.100.0 (2026-12-22)
- The PvP tab now tracks honor and rank points. Standing shows your rank, the weekly cap, the road to rank 14, honor, today, this week and what counted; Battlegrounds shows averages and honor an hour per battleground; Matches lists your last matches. The Alterac Valley counter is kept on its own page.
- New box on the Tweaks page: "Count my matches on this character" (off by default; on if you had the Alterac counter on). New commands: `/r2f honor` and `/r2f honor reset`.

## 0.99.3 (2026-12-21)
- `/r2f debug honorprobe` also reads the Rank Points currency, and its watch log shows it next to honor and rank. It only reads; nothing else changes in game.

## 0.99.2 (2026-12-21)
- `/r2f debug honorprobe` now also prints what each PvP quest in your log pays and asks (currencies, reputation, money, experience, objectives). It only reads; nothing else changes in game.

## 0.99.1 (2026-12-21)
- New troubleshooting tool for the coming honor tab: `/r2f debug honorprobe` prints what the game says about honor, rank points and the weekly cap, and `/r2f debug honorprobe watch` logs one battleground as it happens. It only reads; nothing else changes in game.

## 0.99.0 (2026-12-13)
- Shaman: the Maelstrom Weapon warning now counts your stacks (1/5 to 4/5) under the icon, also in a fight, where the count is worked out from your Lightning Bolt cast time. The box "Count the stacks up to 5" turns it off.
- New on the Bags page: "Hide the bag bar". The row of bag buttons goes away and B still opens your bags.

## 0.98.0 (2026-12-12)
- New BiZMe! tab (needs ForeverMyBIS): for every gear slot it shows an upgrade FMB suggests, how to get it and how hard that is, with auction house prices from AHledger for bind-on-equip items. Shift-click a row to link the item in chat, Ctrl-click to try it on in the dressing room.
- The list stays on screen during a fight and refreshes afterwards. Only your own region's and faction's prices are kept in memory.

## 0.97.0 (2026-12-10)
- Macros: no more Shift, Ctrl or Alt choices. Each spell has its own macro now (Lightning Bolt and Chain Lightning, Magma Totem and Fire Nova, every curse, every seal, ...). Only Warrior stance swapping and Druid form swapping keep their modifier keys.

## 0.96.1 (2026-12-10)
- No change in game. This release goes out with the site's new quick start pages for every class and the Water Walking and Water Breathing macro icons on the macros page.

## 0.96.0 (2026-12-09)
- Smaller saved file: the first time you log in, the loot/vendor recorder data from 0.67 to 0.90 and the old Mr.BiZ leftovers are removed from the saved file (about 240 KB for anyone who ran those versions). Your settings, places and macros are not touched. The talent dump from `/r2f debug talentdump` is now removed a week after it was taken.
- Auto turn-in no longer completes a quest that costs gold; the window stays open for you to click Complete. Item hand-ins and ordinary quests are completed by themselves as before.
- The "newer version" notice is gone. The addon can no longer tell you that a newer version exists, because nothing inside the game can check that, and it no longer sends your version to your guild or group. Check the releases page for updates. `/r2f update` is removed.
- Arrow to corpse when you die is off until you tick it (Tweaks > Arrow). If you already had it on, it stays on.
- New switch, Tweaks > Arrow: "Let other addons use this arrow" (off). Tick it if you want Questie and Books-on-map to send their waypoints to our arrow when TomTom is not installed.

## 0.95.0 (2026-12-08)

- New PvP tab: your Alterac Valley numbers (wins, losses, win rate, reputation, matches left to Exalted) and a list of your last matches.
- Quiet in battlegrounds: upkeep reminders and rare alerts no longer show in battlegrounds and arenas. Tick "Also in battlegrounds" on the Reminders page to get them back.
- Alterac Valley counter (Tweaks > Alerts, off until ticked): wins, losses, reputation per match and about how many matches are left to Exalted, per character. `/r2f av`.

## 0.94.5 (2026-12-08)
- Recommended builds follow the guides after the balance patch (Rogue, Hunter, Shaman, Feral tank).

## 0.94.4 (2026-12-08)
- Talent tooltips updated to the current numbers (Rogue, Hunter, Paladin, Druid, Shaman and Shadow Priest changes). No talent moved.
- Training: spells a class quest gives (Bear Form, Berserker Stance, Felhunter and others) are listed, marked "quest". They do not count in the train-now number or its cost.
- Macro Book: a spell you have not learned shows its real icon, greyed out.

## 0.94.3 (2026-12-08)
- Mail: each character in the list has an X to take it off; "Show removed" brings them back.
- Macros: the "Test in beta" labels are gone from the notes.

## 0.94.2 (2026-12-08)
- Talents: "Next point in this build" is hidden while your talents differ from the build and need a reset first. Nothing else changes.

## 0.94.1 (2026-12-07)
- Training: a Hide all button hides every listed spell at once; Show hidden brings them back. The title bar always shows the Road to Forever logo.

## 0.94.0 (2026-12-07)

- **Training is one tidy list:** what you can train now and what it costs against the money you carry, prices with coin icons, the heading of the block you are in stays at the top, "Later" is folded until you open it, and a small x hides a spell you do not want (it then leaves Home and the minimap line too; "Show hidden" brings it back).
- **Macros are easier to find:** the sections are named tabs along the top instead of icons on the side, 18 macros a page, two slot meters at the bottom, and the mouse wheel turns the page. A macro for a spell you have not learned shows a small padlock. A Restoration Shaman heal that was filed under Damage is now under healing.
- **Every window matches the look:** the question boxes, the name box, the copy and import boxes, the right-click menus and the bar for moving reminders all wear the Codex stone and bronze (Classic keeps the game's own look).
- **Softer motion, quiet by default:** windows, pages and the talent painting fade in, a talent you add flashes once and reminders pulse once when they appear. New settings: Interface sounds (off on a new install; a tick for each talent point) and Reduce motion. 
- **A new logo:** a stone disc with a bronze rim for the title bar and the minimap. The minimap logo gets a gold dot while you have a talent point to spend or a spell to train.
- A new install puts the waypoint arrow lower on the screen; saved places are never moved. Home has no empty band at the bottom and a full-width experience bar.

- **Move reminders:** `/r2f move` and a button on Tweaks > Reminders show every reminder that is on with its name; dragging snaps to an 8 px grid; Done keeps and locks, Revert goes back, Reset positions restores the defaults (after asking). Combat ends the mode by itself.
- **One icon style:** every reminder is the same 40 px slot with a thin frame whose colour says the state (red missing, amber running out, gold ready), outlined numbers; the colours and fonts come from the look.
- **New installs start quiet and tidy:** all reminders and sounds off; when switched on they sit in a centred row below the character and the Shaman procs are stacked above the centre. Saved positions and settings of existing profiles are never touched.
- Combat banner and flight timer wear the outlined serif face (the flight timer on a thin dark plate); the waypoint arrow's distance and place are outlined on a soft plate, and a "right-click to clear" line shows for the first three waypoints.
- **A lighter addon:** the textures are stored compressed, 13.0 MB down to 7.9 MB on disk, with the same pixels. The 3D arrow sheet went from 4.2 MB to 0.6 MB.
- `/r2f welcome` shows the first-login welcome again; on a new install the window opens again 3 seconds after login if the game closed it.
- Tweaks: Reset page folds the page's options again (on Reminders it switches them off), and the arrow preview is labelled.
- Tweaks: the rail sits in its own strip with a gold band on the chosen row, and the page has its own thin scroll bar (no more stray icons).
- **Tweaks has a rail:** plain text categories on the left with a count of what is on, full-width rows, options that unfold behind a chevron only while the feature is on, one Reminders list (group buffs as a grid of class crests and icons), a small Reset page button that asks first, and a live preview on the Arrow page.
- **Your spec shows:** in Codex each talent tree has its own painting. The tree with the most points leads, with a gold frame, a rim in the spec's colour and full brightness.
- The title bar wears your spec's sigil, the Home plate its painting, and the tab mark and plate edge your class colour.
- Talents: one line for tree points, spent, left and level; "Save current..." moved into Loadouts; Reset sits apart from Learn; a line says why Learn is greyed.
- Talent cells in Codex use our bronze slot: gold when partly filled, a green rank when maxed.
- **A new Home page:** your class, spec, level and experience; a card with what to train now (icons, cost, next level); a card with your next talent point; shortcuts to macros, waypoint and reminders.
- **All settings behind the cog:** look, combat, minimap, macros, alts, class setup, Reload UI and the profession export. The Setup tab is gone (five tabs now).
- The game's quick settings moved to Tweaks > Game.
- A new install opens Home once with a short welcome.
- Window size is 70 to 130% and background opacity 70 to 100%; older choices outside that move to the nearest value.
- The minimap tooltip shows what you can train and your next talent point.
- The "reached at level" line on Talents is easier to read.
- Fixed: the next talent point never appeared on Home, in the tooltip or after a level-up, because the followed build was not saved. A build you put on your own class's board is now followed. With talents the build does not use, Home says so.

## 0.93.0 (2026-12-05)

- **New look, Codex:** dark stone, leather and bronze with its own fonts, buttons, tabs, check boxes, sliders and frames. The main button of a page, ordinary buttons and reset or delete buttons now look different from each other. It replaces Azeroth Reforged.
- Everyone starts on Codex once after the update; Classic is one click away behind the cog and your choice is remembered.
- Classic: secondary buttons are greyed, so the main button stands out.
- Ordinary buttons are stone with a gold label; only removing, resetting, deleting and replacing are red (including Import while "Replace my library" is ticked).
- Our own close button in Codex.
- **A smaller window** (680 x 560) with the tabs along the top instead of a sidebar. It opens in the middle once after the update.
- **A settings page behind the cog:** look, size, opacity, Reload UI and what happens in a fight.
- **Combat:** the window now closes when a fight starts (can be switched off, or set to open again afterwards). Kept open, it fades and shows that changes are paused.
- The window never takes more than 85% of your screen's height.
- Known: the training lines on Home can still be cut off; that is the next step.

## 0.92.0 (2026-12-05)

- **Fixed:** switching from Azeroth Reforged back to Classic now brings back the game's own fonts.
- **Fixed:** Tweaks pages that fit no longer show an empty scroll bar.
- **Two looks:** Classic and Azeroth Reforged, switched with two buttons on Home. Obsidian Night, Ember & Iron, Frost & Void, Scribe's Tome, Gnomish Workshop and the "Choose a look" gallery are gone; if you used one, you now get Azeroth Reforged.
- **Waypoint arrow:** Gilded (default) and Flat. The other six looks are gone; a saved one becomes Gilded. Your arrow stays where you put it.
- **Smaller download:** the addon went from about 39 MB to under 8 MB unpacked.
- **Talents:** the page fits inside the window again (the bottom buttons no longer sit across the border). Right after login it says "Reading your talents..." and only turns red if the game still gives nothing after a few seconds.
- **Priest talents:** the addon can read them again, so the preview and "Learn this build" work. A stray copy of one talent in the game's data made the whole tree unreadable.
- **Tweaks:** the page and its scroll bar stay inside the window, the list is taller, and Alerts shows its text options beside the switches without scrolling.
- **Home:** the launch countdown is gone; an empty "Next talent point" heading no longer appears.
- Small tidying: outdated texts removed (the old plan command, best in slot, "BiZNav").

## 0.91.0 (2026-12-03)

- **Talents:** learning and the preview now take points in Wowhead's order for the recommended builds whose guide gives one; other builds work as before (deepest talents first).
- **Mr.BiZ is gone:** the Gear tab, upgrade arrows and item scores, the character-window panel and marks, the wishlist tracker and the loot recorder were removed; other addons do best-in-slot with better data. Your saved wishlists are left untouched. The waypoint arrow stays.

## 0.90.0 (2026-12-03)

- Macros: Elemental Shaman macros use Lightning Mastery, the Lava Burst macro is gone; Windfury, Wrack and Wild Growth texts corrected.

- **Macros:** many more per class (community macros from ForeverDB, 60.tools and foreverwow added to ours, repeats left out), and every class is now split into General plus one tab per spec.
- **Talents:** recommended builds are the site's current level 60 ones, named by spec; the level 30 builds are gone.
- **Shaman:** the Clearcasting warning fired on Maelstrom Weapon stacks in combat (its stand-in, Lightning Bolt's mana cost, drops 20% per stack). It now watches the shocks' cost, which Maelstrom Weapon does not change.

## 0.89.1 (2026-12-02)

- **Shaman:** new Clearcasting (Elemental Focus) warning, in and out of combat, with the raid warning sound (`Clearcasting.lua`, Reminders tab, `/r2f clearcasting`, `/r2f clearcasting lock`, `/r2f debug clearcasting`). Untested: written before the talent was available.

## 0.89.0 (2026-12-02)

- **Theme redesign, pilot on the Gear tab:** Frost & Void, Obsidian Night, Gnomish Workshop and Azeroth Reforged draw their card art behind the paper doll and the slot list (`Deco.TabPanel`); the other looks are unchanged. If it works, the same helper goes onto Talents, Macros and Tweaks.

- **Shaman:** the Maelstrom Weapon warning now also works in combat: the game hides buffs there, so at 5 stacks it is detected from Lightning Bolt turning instant (Nature's Swiftness looks the same).
- **Shaman:** new weapon imbue reminder: a "No imbue" icon when your main hand has no Windfury, Rockbiter, Frostbrand or Flametongue (`/r2f imbue`, `/r2f imbue lock`, Reminders tab).

## 0.88.1 (2026-11-22)

- **Flight timer:** ships with 72 learned flight times (`FlightData.lua`, from the owner's account), so those routes count down from the first flight on any account; your own learned time still wins.

## 0.88.0 (2026-11-22)

- **Macros:** three new macros; removed the universal Smart target enemy, Assist mouseover / friendly target, Clear dead target and the whole Focus group (class macros with focus stay).
- **Internal:** shared `R2F.Util.isSecret` (new `Util.lua`) replaces eight private copies.
- **Removed the launch planner (2026-11-17):** the Plan tab, Follow the plan, Duo progress, the route log (`/r2f route`, `/r2f plan`), the quest weapons on the plan and the "Arrow follows the plan" tweak. BiZNav and the map lookup stay (`Waypoint.lua`). Home's plan card is now a "Gear upgrades" card that opens Mr.BiZ.
- **Mr.BiZ, Next upgrades (new view):** per slot the best pick you can get now that beats what you wear by 5% or more, ranked by gain, with where it comes from, how long it stays on the list and the owner's carry rule (no trip for a pick replaced within 10 levels, 5 when its source is in the zone you stand in). Picks out of reach are listed with the reason (source unknown, PvP rank, other faction, quest or skill level, replaced soon). Items you already own are left out. New file `BiZMe.lua`.
- **BiZNav answers to `/way`** (web coordinate links) when no other addon, such as TomTom, owns it; also `/way #<mapId> x y [label]` and `/way reset`. The right-click menu now names ThreatMaster's `/threatmaster` (its `/tm` clashed with the game's target marker).
- **Wishlist tracker (Tweaks > Bags, off until ticked):** a small movable list of the wished items you do not own yet; a click points the BiZNav arrow at the source. New file `WishTracker.lua`.
- **Minimap menu, Tracking foldout:** the right-click menu gets a "Tracking" foldout with the Track spells the character knows (Hunter: Beasts, Hidden, Humanoids, Elementals, Undead, ...); a click switches the minimap tracking.
- **Character window upgrades panel (Tweaks > Bags, off until ticked):** a read-only panel docked on the right edge of the Character window listing the Next upgrades; a click points the arrow. New file `CharPanel.lua`.
- **Quick settings: Keep colour as a ghost** (`ffxDeath 0`, the game's death desaturation): no black-and-white screen while you run back as a ghost.
- **Fix, Rare finder:** it no longer calls the restricted SetRaidTarget (the skull on a rare), which made the game show an "action blocked" popup naming Road to Forever. The alert and sound stay.
- **Viewing as:** pick yourself, a saved character, or "Inspect my target" (a player within range, out of combat: their worn gear is read and saved as a dated profile). The upgrades view then compares against their gear.
- **Guide me:** points the BiZNav arrow at the next upgrade that has a known place, one after the other.
- **Item tooltips:** a line says where the item ranks on your spec's list for the level in the tab ("Bizzer for Beast Mastery (Head), on the list for 12 more levels"). Same switch as the upgrade arrows.
- **BiZ code:** `R2FB1:<spec>:<level>:<wishlist>`: "Share as a BiZ code" in the wishlist view; Import and the site's "Paste" read it (the site's "Copy this set" writes one).
- **Data:** places for dungeon entrances, vendors, quest givers and profession trainers (BiZNav / Alt + click on far more picks: level-60 picks that can point the arrow 12 -> 195 of 433), 288 picks that were "source not known yet" now have a source (QuestieDB, the game's vendor table, ForeverMyBis, ForeverDungeonJournal); credits on the page.
- **Character slot marks (new Tweak, off until ticked):** green / yellow squares on the Character window's gear slots for the Mr.BiZ pick and the next two picks, a green arrow where an upgrade waits. New file `CharMarks.lua`.
- **Wishlist:** items you already own are marked "you have it".
- **Recorder:** a vendor window now also notes the map spot where you stood (about where the vendor is); `bis/tools/recorder_import.py` carries it and `questie_places.py` turns it into a place for vendors nobody else lists.
- **Debug probes:** `/r2f debug ej`, `mem`, `inspect` (read-only research tools).

## 0.87.3 (2026-11-13)

- **`/r2f talentcheck`:** an arrow the game lists backwards as well as forwards (Hunter: Bestial Wrath -> Intimidation next to Intimidation -> Bestial Wrath) is no longer a difference: both talents would need the other, so it is not a real prerequisite. It is shown as a note.

## 0.87.2 (2026-11-13)

- **`/r2f talentcheck` (new, read-only):** compares your class's talent tree in the game with the Road to Forever data: names, max ranks, rows and columns, and the prerequisite arrows. It prints "matches" or the exact differences (the game is right, our data is stale there) and keeps them in the saved file (`talentCheck`).
- **Talents tab fix (Hunter):** the game keeps a few talents parked far off the tree grid (Hunter: a second Lightning Reflexes and Improved Serpent Sting), which made the tree unreadable. They are now skipped (and named by `/r2f talentcheck`).

## 0.87.1 (2026-11-13)

- **`/r2f debug talentdump` (new, read-only):** saves the game's own talent tree for your class (every node: name, spell id, ranks, position, prerequisite edges, conditions, the tree's point currency, and the list of fields the game exposes) into the saved file, key `talentDump`. Run it once per class (not in combat, a few seconds after login), `/reload`, and send `WTF\Account\<name>\SavedVariables\RoadToForever.lua`. It only reads; the talent check that compares the game with our data is built from what it shows.

## 0.87.0 (2026-11-12)

- **Tweaks > Alerts, Flight timer (new, off until ticked):** a countdown while you ride a flight path. The game gives no flight time, so the first flight on a route counts up and the time is saved when you land; every later flight on that route counts down.
- **Tweaks > Alerts, Rare finder (new, off until ticked):** a line on screen and a sound when a rare or rare-elite enemy shows on your minimap (with its map position when the game gives one) or comes into nameplate range, or you target or mouse over one, and the skull marker on it. The skull is only placed out of combat, alone or as leader / assist, and never over an existing marker.
- "Skip the NPC chat before shops" was already in Tweaks > Quests.

## 0.86.1 (2026-11-10)

- **Setup tab:** the page no longer starts over the window's top bar (it now uses the whole content area like Training and Home).

## 0.86.0 (2026-11-09)

- **Shorter minimap menu:** Open Road to Forever, Setup <class> (only a class that has a setup, with its Edit Mode layout, and only until the setup has run on that
  character; undoing it brings the entry back), the Damage meter and ThreatMaster ticks where they exist, and Reload UI. Macros, Talents, Lock button position,
  Hide minimap button, Undo last setup and the two general-settings entries left the menu (Lock and Hide are on Home).
- **New Setup tab** (sidebar group Character, after Gear): "This character" has Setup <class> (re-runnable), Undo last setup and a done / not run line;
  "All characters" has Save and Apply my general settings with a note on what is and is not included. The buttons grey out in combat.
- **Bug fix, Setup undo data was account wide:** another character could "Undo last setup" with the first character's data. It is now in the per-character
  save (`R2FCharDB.setupUndo`, plus `setupDone`); an old account-wide record is dropped silently, since it cannot be attributed to a character.

## 0.85.5 (2026-11-09)

- **Hunter aspect reminder:** the label ("No aspect", "Swap Hawk") is shorter and centred under the icon instead of running far out to its left.

## 0.85.4 (2026-11-09)

- **Combat banner error fixed:** in combat the game hands back health as a secret value, and the banner compared it ("attempt to compare local 'hp'"). Secret values are now treated as unknown and the comparison is guarded.

## 0.85.3 (2026-11-09)

- **Tweaks > Class icons:** the right column no longer sticks out past the window's right edge.

## 0.85.2 (2026-11-09)

- **Tweaks > Class icons:** the right column was cut off at the window's edge; the page's scroll area is now wide enough to show both columns.

## 0.85.1 (2026-11-09)

- **Mr.BiZ:** the Classic / Client tag no longer overlaps the rank text; it now sits on the rank line.
- **Tweaks > Class icons:** the right column starts further right, so long labels in the left column no longer run into it.

## 0.85.0 (2026-11-09)

- **Mr.BiZ now shows the best in slot for your level, not only level 30.** Every class and spec has picks for every level from 10 to 60, refreshed from ForeverDB's live data (game build 1.60.1.70862). The Gear tab follows your own level; step another level with - and + next to the Wishlist button, and click the number to come back to yours. Empty slots say when the first pick comes.
- **Enchants by level:** at level 40 and up a slot shows ForeverDB's enchant for that level; up to 39 the Professions page list (with 2nd and 3rd best) stays. The item tooltip's Mr.BiZ enchant line is quiet above 39 instead of naming a level 30 enchant.
- **Weapons along your route** now compare against the picks for the level of each step.

## 0.84.3 (2026-11-09)

- **Mage "Remove Curse" macro fixed:** the Mage spell is Remove Lesser Curse, so the old macro did nothing. Update the macro from the Macros tab.
- **Setup stops if a fight starts while it places a button**, and a spell with an unknown id in the Training tab now shows its name and cost instead of an empty tooltip.
- **Saved loadouts can no longer end up with the same id** after a delete, and the "verify in beta" note on the shopping list now says "verify in game".
- **Waypoint arrow stand-in for TomTom** (only when TomTom itself is not installed) now also answers the other calls addons make on TomTom (set or clear the arrow, add a map-floor waypoint, check a waypoint), so an addon that finds it can no longer raise an error.
- **README** now lists everything the addon changes (Setup and General settings), the Training tab and the aspect reminder.

## 0.84.2 (2026-11-08)

- **Rebuilt talent builds now come from RankedBoost's recommended builds** (game build 1.60.1.70790, updated 4 Nov) instead of the most-used builds: 23 builds (Mage, Rogue, Druid, Shaman, Hunter, Paladin level 30 and level 60, Warrior Fury 60) with the full 51 points at level 60 and the first 21 points of the matching build at level 30. Level 60 Mage Frost, Druid Restoration and Warrior Fury are complete again. RankedBoost lists a few ranks above the live maximum (Rogue Lethality 5 and Seal Fate 5): they were capped for Assassination 30, and level 60 Combat Rogue kept its earlier build because RankedBoost's version does not hold together once Lethality is capped.

## 0.84.1 (2026-11-08)

- **Training tab uses the whole window:** wider rows and a taller list, so more levels show without scrolling.

## 0.84.0 (2026-11-07)

- **Recommended builds follow the new talent trees** (Wowhead's data after the 3-4 Nov hotfixes): 23 of the 49 builds no longer fit and were rebuilt. Where a talent only changed name or moved tree, the build keeps its points; where its foundation is gone (Mage Arcane and Fire, most Rogue, Druid, Paladin, Hunter and Shaman builds) it now uses the most popular current build of that spec on talentsforever.com, cut to the same number of points for the level 30 ones. Level 60 Mage Frost has 46 points and Druid Restoration and Warrior Fury 50, because no complete popular build existed yet.
- **Training tab fills before you visit the trainer:** every spell your class trainer sells up to level 60 ships with the addon (from Wowhead Forever's ability lists); names, icons and tooltips come from the game by spell id. Prices marked ~ are estimates until you visit your trainer, which replaces them with the real price. Known spells (and lower ranks of known higher ranks) drop out of the lists.
- **Talent board in the game's own art:** node frames coloured by state (gold taken, green can take, grey-locked), the game's arrows (gold once the prerequisite is full), a painting behind each tree, a "next row in N" note per tree, a pulsing glow on the next point of the build, and hovering a talent lights what it needs and unlocks. A client without that art keeps the old look.

## 0.83.0 (2026-11-07)

- **Hunter aspect reminder** (Tweaks > Class icons, on by default): a red Hawk icon when no aspect is up, a gold "Swap to Hawk" icon while Aspect of the Cheetah or Pack is up in combat. Quiet when mounted, dead, feigning death, or before you learn an aspect. `/r2f aspect` and `/r2f aspect lock`.
- **Training tab** (Character group): every spell your class trainer teaches next, up to level 60, as spellbook slots with icon, rank and cost: Train now, Next level, then each later level. Hover for the trainer's tooltip. It fills from your class trainer visits (tick Unavailable there to include later spells); older saved entries show a question mark until you visit the trainer again.
- **Combat banner with a pet:** "Entering Combat" no longer shows the moment the pet is sent in; it waits until the fight is real (up to 4 seconds). A flag that ends before anything happens shows nothing.

- **`/r2f setup show`** offers Setup Hunter / Setup Druid in the minimap menu and the help lines even without the Edit Mode layout (the setup then skips its layout step); run it again to turn that off. Why: the Forever release client keeps Edit Mode layouts on the server, so the beta's "Hunter" layout cannot be restored by copying files (the game replaces the restored file with the server's empty copy at login, found 2026-11-05).
- **Duo progress:** two buttons on the Plan tab under the preview row. "Copy my progress" shows a string (your plan, level and ticked steps; no character name) to send to your partner. "Compare with partner" takes theirs and shows both levels, the level gap, how many steps you share and the steps only one of you has done. The Launch plan page on the site makes and reads the same string (`R2FP1:`). Read-only: nothing is written to the game or to your ticks. The plan list moved down one row to make room.

## 0.82.0 (2026-10-25)

- **Follow the plan** (new switch on the Plan tab, off by default): a step ticks itself when all its quests are turned in, or when your level reaches its level. It catches up when you switch it on and when you log in. Your own ticks always stay, and a step you untick by hand is left alone. Steps without quests stay manual.
- **The Zephras Isle route has quest ids** for every Skyborne class: 14 new steps in the order we suggest (Coming of Age to the finale), plus the Hunter taming series, The Great Outdoors and the Dalaran quest on their existing steps. Each class gets its own class quest step. All of it comes from Wowhead's quest data and is marked unverified until we walk it at launch (TESTING 5.65).
- **Human and Night Elf starts** are in the plan: Northshire Valley and Elwynn Forest, and Shadowglen, Dolanaar and the boat to Auberdine.

## 0.81.0 (2026-10-24)

- **The Plan tab follows your race and class.** It reads them from the character you are logged in on (Alliance Human, Dwarf, Gnome, Night Elf or Skyborne, and your class) and shows that plan, for example "Alliance Skyborne Hunter". The four group plans are gone: every class levels as damage, and dungeon steps just say they need a group. Class steps (Hunter pet, Druid Bear Form, Warrior stance, Paladin, Shaman, Mage food, Rogue poisons) now show only to that class.
- **Preview another combination:** four small buttons under the title (Race, Class, 2 Hunters, My character) show any other plan. Weapon lines are only drawn for your own class, because their scores compare with your gear.
- **Horde characters** get a short message instead of an empty tab; Home says the plan is Alliance only.
- The class weapon table now comes with the weapon data (one copy, shared with the site). Waypoints are per race instead of per group plan.

## 0.80.1 (2026-10-21)

- **The swing timer is switched on by the setups and the general settings.** Setup Hunter and Setup Druid now turn on the game's "Enable Swing Timer" (Options > Advanced Options), and Undo puts it back. "My general settings" saves and applies it too. The addon does not know the setting's internal name, so it searches the game's list of settings for names containing "swing" and only touches ones that are plain on/off. `/r2f general swing` lists what it finds (send me that if the timer does not turn on).

## 0.80.0 (2026-10-21)

- **My general settings** (new): set one character up the way you like it, then right-click the minimap button > **Save my general settings** (or `/r2f general save`). On any other character, right-click > **Apply my general settings** (or `/r2f general apply`): it lists what it will do, asks, then sets the same game settings (camera, auto loot, names and nameplates, class colours, silhouette, raid frames, floating combat text, chat behaviour and more), switches on the same Action Bars, and sets up your chat windows (made if missing, with their message types and channels, font size, colour, locked) and the class colours on names in chat. The Combat Log window is never touched. Graphics, sound and the Edit Mode layouts (where the chat windows sit) are already shared by your account, and what is on the buttons stays per class (Setup Hunter / Setup Druid). `/r2f general clear` forgets the saved settings. Written without being able to try it in the game: see TESTING 5.68.

## 0.79.2 (2026-10-21)

- **The Paladin seal timer no longer jumps to 1800.** When the game hides your buffs (in a fight, or right as you cast), the timer counts down from its own guess, and that guess for a seal was 30 minutes instead of the real 30 seconds. It now starts from 30 seconds; whenever the game lets the addon read the buff, the real time is used as before.

## 0.79.1 (2026-10-21)

- **Cooldown numbers now work in combat.** In a fight the game hands addons the cooldown as a value they cannot read, so our own numbers went blank. The "Cooldown numbers on the buttons" box now turns on the game's own setting "Show Numbers for Cooldowns" (the game draws those itself, in combat too) and puts the old value back when you untick it. Our own numbers are only the fallback for a client without that setting (and stay blank in combat there). `/r2f debug bars` now also says whether the setting exists and how many cooldowns are unreadable.

## 0.79.0 (2026-10-21)

- **Tweaks > Action bars** (new page, all four boxes off until ticked): **Red when out of range** (a red veil over the icon while the spell cannot reach your target), **Red when you lack mana, rage or energy**, **Cooldown numbers on the buttons** (the seconds left as a number on the button: 2h, 5m, 12, then 3.4 under ten seconds, yellow under 5 s and red under 2 s; the global cooldown gets none) and **Bigger cooldown numbers**. It works on the main bar and every extra bar (Action Bars 2 to 8). The addon only reads the game's buttons and draws its own frames on top of them, so nothing of the game's is changed and it cannot taint. If you also see the game's own small cooldown numbers, turn off "Show Numbers for Cooldowns" in the game's options. `/r2f debug bars` prints what this client gives, for a bug report.

## 0.78.0 (2026-10-21)

- **Route log** (`/r2f route start [name]`, `/r2f route note <text>`, `/r2f route stop`, `/r2f route` for the status): off until you start it. While it records it writes down, in your own saved variables only, a timeline of your play: quests offered (by whom, where), accepted (quest level, objectives), objective progress (where a kill or item counted), handed in (xp, money) and abandoned; levels, zone changes and deaths; the NPCs you open a window with (quest giver, trainer, vendor, flight master, innkeeper); your own notes; and your position every ten seconds (the path you walked). Every record has the time since the start, your level and xp and the map position. It stores class and race, never your character name. A run that is on when you log out goes on at the next login. `python addon/tools/route_report.py` turns the saved file into a readable timeline, a quest table (with the quests each hand-in unlocked) and the path length per map.

## 0.77.2 (2026-10-21)

- **Setup Hunter / Setup Druid are now only offered to characters that have the matching Edit Mode layout saved** ("Hunter", "Warrior/Druid"). Everyone else sees no menu entry and no help lines for them, and `/r2f setup` just says the layout is missing. They are the owner's personal shortcuts; the README no longer describes them.

## 0.77.1 (2026-10-21)

- **Setup Druid sets the Druid's key bindings, for this character only.** The Warrior / Druid layout has its own bars (forms), so its keys differ from the account's: Q, E, F, CapsLock, the mouse wheel, Ctrl-1 to 5 and the rest now point at the Druid's buttons (59 bindings, taken from your Druid's own bindings file). It turns on "Character Specific Key Bindings" for that character, so your other characters keep the account keys. "Undo last setup" puts the old keys back.
- Setup Druid: your General macro is found under the name **atk** (it also still accepts "Attack"). The Hearthstone (both setups) is on bar 6 button **12**.

## 0.77.0 (2026-10-21)

- **"Setup Druid"** (minimap menu, or `/r2f setup druid`): the same one-click setup as the Hunter's (Action Bars 2 to 6, auto loot, raid frame options, the Edit Mode layout "Warrior/Druid", every button emptied first), with the Druid's buttons. Main bar: Attack (your own General macro) 2, Healing Touch 8, Regrowth 9, Rejuvenation 10, Moonfire 11, Wrath 12. Bar 3: the Teleport: Moonglade spell on button 4. Bar 4: Cat / Bear Form on 5. Bar 5: Thorns 3, Mark of the Wild 4.
- **Both setups (Hunter and Druid) now also place:** the racial spells Walk on Air (bar 2 button 7) and Read Ley Line (bar 2 button 10), taken from your spellbook; the Hearthstone from your bags (bar 6 button 11); and your own General macros Sit, Mark1 and Mark2 (bar 6 buttons 1, 2 and 3), found by name. Anything not found (not learned yet, not in your bags, no General macro of that name) is listed in the chat and its button left empty. "Undo last setup" empties these buttons too.

## 0.76.4 (2026-10-20)

- **Setup Hunter's reload button** now opens the chat line with `/reload` ready: press Enter. Calling the reload from our button after the setup was blocked by the game, so this uses the game's own chat code instead (the window's Reload UI button was never affected).
- **Launch plan:** the Waypoint button no longer overlaps the place text (after the wider tick boxes of 0.76.2), and the "Quest shopping list" button is as wide as its label and a little lower.
- **Ember & Iron:** the logo and the close button are clear of the corner rivets.
- **The "Choose a look" gallery closes together with the main window.**

## 0.76.3 (2026-10-20)

- **Talented perk switch** (Builds tab) now sits on the class row, right after the class name, so it can no longer touch the Load button in any look.
- **Frost & Void:** the group with Size, Opacity, Reload UI and the close button is smaller again and moved further in from the top right frame.

## 0.76.2 (2026-10-20)

- **More fixes from the 0.76.1 test:**
  - Obsidian Night: on Home the Share card is taller, so "Export professions" sits under its text. The Launch plan shopping list has more room between the switch and the quest name, and so do the step rows. The Talented perk switch on the Builds tab is clear of the Load button. The source switches under the doll on the Gear tab have more room between them.
  - Frost & Void and Scribe's Tome: the logo, the title and the Size / Opacity / Reload UI / close group are smaller and moved in from the frame (down and to the left), so nothing touches the top corners any more.
  - Azeroth Reforged (and any look after visiting Scribe's Tome): the sidebar headings JOURNEY / CHARACTER / UI no longer sit under the buttons; they go back to their own places when you leave the contents look.

## 0.76.1 (2026-10-19)

- **Fixes from the first test of 0.76.0:**
  - Obsidian Night and Gnomish Workshop: the Home cards in the lower rows sat above the window as blank boxes (they were placed upwards instead of downwards). They now sit under the countdown.
  - The window close button showed the picture of the look you came from; it now always matches the look in use.
  - The new looks are 40 px taller, so the buttons along the bottom of the Talents page (Reset, Save loadout, Loadouts, Recommended, Share, Learn this build) are inside the window. Pages in Ember & Iron, Frost & Void, Azeroth Reforged and Scribe's Tome start a little lower so the Tweaks tab buttons no longer touch the top bar.
  - Frost & Void: the group with Size, Opacity, Reload UI and the close button is smaller and fits its pill; the top right corner bracket is gone (it sat on the close button).
  - Scribe's Tome: no white glow over the contents line under the mouse.
  - **The "Choose a look" gallery now wears the look in use**: its frame, cards and text come from that look (a flat panel in its colours for Classic).

## 0.76.0 (2026-10-19)

- **Every look now has its own layout, not just its own colours.** Each theme sets its window width, its own close (X) button, where Size and Opacity live and how Home is laid out:
  - **Frost & Void:** a wider window, a round close button, and Home as glass cards with the countdown as a ring (days in the middle, hours and minutes under it).
  - **Ember & Iron:** a wide window with a 4 x 2 tile sidebar, a title card that follows the page and a "Window gauges" panel holding Size and Opacity; Home has the big countdown plate, then "Work orders" rows and the settings in two columns.
  - **Obsidian Night:** a wider window with a top bar, cards on Home (countdown in mono numbers with the minutes in teal, launch plan, training, share) and a footer strip with the version line.
  - **Azeroth Reforged:** a wider window with the ornate gold frame and a crest on top, big stone countdown boxes under "Forever launches in" on a nested gold-dashed Home panel.
- **Two new light themes:** **Scribe's Tome** (a leather-bound book: the sidebar is a table of contents with dotted leaders and page numbers, the countdown is three wax seals) and **Gnomish Workshop** (cream and chunky, coloured tabs along the top, coloured cards, digit boxes for the countdown and a sun mascot). Fonts: Cormorant Garamond, Baloo 2 and Nunito (bundled, free to use, licence files included).
- **"Choose a look" gallery:** the Theme button on Home opens a gallery of all looks with a picture each. Click a card to try it on your window; "Keep this look" keeps it, "Revert" (or eight seconds, or closing the gallery) goes back. "Surprise me" tries a random one.
- **Own close buttons** for every look except Classic; Size / Opacity no longer have tick marks outside Classic and Azeroth.
- **Setup Hunter: the reload prompt** now opens from a timer, which should stop "Interface action failed because of an AddOn" when you press "Reload now" (not yet confirmed in game).

## 0.75.3 (2026-10-19)

- **Setup Hunter asks to reload when it is done**, because the game only shows newly switched-on action bars after a reload. One click on "Reload now" (never in combat).

## 0.75.2 (2026-10-19)

- **Setup Hunter also turns on the raid frame options** "Display class colors", "Display power bars" and "Display pets" (Undo puts them back).
- **Setup Hunter empties every action button first** (main bar and Action Bars 2 to 8), so the macros always have free buttons. It is meant for a fresh character; the confirmation says so. Undo puts removed spells back, not other things.

## 0.75.1 (2026-10-19)

- **Setup Hunter: starting spells no longer block a button.** A spell sitting on one of the buttons the setup fills is lifted off so the macro can go there (Undo puts it back). Anything else on a button is still left alone.
- The Auto Shot macro now shows your equipped ranged weapon as its icon (`#showtooltip 18`).
- If the action bars are on but still hidden after the setup, chat tells you to type /reload.

## 0.75.0 (2026-10-19)

- **"Setup Hunter" on the minimap menu** (and `/r2f setup hunter`): one click to get a fresh Hunter ready. It first lists what it will do and asks. Then it turns Action Bars 2 to 6 on, turns auto loot on, switches to your Edit Mode layout called "Hunter", and puts macros on their buttons: Raptor Strike + Wing Clip on the main bar button 3, Auto Shot on bar 2 button 6, Serpent Sting on bar 2 button 5, Pet attack (mouseover / target of target) on bar 2 button 3, Pet follow on bar 2 button 9, Aspect of the Monkey on bar 5 button 2 and Aspect of the Hawk on bar 5 button 3. A button that already holds something is left alone and listed. It never changes your key bindings, it only tells you if the key on a button is not the one expected (E on bar 2 button 6, Q on button 5, 2 on the main bar's button 3). Macros of spells you have not learned yet show a ? until you learn them. Nothing runs in combat.
- **"Undo last setup"** appears on the menu afterwards and puts the bars, auto loot and layout back and empties the buttons it filled.
- New Hunter macros: Serpent Sting, Aspect of the Monkey, Aspect of the Hawk (always, not the Hawk / Cheetah one) and Pet follow (come back).

## 0.74.1 (2026-10-19)

- **Minimap button menu: ThreatMaster on and off.** A "ThreatMaster (/tm)" entry, ticked while its window is shown, next to the Damage meter one. It does exactly what typing /tm does. It only appears when the ThreatMaster addon is installed.

## 0.74.0 (2026-10-19)

- **Frost & Void is a full theme now:** a deep indigo window with faint stars and two soft glows (violet lower left, cyan upper right), rounded corners with the small corner brackets, glass-like panels behind the pages and for the countdown, and the sidebar as a chain of round orbs joined by a thin line (the open one glows cyan). Violet-to-blue primary buttons, round tick boxes, pill switches with a glowing pearl, and sliders that fill from violet to cyan. Font: Sora (bundled, free to use, licence file included). The window stays nearly solid at low opacity so the text stays readable.

## 0.73.0 (2026-10-18)

- **Obsidian Night is a full theme now, with a new layout:** the sidebar is replaced by a row of tabs under the top bar (Home, Launch plan, Builds, Gear, Macros, Tweaks, with a divider between the groups); the window is 44 px taller in this theme and the pages move up and sideways. Rounded dark frame, a card behind the pages, teal tabs with a glowing underline for the open one, teal switches, tick boxes, buttons and sliders, and the countdown on one dark plate. Fonts: Space Grotesk and JetBrains Mono (bundled, free to use, licence files included).
- Ember & Iron: the name of the open tile is paler so it reads on the orange glow.

## 0.72.1 (2026-10-18)

- Ember & Iron: the bright white line along the top edge of the window is now a faint highlight, and the Launch plan row on Home glows in the theme's colour (orange) when you point at it instead of yellow. Classic is unchanged.

## 0.72.0 (2026-10-18)

- **Ember & Iron is a full theme now:** a cut-corner steel frame with rivets, a steel panel with a glow of heat along the bottom edge, a darker plate behind the pages, the sidebar as a 2 x 3 grid of icon tiles (the open one glows orange) with short names (HOME, PLAN, TALENTS, GEAR, MACROS, TWEAKS), the launch countdown on one wide display plate, steel buttons (orange for the main one), orange switches and tick boxes, and sliders with a molten bead and an orange-to-amber fill. Fonts: Barlow Condensed, Barlow and Chakra Petch (bundled, free to use, licence files included).
- The group headings (Journey, Character, UI) are hidden in this theme because the tiles replace them. Everything else keeps working in all themes.

## 0.71.4 (2026-10-18)

- Azeroth Reforged: the gem on the sidebar buttons is smaller so long names (Builds & talents) no longer touch it, and the Theme button grows to fit its label.

## 0.71.3 (2026-10-18)

- **Tweaks page buttons fit their text.** With the Azeroth Reforged font the labels (Vendors & loot, Waypoint arrow) ran out of their buttons; each button is now as wide as its label and wraps to a second row if needed, in every theme.
- **Thinner sliders and a smaller knob** in Azeroth Reforged, closer to the design.
- A long window title (Road to Forever: Tweaks) shrinks to fit the banner.

## 0.71.2 (2026-10-18)

- **Azeroth Reforged artwork back to its true colours.** 0.71.1 darkened it to suit a brighter game setting. The artwork is made for the game's default Gamma (1.0); a higher Gamma in the game's graphics settings makes everything brighter, this window included. If it looks too bright, check Gamma (Esc > Options > Graphics, or `/console Gamma 1`).

## 0.71.1 (2026-10-18)

- **Azeroth Reforged looks darker, as in the design.** The game drew the artwork much brighter than the pictures (the browns came out about twice as bright), so the artwork is now darkened to compensate.
- The small green dots left over at the side of the switches are gone.
- **Every button in the addon's windows now uses the stone button art** in this theme (not only Reload UI and Theme), and "Export professions" is the gold call-to-action button.

## 0.71.0 (2026-10-18)

- **Azeroth Reforged, round 2 of the artwork.** Darker, stronger browns and gold as in the design; an icon on every sidebar button (white line icons, gold when selected); the group names JOURNEY / CHARACTER / UI as letter-spaced images with the fading line after them; the launch countdown is now three stone cards (days, hours, minutes) on Home with the date under them; switches, tick boxes and the Size / Opacity sliders (with the amber filled part) use the new art; buttons show a disabled look when off. Sidebar label colours follow the design (normal, hover, selected).
- Home: the Launch plan entry is narrower to make room for the countdown cards. All other themes keep a plain dark card.

## 0.70.1 (2026-10-18)

- **Home shows the launch countdown** again, top right ("FOREVER LAUNCHES IN 18d 01h 44m", counting down while the page is open; it says "Forever is live" after launch).
- **Sidebar grouped like the site and renamed:** Journey (Launch plan), Character (Builds & talents, Gear (Mr.BiZ)), UI (Macros, Tweaks).
- In Azeroth Reforged the Reload UI and Theme buttons use the button art too.

## 0.70.0 (2026-10-18)

- **Azeroth Reforged with real artwork.** The theme now uses image pieces made from the design: a stone-textured panel, a gold double frame with corner gems, the banner hanging over the top edge with the window title on it, stone sidebar buttons (normal, hover and selected, with a gem that lights up), the fading gold line after the group names, a darker inset behind the pages, and amber-pearl knobs with a dark groove on the Size and Opacity sliders. If an image is missing the earlier drawn look is used instead. Other themes and Classic are unchanged.

## 0.69.1 (2026-10-18)

- **Fix: the window failed to open in 0.69.0** with a Lua error in `Deco.lua` (the decoration asked a texture to create more textures, which the game does not allow). Fixed; the test stand-in for the game now refuses that call too, so it cannot slip through again.

## 0.69.0 (2026-10-18)

- **Azeroth Reforged now has its own look, not just colours.** Pick it under Home > Theme: a stone-coloured panel with a gold double frame line and round corner gems, a banner behind the window title, gradient stone buttons in the sidebar with a gem that lights up on the selected one, gold lines fading out after the group names, and a darker inset behind the pages. The text uses two bundled fonts, Cinzel for headings and Alegreya Sans for the rest (both under the SIL Open Font License, licence files included). If the game cannot load a font it keeps its own. The other themes and Classic are unchanged.

## 0.68.2 (2026-10-18)

- **Corpse arrow fix.** After you died and released, the arrow to your corpse could stay away: a ghost often wakes at a graveyard in another zone, where the zone's own map does not know the corpse. The arrow now also asks the maps above it, tries again for a few seconds after you release, and asks again when you enter a new zone as a ghost. `/r2f debug corpse` prints what the arrow can see (run it as a ghost if it still does not show).

## 0.68.1 (2026-10-18)

- **Themes now colour the text too.** The grey, white and gold text on every page, the dark boxes behind menus and edit fields, the Size and Opacity slider knobs, the Reload UI button and the Theme button all follow the chosen theme. Classic looks exactly as before (same colours, checked by a test).

## 0.68.0 (2026-10-17)

- **Themes for the window.** Home has a new **Theme** button next to Minimap with four more looks besides Classic (the one you have now, still the default): Azeroth Reforged, Obsidian Night, Ember & Iron and Frost & Void. The panel, sidebar, divider line, frame line, title, selected tab and the switches change at once, no reload needed, and your choice is remembered. Frost & Void keeps the panel nearly solid so text stays readable. Only this window changes, nothing of the game's own interface.

## 0.67.0 (2026-10-17)

- **New: the recorder.** While you play, the addon writes down which creatures dropped which items, what vendors sell and what quests give as rewards, in your own saved variables. It only reads what the game's windows already show and sends nothing anywhere. It lets us fill in where Forever-new items come from for Mr.BiZ. `/r2f record` shows the counts, `/r2f record off` switches it off, `/r2f record on` back on.

## 0.66.10 (2026-10-17)

- **Seal timer no longer sticks on the first seal** when you swap seals fast in a fight: each cast now restarts the timer (30 minutes) with the new seal's own icon, even if the game hides your buffs.
- **Slice and Dice timer now shows in combat** when you cast it in the fight: it counts from the cast (6 seconds + 3 per combo point, marked "~") with its own icon.

## 0.66.9 (2026-10-17)

- **Fix: the shopping list click no longer triggers "RoadToForever has been blocked from an action".** 0.66.8 called the game's clipboard function, which only Blizzard's own UI may use. A click is back to opening the small copy box (Ctrl+C, then paste).

## 0.66.8 (2026-10-17)

- **Quest shopping list: one click copies the item name** straight to the clipboard (a chat line confirms it); paste it into the auction house search with Ctrl+V. Shift + click opens the small copy box instead, which also opens if the game refuses the copy.

## 0.66.7 (2026-10-17)

- **Quest shopping list: click an item to copy its name.** Each item is its own line; a click opens a small box with just the name selected (no number). Press Ctrl+C and paste it into the auction house search.
- **Forever has no runes** (those were Season of Discovery). The Druid macros for Starsurge, Sunfire, Starfall and Lacerate now say they are Forever's own spells, and the Strider Kick macro says it is a Hunter talent. Five macros for spells that Forever does not have (Skull Bash, Survival Instincts, Lifebloom, Nourish) are gone from the macro set.
- The Plan arrow knows the Shaper's Terrace entrance (Un'Goro Crater).

## 0.66.6 (2026-10-17)

- **New quick setting on Home: "No weather (rain, snow, dust)"** turns the weather particles off (the game's `weatherDensity 0`); untick it to get the game's own setting back.
- **Mr.BiZ best-in-slot lists refreshed** to the latest beta data: 31 best picks changed and many sources are more exact.
- **Rogues:** the Plan tab's "Weapon:" lines now count one-handed axes (Forever lets Rogues use them).

## 0.66.5 (2026-10-17)

- **Recommended builds follow the game's changed talent trees.** The game's talent trees changed (some talents renamed, removed or moved), so many recommended builds would have opened wrong or empty. All of them are rebuilt for the new trees. Where a removed talent freed a point, a nearby talent got it; check your class's build in the beta.
- **Combat banner** moved to Tweaks > Class icons: you can now change its size and drag it where you want it.
- Fixed: "Hide Blizzard's alert text" no longer prints the "type /reload" line at every login.

## 0.66.4 (2026-10-16)

- **Seal (Paladin) and Slice and Dice (Rogue) timers keep going in a fight.** If the game hides your buffs in combat, the timer now counts down from the last time it could read them and shows a "~" in front of the number ("~1750"); casting the seal or Slice and Dice again in the fight restarts it. A new `/r2f debug timers` shows what the timers can read (run it in a fight).
- **Combat banner** (Tweaks > Alerts, off by default): "Entering Combat" and "Leaving Combat" in big text near the top of the screen for a moment.
- The readme now says what the addon sends (your addon version, to your guild and group) and where the quest shopping list is.

## 0.66.3 (2026-10-16)

- **Plan tab: Quest shopping list.** A button at the top right swaps the launch-day steps for the quests whose items you can buy instead of farm, grouped by phase, with counts and a tick box per quest (saved per character). "Back to the steps" returns.
- **"No food" reminder** stays quiet on a flight path and in the six capitals.
- The old **click-it-yourself talent mode is gone**: Learn this build learns the points itself, and if the game ever refuses addon learning it says so in chat and you spend the points in Blizzard's window.

## 0.66.2 (2026-10-16)

- **Learn this build** no longer stops halfway on talents with several ranks: when the game answers "not yet" to the Apply step right after the previous point, the addon asks again a few times instead of giving up and switching to "click it yourself" mode.
- **Mail list:** characters that share a first name (for example "Anna Stormborn" and "Anna Ironfist") are both remembered now. Log in on each once after updating.
- **SkullMark** macro has its skull icon. New plan positions for the arrow: Zephras Isle start, the Skycutter, the Dalaran portal, Riverglades, Krol'dok Stronghold and Shen'dralas.
- New troubleshooting tool: `/r2f debug traits` (what the game answered to the last talent points).

## 0.66.1 (2026-10-15)

- Macros: **Raptor Strike + Wing Clip** is back as one Hunter button (the single Raptor Strike and Wing Clip buttons stay). New Paladin button **Judgement + Holy Strike** (Judgement first, Holy Strike after; marked "Test in beta" until it is tried in game).

## 0.66.0 (2026-10-15)

- **Seal timer (Paladin)** and **Slice and Dice timer (Rogue)**, like the Warrior stance icon: one framed icon with the seconds left on your active seal (it shows the seal's own picture) or on Slice and Dice. Tweaks > Class icons has a section for each: show on or off, lock, size, and drag it where you want it while unlocked. Hidden while the buff is off. If the game hides your buffs (in combat, in some places) the icon stays quiet instead of guessing.

## 0.65.2 (2026-10-15)

- Fixed: the Training lines on Home showed a spell twice, for example "Blessing of Wisdom (Rank 1), Blessing of Wisdom" or "Entangling Roots (Rank 2), Entangling Roots". An older saved line without a rank is now hidden next to the ranked one, and a visit to your class trainer cleans it up for good.

## 0.65.1 (2026-10-15)

- Housekeeping: two unused arrow picture files (the flat plate and slab looks) are no longer shipped, so the download is a little smaller. Nothing changes in game.

## 0.65.0 (2026-10-15)

- **New standard settings.** A fresh install now starts with the owner's own setup: icon layout, positions, sizes and locks (Repair, Pet and Rested XP icons start hidden, the others shown), the gilded small arrow, thick combat text outline, the Talented perk display on, Thorns off in the group buff reminder, the minimap button at the bottom. The Gameplay features (auto sell, quest automation, bags, chat...) still start OFF so players switch on what they want; the "No food" notice is off until ticked. Players who already have the addon keep their own settings.

## 0.64.4 (2026-10-15)

- Food buff: the "No food" notice is now plain red text only, without the food icon or its frame. (While the icon is unlocked to move it, the icon shows so you can find and drag it.)

## 0.64.3 (2026-10-15)

- Food buff: nothing is shown while you are fed (no icon, no timer). Only when the buff is gone, and only if you turned on "Show \"No food\" when I am not fed" (Tweaks > Class icons), the red "No food" notice appears. Off by default.

## 0.64.2 (2026-10-15)

- Fixed: the Food buff section did not show on Tweaks > Class icons (the page only listed buffs you must learn a spell for). It is there for every character now.
- The newer-version line in chat now reads "a new version is out: x (you have y), get it @ github.com/nobody174/wow-forever/releases".

## 0.64.1 (2026-10-15)

- **Newer version notice.** The addon cannot look on the internet, so copies of it tell each other their version (guild, party, raid: a few bytes at login and when your group changes). If someone around you has a newer one, chat says so once and Home shows "Update available". `/r2f update` shows what it knows. Tweaks > Chat & screen has a box to switch it off.
- **Food buff countdown** (Tweaks > Class icons, left): any "Well Fed" food buff (all stat foods now also give +5% experience from kills) counts down in minutes. Optional: "Show \"No food\" when I am not fed".
- The launch plan arrow knows more exact spots: Stormwind Harbor boat, the Dalaran entrance, the Drowned City, Steamwheedle Port, Mount Hyjal and the Blackmaw Hold gate.

## 0.64.0 (2026-10-15)

- New reminder icon: **Rested XP** (Tweaks > Class icons, left column, every class): how much rested experience you have as a percentage of a level (up to 150%). Gold while you have some, hidden when you have none. `/r2f rested`.

## 0.63.2 (2026-10-15)

- Tweaks > Class icons is in two columns: gear repair, Walk on Air and tracking on the left, the class icons and the missing group buffs on the right, so the page is shorter.

## 0.63.1 (2026-10-15)

- Macro Book: the Druid side tabs have their own icons now: Feral = a bear, Balance = a falling star (they were both the plain book). Restoration and the class tab are unchanged, Universal stays the book.
- Minimap button right-click menu: a "Damage meter (Blizzard)" tick box that switches the game's own damage meter on and off (it flips the game's setting, nothing else).

## 0.63.0 (2026-10-15)

- Tweaks is split into more pages: **Alerts**, **Waypoint arrow** (follow the plan, arrow to corpse, size, the eight looks) and **Class icons** (all the icon reminders). The page buttons sit in two rows.
- New **Walk on Air countdown** (Tweaks > Class icons, for characters that have the Skyborne racial): a big timer icon with the seconds left while the buff is on you. Move, resize or lock it like the other icons.
- Talent pick order now goes deepest first: it reaches the deepest talent the build asks for as early as it can (5 points per row), main tree first, a dip into another tree last. This is what the `<` `>` stepper and "Next point" use.
- Macros: the three Charge macros use plain `Charge` again (it takes the highest rank you know). Every "cooldown + spell" button (Shield Block + Revenge, Inner Focus + Greater Heal, ...) now says in its note that it does nothing while the first spell is on cooldown.
- Site: every build card has a "+5 points" switch for the Talented legacy perk (the same setting as the switch at the top of the page).

## 0.62.1 (2026-10-15)

- The Recommended menu on the Talents tab will list the group's picks (the ones published on the site's Saved builds > Group picks) once there are any: they are baked into each release. There are none yet.

## 0.62.0 (2026-10-15)

- Talents tab > Loadouts: the first entry, "My current talents (start from here)", puts your real talents on the board so you can build on them.
- New reminder icon: **gear repair**. Shows the worst piece of equipment in percent and turns red under a level you choose (default 25%). Hidden while your gear is fine. Settings: Tweaks > Alerts & HUD (Icons for your class), or `/r2f repair`.
- New reminder icon: **pet** (Hunters and Warlocks): "No pet", "Dead" or "Unhappy" (Hunter pets), quiet while you are mounted or dead yourself. `/r2f pet`.

## 0.61.0 (2026-10-15)

- The 3D arrows now point INTO the scene: the picture is seen from behind and above with a wide lens, so an arrow that points straight ahead recedes (the tail end is bigger than the tip), one pointing at you grows toward you, and sideways ones lie on the ground. Before, they were seen almost from above, so ahead looked like "up the screen". All looks (Gold dart, Stone arrow, Block, Needle) are rendered again this way.
- Gilded, Plate and Stone slab are now laid on the ground and rendered the same way, so they point into the scene too. The Flat look is still the plain flat dart.

## 0.60.0 (2026-10-15)

- Three painted looks for the waypoint arrow, in the Warcraft hand-painted style: **Gilded** (a golden arrow with fletching), **Plate** (a riveted gold signpost arrow) and **Stone slab** (a stone arrow with feathers). They turn like the flat dart. The picker now has three rows.

## 0.59.0 (2026-10-15)

- Two more looks for the waypoint arrow in Tweaks > Alerts & HUD > "Waypoint arrow look": **Block** (a thick orange signpost arrow) and **Needle** (a compass needle, red at the pointing end). Both are our own designs, like the others.

## 0.58.0 (2026-10-14)

- The 3D arrow has a stone head now (a chipped flint point lashed on with sinew) and feathers made of single barbs, so the tail looks feathery.
- Pick the arrow's look in Tweaks > Alerts & HUD > "Waypoint arrow look": Flat (the original dart), Gold dart (the earlier 3D look) or Stone arrow (new default). This replaces the "3D arrow" tick box.

## 0.57.1 (2026-10-14)

- The import line in chat now says what changed: "imported 61 macros: 0 new, 0 updated, 61 unchanged."
- Home: "Next talent point" has its own heading and the line is gold, so it is no longer easy to overlook.
- Talents tab: more room (the window is 28 px taller); "Next point in this build" has a line of its own under the level line.
- Mr.BiZ doll: hovering a slot no longer shows a second enchant line (the item tooltip's Mr.BiZ line is the one).

## 0.57.0 (2026-10-14)

- The 3D waypoint arrow (Tweaks > Alerts & HUD > 3D arrow) is now a real arrow, the kind you shoot: a wooden shaft, a gold barbed head and red and cream feathers at the tail, with a dark outline under it so it reads on any ground. Small / Medium / Large work as before.

## 0.56.3 (2026-10-14)

- Mr.BiZ tab: hovering a gear slot on the doll now also shows the slot's best enchant, in pink, under the item. The enchant lines in an opened slot are pink too, matching the item tooltip.

## 0.56.2 (2026-10-14)

- "Next talent point: X (point n, level L)" now also shows on Home (right column, under Training) and in chat after each level-up, following the build you last put on the Talents board on this character.

## 0.56.1 (2026-10-14)

- Hunter and Rogue macros that stopped at the first spell they could not cast are split into one button per spell: Hunter "Raptor Strike" and "Wing Clip" (was Raptor Strike + Wing Clip), Survival "Raptor Strike", "Mongoose Bite" and "Strider Kick" (was one melee button), Rogue "Sap" (was Pick Pocket + Sap; Pick Pocket keeps its own mouseover macro). Import the new string from the site: macros you already placed update in place; the old combined ones stay as they are until you remove them.

## 0.56.0 (2026-10-14)

- Talents tab: **build in order**. Under the board, `<` and `>` walk the build one point at a time (one point = one level); the board shows only what you would have by then, and Learn this build learns only that. Hover a talent to see which points and levels it is taken at.
- On your own class the Talents tab says **"Next point in this build: ..."**: the first point of the build you have not taken yet, with its level.
- The order is tier by tier, the same order Learn this build uses (not a guide's own pick order).

## 0.55.5 (2026-10-14)

- Talents tab: arrows between talents that need another one first. Grey until you have the needed points, gold once you do. The board is a little taller (the main window grew by 36 px) to make room for the arrowheads.

## 0.55.4 (2026-10-14)

- The waypoint arrow now stays exactly where you drop it. It used to jump back a bit because its position was saved without allowing for the arrow's size setting. If it sits in a new spot after updating, drag it once more.

## 0.55.3 (2026-10-14)

- Importing macros of another class (for example Shaman macros on a Druid) now always opens that class's preview, even when the same string was imported before.
- The Mr.BiZ enchant line on item tooltips is pink, so it no longer disappears among the green stats.
- New recommended level-30 builds on the Talents tab: Hunter Marksmanship and Survival, Warlock Destruction and Demonology, Rogue Assassination and Subtlety, Druid Balance, Warrior Fury (two-hander and dual-wield) and Priest Discipline (leveler and Healer / PvP).

## 0.55.2 (2026-10-14)

- Auto-sell grey items now sells a few at a time and looks again, so a full bag is cleaned in one vendor visit (before, only part of it sold and you had to talk to the vendor again).
- Copy chat no longer comes up blank: lines the game keeps secret are skipped and counted ("N lines (M hidden by the game)"), and when nothing can be read the window says why.
- Mail: the list of your characters says at the bottom that it only knows characters you logged in on with the addon (same realm and faction).
- The selected class circle / side tab now has a clear gold ring around it (it was too faint).

## 0.55.1 (2026-10-14)

- `/r2f open` opens the window without ever closing it (`/r2f` alone still toggles).
- The empty Macro Book now says to click Options, then Import (Import moved there in 0.32).

## 0.55.0 (2026-10-14)

- **Druid macros** in the Macro Book: Shared, Balance, Feral and Restoration sections (61 macros): heals and cleanses on your mouseover,
  form-swap macros for Bear and Cat (Maul, Swipe, Growl, Claw, Shred, Rake, Rip, Ferocious Bite, Ravage, Pounce, Prowl, Dash...),
  Rebirth in combat / Revive outside it, Travel / Aquatic / Cat on one key, and the Forever rune abilities (marked with the rune they need).
  Import the new string from the site (or the addon installs them itself at login).

## 0.54.2 (2026-10-14)

- Mr.BiZ enchant on the item: hover a piece of gear and its tooltip gets a green line with the enchant Mr.BiZ recommends for that slot and your spec
  ("Mr.BiZ enchant: ... (effect)"), "Mr.BiZ enchant in place" when the best one is already on, or a gold line when a stand-in is on. Shown with the BiZ score line
  (Tweaks > Bags > Upgrade arrows). Same idea as the enchant line on Sixty Upgrades' gear list.

## 0.54.1 (2026-10-14)

- Talents tab, Recommended: the Druid Feral build (bear tank / cat) is listed under both Tank and DPS.
- Mr.BiZ: the enchant name is green, like the game's own enchant text.

## 0.54.0 (2026-10-14)

- **Talents tab rebuilt as a calculator.** Click talents freely on any class: the class icons along the top switch between all nine
  classes' trees (try your friend's Warrior while you play a Priest). Nothing you click changes your real talents, and the board no
  longer mirrors what you have learned. Left-click adds a point, right-click takes one away, Shift goes all the way. The same rules
  as the site's calculator (51 points, 5 points per row, prerequisites), with the talent text on hover for every class.
- **Save loadout, Loadouts, Share** (Party, Raid or Guild; teammates with the addon get it under Loadouts) and **Copy link** work for any class.
- **Recommended**: our Tank, DPS and Healer builds for the class on the board, one click to put them on it.
- **Learn this build** works only for your own class and only when the build fits your talents (after a trainer reset), as before.
- The old Preview / Copy my build / Edit build buttons are gone: **Load** puts a pasted link on the board; `/r2f copybuild` still copies your own talents.
- Tweaks tab: the search box at the bottom is gone (not needed).

## 0.53.1 (2026-10-13)

- Plan tab: hover a "Weapon:" line for the item's own tooltip plus "BiZ score +N over what you wear (your spec)", the quest it is the
  reward of (or the Mr.BiZ source), and a note on how it was compared. You can now see how much of an upgrade it is.

## 0.53.0 (2026-10-13)

- Plan tab, weapons along the route: a step now shows "Weapon: <item> (quest: <quest name>)" when a weapon you can use is the reward of a quest
  in that step's zone (matched by the zone named in the step title and the step's level range; the reward's level must be reached by
  the end of the step) AND it beats what you wear in that slot (BiZ score with your own spec's weights; an empty slot counts as 0).
  Only the best weapon per slot (main hand, off hand, ranged) is shown on a step, and nothing that is not an upgrade, so the plan does not
  fill up. Mr.BiZ's dungeon and vendor weapon picks follow the same rules ("best on route" is gone). Your class's weapon types (the
  Classic table, unverified for Forever) and your faction are respected. The table of 233 quest weapons up to level 32 is bundled
  (QuestWeaponData.lua, from Wowhead's Forever item lists, credited in the README).

## 0.52.0 (2026-10-13)

- The BiZNav arrow is a 3D arrow now (TomTom "crazy arrow" style): a gold dart with a raised ridge, seen in perspective, picked from
  100 pre-rendered turn angles (media/arrow3d.tga, a 1024 x 1024 sprite sheet made by addon/art/export_arrow3d.py with headless Blender).
  Small, Medium and Large work as before. The game has no height for waypoints, so it shows the direction on the ground only.
  Tweaks > Alerts & HUD > "3D arrow" (on by default); untick it for the flat dart.

## 0.51.0 (2026-10-13)

- Corpse arrow: when you die the BiZNav arrow points at your corpse ("Your corpse"); when you are alive again the arrow you had before
  comes back. A target you set yourself while dead is left alone. Works on the map you are standing on. Tweaks > Alerts & HUD > "Arrow to
  corpse when you die" turns it off (on by default).

## 0.50.0 (2026-10-13)

- Talents tab: a **Clear** button empties the board so you can build from scratch (Edit build switches on); your real talents are not
  touched. "Couldn't read your talents yet" should be rare now: when the game has not loaded the talent names yet, the tab says
  "Reading your talents..." and tries again a few times, and it falls back to the last good structure (saved per character, every talent
  checked against the live config before use).
- Mr.BiZ enchants: the slot panel lists the best enchant, the #2 and #3 stand-ins under it, and what you wear there now ("Your chest
  has the best enchant" / "the #2 enchant" / "a different enchant" / "no enchant"), read from the enchant id in your item link.
- Mr.BiZ: the "Required level" slider and "My level" button are gone (there is not enough data for a lower level; the lists are for the
  beta cap, 30, and later 60).
- Plan tab: the dungeon entrances that had no position (City of Dalaran, The Drowned City, Krol'dok Stronghold, Blackmaw Hold, Shaper's
  Terrace) now take it from the game's own world map (the entrances Leatrix Maps draws), looked up when you press Waypoint.

## 0.49.0 (2026-10-13)

- Plan tab: positions found for steps that said "position not known yet". The Zephras Isle steps now point at the real NPCs
  (hunter, druid and warrior trainers, the general-goods vendors, Raan Wildwind for The Great Outdoors, the cooking trainer), and the
  Paladin trainer in Ironforge. The island has three towns, so most steps list the middle and the southern one. The data comes from
  Wowhead's Forever zone maps (read 2026-10-13); they show "may have moved" until you have been there. 13 points still have no position:
  the Skycutter and Dalaran portal, the Stormwind boat, and every zone and dungeon of levels 35 to 60 (not in the beta yet; Wowhead
  says "we don't know all the details yet").

## 0.48.1 (2026-10-13)

- Mr.BiZ: item names have their rarity colour (green / blue / purple) from the first open, also for items the game
  hasn't loaded yet. The colours ship with the addon (all 340 Mr.BiZ items); what the game says still wins. The site's
  Mr.BiZ page does the same.

## 0.48.0 (2026-10-13)

- Upgrade arrows, the "BiZ score" tooltip line and the Plan's weapon lines now use the spec you really play (your talent
  tree with the most points), not the first spec in Mr.BiZ's list. For a warrior that list starts with Protection, which is why an
  Arms warrior saw Protection upgrades. Browsing another spec in the Mr.BiZ tab no longer changes what the arrows compare against.
  Mr.BiZ also opens on your own spec now.
- What to train next: "Train now" and "Next" list every spell (no more "and 1 more").
- The BiZNav arrow follows the plan: tick the step you are on and the arrow moves to the next step that has a known position
  (chat says "step done, next: ..."). Steps with no known position are skipped. Tweaks > Alerts & HUD > "Arrow follows the plan"
  turns it off. It only reacts to the step you are on (the first one not ticked, or the one you pointed the arrow from).

## 0.47.3 (2026-10-13)

Found by reading Blizzard's own UI code for Forever (the extracted interface files): several things did nothing in game because
the addon asked the game in the old Classic way.

- Mr.BiZ "Required level" slider, Upgrade arrows and the "BiZ score" tooltip line did nothing: they used the global
  GetItemInfo / GetItemInfoInstant, which Forever does not have (Blizzard's own UI only uses C_Item.GetItemInfo). All item
  lookups now go through one helper (ItemApi.lua) that uses C_Item first. The slider now skips picks that need a higher level,
  and the arrows and the score line can appear (Tweaks > Bags > Upgrade arrows, off until you switch it on).
- What to train next did nothing: Forever's class trainer returns the spell's state, level and rank in different places than
  Classic's. It now reads them the way Blizzard's own trainer window does, so Home shows "Train now" and "Next" after you open
  your class trainer once (with "Unavailable" shown, to see spells above your level).
- Mr.BiZ: the best enchant for the selected slot now sits right under the slot's name instead of at the bottom of the list
  (it could be pushed out of view). Click a slot like Neck, Back, Chest, Wrist, Hands, Legs, Feet or a weapon.
- Weapons along the route (Plan tab) only appear for the 9 of 27 specs whose Mr.BiZ weapon comes from a dungeon or vendor on
  the launch plan (Druid Restoration, Mage Frost, Priest Discipline and Holy, all three Rogues, Shaman Elemental, Warrior Fury);
  that is how it was built, not a bug.

## 0.47.2 (2026-10-13)

- Fixed the login error "Attempt to register unknown event LEARNED_SPELL_IN_TAB" (from the new training list). Forever has
  no such event: Blizzard renamed it LEARNED_SPELL_IN_SKILL_LINE. Both names are now tried, and the one the client lacks is
  skipped. This also fixes a quiet gap: spell ranks in the macros and the Macros page now refresh when you learn a
  spell on Forever, which the old name never did there.

## 0.47.1 (2026-10-13)

- Upgrade arrows: potions, quest items and other non-gear no longer get a "BiZ score 0.0" tooltip line, and right after
  login an item you wear that the game hasn't loaded yet no longer makes every bag item look like an upgrade.
- Training: reopening the trainer with "Unavailable" unticked no longer forgets the later spells; spells you learned
  leave the list.
- Home > Training: each line is at most two lines long (two spell names, then "and N more").

## 0.47.0 (2026-10-13)

- Plan tab: weapons along the route. Under a step where you can get one of Mr.BiZ's weapon picks for your spec (main
  hand, off hand, ranged: a dungeon run, or a vendor in that zone), a "Weapon:" line names it with its rank. The best
  one along the route for each slot is marked "best on route". Your spec is the one picked in Mr.BiZ for your class.
  Quest rewards and world drops don't name a place in our data, so they don't show yet.

## 0.46.0 (2026-10-13)

- What to train next, on Home: "Train now" (the spells your level allows, with the total cost) and "Next" (the next
  level that brings something). The list is read from your own class trainer each time you open it, so it is
  Forever's real list with your prices. Open your trainer once (with "Unavailable" shown) to fill it in.
- Tweaks > Alerts & HUD > Training reminder (off until switched on): on level-up, chat says which spells your trainer
  now offers.

## 0.45.0 (2026-10-13)

- Mr.BiZ: each slot now shows its best enchant for the spec under the picks ("Enchant: Enchant Necklace - Agility",
  with the effect and the Enchanting / Leatherworking skill it needs). Same list as the site's Professions page
  (ForeverChanges' level 30 spec pages); the site's Mr.BiZ shows it too when you open a slot.

## 0.44.0 (2026-10-13)

- Upgrade arrows (Tweaks > Bags, off until you switch it on): a small green arrow on bag items that are better than
  what you wear in that slot, a red one on worse ones, and a "BiZ score" line in item tooltips ("+5.1 vs equipped").
  Items are scored with the stat weights of the spec you picked in Mr.BiZ for your own class (the same weights Mr.BiZ
  ranks with). Rings, trinkets and one-handers compare with the weaker of your two. Armor your class can't wear yet
  (mail before 40 for Hunters and Shamans, plate before 40 for Warriors and Paladins) gets no arrow; weapon skills are
  not checked.
- `/r2f debug gear`: hover an item and type it to see the stats the game gives and how they were scored, so a stat
  Forever names differently can be added.

## 0.43.0 (2026-10-13)

- Mr.BiZ: a "Required level" slider under the source filters (and a "My level" button). Picks that need a higher level
  are skipped, so the slot shows rank 2 or 3 instead, the same way the source filters work. 60 = any level (the
  default); the choice is saved per character. The level comes from the game, so an item the game hasn't loaded yet
  still shows until its level is known.

## 0.42.0 (2026-10-13)

- Home > Quick settings: a "24-hour clock" switch. The game clock by the minimap shows 18:30 instead of 6:30 PM. It is
  the game's own setting, so it also matches what Blizzard's clock options show.

## 0.41.0 (2026-10-13)

- Mr.BiZ + BiZNav: Alt + click an item (in the slot list, on the gear icons or in the wishlist) to point the arrow at
  where you get it: the dungeon entrance (Scarlet Monastery, Shadowfang Keep, Gnomeregan, Razorfen Kraul, Blackfathom
  Deeps, the Stockade), the vendor (Illiyana Moonblaze, Samuel Hawke) or Booty Bay. The item tooltip says where the
  arrow will go. Positions are from Classic, so they're marked "may have moved" until checked in Forever. Quests and
  world drops have no spot yet.

## 0.40.1 (2026-10-13)

- BiZNav arrow: a new, sharper arrow image (our own 128 px gold dart with a dark outline), so Medium and Large look
  clean instead of blurry.
- The diamond pin on the world map is smaller.
- Questie: Ctrl + click on a Questie icon on the world map points the BiZNav arrow at it, the same way it works with
  TomTom (click the same icon again to clear). Questie's "Set TomTom Target" buttons work too. This only works when
  TomTom itself is not installed; with TomTom installed, Questie keeps using TomTom's arrow.

## 0.40.0 (2026-10-13)

- BiZNav arrow size: Small / Medium / Large buttons in Tweaks > Alerts & HUD (also `/bizway size large`). Medium is the
  new default and is bigger than before; Reset page puts it back to Medium.
- `/bizway`: `/bizway 45 34` points the arrow at that spot in the zone you are in; `/bizway go here 45 34` does the same
  with "go here" as the name; `/bizway Dun Morogh 47.4 52.5 Kharanos` sets a spot in another zone; `/bizway clear`
  removes it. `/r2f way` still works the same way.
- World map: Alt + right-click on the map sets the arrow on that spot, and the target shows as a diamond pin on the
  world map (hover it for the name). No minimap pin.

## 0.39.0 (2026-10-13)

- BiZNav, our own waypoint arrow (step 1; replaces TomTom for the Plan tab). The Waypoint button on a Plan step now
  points a small gold arrow at the spot, with the distance in yards and the place name. Drag the arrow to move it,
  right-click it to clear. It says "arrived" and disappears within 10 yards. Inside instances it shows "no position
  here", and for a spot on the other continent it says so instead of pointing.
- `/r2f way <zone> <x> <y> [label]` sets the arrow by hand, like TomTom's /way (e.g. `/r2f way Dun Morogh 47.4 52.5
  Kharanos`). `/r2f clear` removes it.
- TomTom is no longer used. Where the game has no map of that name, the button still prints the /way line.

## 0.38.1 (2026-10-13)

- New Warlock macros in the bundle: Shadow Bolt (target / target's target) replaces "Shadow Bolt + Imp Firebolt";
  Corruption mouseover, Bane of Agony mouseover and Pet attack mouseover are new. They cast on your mouseover enemy, then
  your enemy target, then your friendly target's enemy target, and never on a corpse. Curse of Agony is Bane of Agony in
  Forever and is renamed in the Warlock macros.

## 0.38.0 (2026-10-13)

- Tweaks: a search box (bottom left). Type a word (repair, bags, outline...) to list the options that match; click one to open the page it is on.
- Movable bags and Lock bags moved from Home to Tweaks > Bags, next to the other bag options. Home is shorter.

## 0.37.1 (2026-10-13)

- Loadouts: deleting moved out of the load list into its own "Delete a loadout..." menu, and asks for confirmation before anything is removed.

## 0.37.0 (2026-10-13)

- Talent planner on the Talents tab: switch on "Edit build", then left-click a talent to add a point and right-click to remove one. The build updates as a normal link, so Preview and Learn work on it. It enforces max rank, the tier rule (5 points per tier above) and the 51-point cap. It does not check talent prerequisites (the game gives no reliable list), so double-check those.
- Saved loadouts: "Save loadout" names the current build; "Loadouts" lists them per class (account-wide) to load or delete.
- Share: send a loadout to Party / Raid / Guild. Group members with the addon get it saved under Loadouts, marked with the sender's name. Nothing is applied automatically.

## 0.36.0 (2026-10-13)

- All macros from the site now ship inside the addon (207 macros). They are installed at login, so the Macros page is full from the first start and a new addon version updates them (macros you edited yourself are kept). Nothing to copy and paste any more. The Import option stays in Options for custom picks.

## 0.35.1 (2026-10-13)

- Size / Opacity sliders: pressing the bar away from the thumb no longer changes anything (the previous fix still let the click through). Only dragging the thumb applies.
- Removed the small gold dot on the Tweaks page buttons (it only meant "something on this page is switched on" and confused more than it helped).
- Group buffs: Shaman totems added (Strength of Earth, Grace of Air, Windfury Totem, Mana Spring), off by default until the aura names are confirmed in game. Warlock and Rogue have no group buffs.

## 0.35.0 (2026-10-12)

- Size and Opacity sliders only move when you drag the thumb itself; clicking elsewhere on the bar does nothing.
- Choosing character / account slots first in the Macros Options menu now says so in chat (it only affects macros made from then on).
- The Gameplay tab is now called Tweaks.
- Alerts & HUD: group buffs are grouped per class (Priest, Mage, Druid ...) under fold-out headers showing how many are on; open/closed is remembered.
- Talents tab: a "Talented perk (+5 points)" switch. The Talented legacy perk starts talent points at level 5 instead
  of 10, so a build is reached 5 levels sooner. The game already gives you the points you really have, so the switch only
  changes the level line under a build ("26 points: reached at level 30 with the Talented perk"). Default off.

## 0.34.0 (2026-10-12)

- Size slider no longer runs away while you drag it: the number follows the thumb and the window changes once, when you let go (also if the cursor leaves the bar). Numbers 50 / 100 / 150 are written under the bar.
- Switches are slimmer, rounded at the ends, and the green is a little darker.
- Talent trees are bigger and use the wider page.
- Import macros moved from its own button into the Macros page's Options menu.
- The Gameplay tab is now called QoL, with pages Quests, Vendors & loot, Chat & screen, Bags and Alerts & HUD.
- Alerts & HUD: alert text size slider (50-250%) and outline (none / thin / thick).
- Each QoL page has Reset page, and a small gold dot on a page button shows that something on it is switched on.

## 0.33.0 (2026-10-12)

- The Settings tab is gone; its settings now live on Home (quick game settings, minimap button, bags). `/r2f settings` opens Home.
- Macros page has an Options button: where new macros go (character / account slots) and Remove all.
- The free talent points line moved from Home to the Talents page.
- Home is wider and shows the launch plan, the share card and the settings together.

## 0.32.1 (2026-10-12)

- Shift-click on a Mr.BiZ item now links it in chat even when the game doesn't know the item yet
  (opens the chat box if none is open).
- The Mr.BiZ model stands still; drag it to turn it.
- Size and Opacity sliders have tick marks for each 10% step.

## 0.32.0 (2026-10-12): Mr.BiZ paper doll

- **Mr.BiZ redesigned**: your character's 3D model (turns slowly, drag to turn it) with the 17
  gear slots around it. Each slot shows the best pick's icon in its quality colour. Click a slot
  and the panel on the right lists its options (best pick and the next ranked ones, with source,
  score and how far behind), each with a wishlist switch. Source filters are switches under the
  doll. The Wishlist view is unchanged apart from the look.

## 0.31.1 (2026-10-12): look fixes

- The window is a solid dark panel again (Opacity slider fades it, default 100%).
- Switches are slim: green when on, black with a grey rim when off.
- The quest log "mark all in this zone" box is a small black square with a green tick.
- Size slider runs 50% to 150% and Size / Opacity show their percentage, in steps of 10.

## 0.31.0 (2026-10-12): new window, phase 1 (test build)

- **New window shell**: a larger flat window (820 x 600) with a sidebar instead of the bottom tabs
  (Home; Journey: Plan, Talents, BiZ; Tools: Macros, Gameplay; Options: Settings).
- **Top bar**: logo and name, Size and Opacity sliders, Reload UI button, close.
- **On/off switches** replace the tick boxes everywhere.
- The pages inside are still the old layouts, centred; they get reflowed in the next phases.

## 0.30.0 (2026-10-12): public test build

- **Macros**: import macros from the site, browse them in a spellbook-style book, drag them
  to your bars. Imports update macros the addon made and never touch ones you edited.
  Spell ranks are written in correctly for WoW Forever.
- **Talents**: paste a link from the site, preview it, learn the points one at a time with a
  confirmation. `/r2f copybuild` sends your build back to the site.
- **Plan**: the launch-day checklist with tick boxes and TomTom waypoints.
- **Mr.BiZ**: best in slot per class and spec (level 30) with sources and a wishlist
  (`/biz`).
- **Gameplay** (all off until ticked): auto-repair, sell grey items, quest helpers, fast loot,
  free bag slots, copy chat, an "ability ready" alert and class icons (stance, ammo,
  tracking, missing group buffs).
- **Settings**, a minimap button, movable bags, and `/r2f profs` to share your professions
  with the site.
- **BiZ tab polish**: a real down arrow on the class and spec buttons, "Bizzest" shown on the best pick, roomier rows, and item colours remembered between sessions.
- Troubleshooting commands are grouped under `/r2f debug`; `/r2f help` lists only the commands
  you use day to day.
