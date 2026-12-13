# Road to Forever: tested and confirmed in game

The record of what the owner has tested and confirmed. Open tasks are in `TESTING.md`; when an item there is
confirmed it is deleted from that file and added here in the same pass (newest round first). Numbers are the
`section.item` numbers of TESTING.md at the time.

## 2026-12-12 (owner)

- *5.176 (0.98.0+):* Hide the bag bar hides the bar; B still opens the bags.
- *5.175 (0.98.0+):* Maelstrom Weapon count works in a fight (1/5 to 4/5, then the 5-stack warning).
- *5.174 (0.98.0+):* BiZMe! in a fight: the list stays; the window's red "changes are paused" bar is the normal combat notice and goes when the fight ends.
- *5.173 (0.98.0+):* BiZMe! item links: Shift-click links in chat, Ctrl-click try-on, tooltip.
- *5.170 (0.98.0+):* BiZMe! with ForeverMyBIS: header shows spec, level and FMB version (Discipline from talents, level 20, FMB 0.2.82).
- *5.169 (0.98.0+):* BiZMe! with ForeverMyBIS installed but turned off: the page says so, no error (the not-installed case is covered by tests).

## 2026-12-09 (owner)

- *5.167 (0.96.0):* auto turn-in stops only for quests that cost gold; item hand-ins and ordinary quests complete by themselves.
- 5.162 Alterac Valley counter: confirmed (a loss counted with the right reputation).
- 5.165 Review fixes (profession filters kept, old profiles quiet, procs idle when off, PvP tab remembered, Cheetah warning in battlegrounds): confirmed good.
- 5.166 Version check removed, corpse arrow and TomTom stand-in off by default: confirmed, all parts.

## 2026-12-08 (owner)
- 5.163 Quiet in battlegrounds, 5.164 PvP tab: confirmed; released as 0.95.0.

## 2026-12-07 (owner)
- 5.156 Macros and Home polish, Training Hide all, pinned heading: confirmed, no errors.
- 5.155 New logo and minimap dot: confirmed (logo fine in game).
- 5.151 Sounds and motion switches, 5.152 fades, 5.153 talent tick, 5.154 reminder pulse (phase 10): confirmed working well. 5.155 (logo and minimap dot): not seen, fixed and retried (see TESTING.md).
- 5.147 Windows in the new look, 5.148 Training list (smooth scrolling, Later folded from the start), 5.149 hidden spells: confirmed, no errors. 5.150 Macros page: confirmed with three columns of six (two columns were tried and the owner preferred three; some long names are cut, accepted); tabs along the top liked.
- 5.142 Move reminders, 5.143 one icon style, the banner and 5.146 arrow text (phase 8): confirmed. 5.145 flight timer plate: confirmed after the plate was made to follow the text width. 5.144 (new-install defaults) is left open for a later fresh account file.
- 5.127 Welcome: `/r2f welcome` shows Home with the welcome words (screenshot). The automatic first-login welcome on a fresh character was not seen (a fresh data file was written with `welcomed = true` but no window showed); the retry after 3 seconds was added and is unproven (BACKLOG).
- 5.136 Alerts options unfold (stays as left after `/reload`, ticked or unticked; folded after Reset page). 5.108 New macro tabs and level 60 builds: macros fill in, build names are there. Both done.

## 2026-12-06 (owner; overhaul phases 5 and 7)
- 5.124 Home, 5.125 Settings behind the cog, 5.126 Tweaks > Game: all confirmed.
- 5.128 Tooltip and Talents: confirmed. The "reached at level" line is gone by design since phase 6: the ledger line ends with "level 60" instead.
- 5.137 Reset page, 5.138 Reminders (list, status, unfold, buff grid), 5.139 Arrow (size, look, preview follows the look): confirmed. A "Preview" label under the arrow was added at the owner's suggestion.

## 2026-12-06 (owner, screenshots; overhaul phase 7)
- 5.135 Tweaks rail: easy to see as a menu after the strip and band (first look: it read as page text). 5.140 Scroll bar: our own thin bar, no stray icons. Also seen working: Alerts options unfolded, Reminders unfolded, group buff grid, Arrow preview (shown), Game page without Reset, Reset page confirm.

## 2026-12-06 (owner, screenshots; size job)
- 5.141 Smaller textures: after a full restart the paintings, sigils and symbols show, and the waypoint arrow is sharp in Gilded and Flat. Done.

## 2026-12-06 (owner, screenshots; overhaul phase 6)
- 5.130 Spec paintings (all trees, Priest and Shaman, Classic keeps the game's own); 5.131 identity (title sigil, class colour on the tab mark); 5.132 talent cells; 5.133 buttons and ledger; 5.134 size and speed. All done; the leading tree (Enhancement) has the gold relic frame.

## 2026-12-06 (owner, screenshot; overhaul phase 5)
- 5.129 (part): with a followed build and a fitting character (Priest, level 20, 11 points in Discipline), Home shows "Next talent point" with the talent, icon and level, and "Open build". (part) The minimap tooltip names it: "Next talent point: Holy Precision (point 1, level 20)". The talent is still there after `/reload`. With talents the build does not use, Home and Talents both say to reset at a trainer, and Learn is greyed. Clicking another class's circle on Talents does not change what Home follows (5.129 closed).

## 2026-12-05 (owner; overhaul phase 3 re-tests)
- 5.116 Codex after the update; 5.117 Codex widgets and dialogs; 5.118 Classic still complete; 5.119 nothing moved. All done.

## 2026-12-05 (owner, screenshot; overhaul phase 4, third round)
- 5.121 Settings page: opacity applies on release and is kept after a reload. (The Reload UI button was not named; the automated test covers it.)
- 5.122 The combat band shows "changes are paused" on a window kept open in a fight.
- 5.123 Talent rank numbers are readable. Phase 4 closed.

## 2026-12-05 (owner, screenshots; overhaul phase 4, second round)
- 5.120 The new window: every page fits in both looks; dragged, then `/reload`, it opened where it was put.
- 5.121 (part): at 150% size the window stayed on screen.
- 5.122 (part): a fight closes the window; with "Open it again" off it stays closed, on it comes back; with "Close the window" off it stays open.
- 5.123 (part): no ornament under the Macros tab; Classic's bottom buttons on Talents and "Reset page" sit clear of the border.

## 2026-12-05 (owner; overhaul phase 4, first round)
- 5.122 (part): the window closed when a fight started and opened again when it was over. Screenshots of every tab in Codex, and Home, Talents and the settings page in Classic: nothing sticks out of the window. Found: a stray ornament under the Macros tab, Classic's bottom buttons on the border, hard-to-read rank numbers (fixed; 5.123).

## 2026-12-05 (closed without an in-game test)
- 5.114 A saved cut look: covered by automated test, not tested in game (nobody on our accounts or team used a removed look; `test_removed_looks`).

## 2026-12-05 (owner, screenshots; overhaul phase 2 fixes)
- 5.113 (second round): Classic has the game's fonts again after switching from Azeroth; no scroll bar on Tweaks > Waypoint arrow. (The bar on a tall Class icons page was not screenshotted.)

## 2026-12-05 (owner, screenshots; overhaul phase 2)
- 5.113 as first written: no error, two look buttons on Home, both looks apply and fit; `/r2f talentcheck` matches with the safer stray-talent rule. Found: Classic kept Azeroth's fonts, and an empty scroll bar on Tweaks (fixed; reopened as the new 5.113).
- 5.115 Waypoint arrow: only Gilded and Flat, both draw correctly.

## 2026-12-05 (owner, chat and screenshot)
- 5.112 Priest talents read: `/r2f talentcheck` matches (52 talents, 8 prerequisites), ignores only the parked Holy Specialization; Builds & talents shows no red line. Run on the build with the first stray-talent fix; the later, safer rule is rechecked with 5.113.

## 2026-12-04 (owner, screenshots; overhaul phase 1)
- 5.109 Talents page fits (Classic).
- 5.110 Tweaks fits: Alerts and Class icons inside the window, scroll bar included.
- 5.111 Home without countdown (Classic). 5.112 stays open: the grey line works, but the Priest tree was unreadable (fixed after this round).

## 2026-12-02 (owner, in chat)
- 5.106 Weapon imbue reminder (Shaman): working.
- 5.105 Maelstrom Weapon warning in combat: works (via Lightning Bolt cast time). 5.104 stays confirmed with it.

## 2026-11-22 (owner, in chat)
- `/wm` ground markers: `/wm 8` (skull) and other numbers work in a group.

## 2026-11-21 (owner round)
- 5.69 Swing timer, 5.99 Home after the planner was removed (Gear upgrades card), 5.101 Talents tab with the many new builds.
- 5.100 Three new macros: working. Owner asked to drop unused universal macros; done (Smart target enemy, Assist mouseover, Clear dead target and the whole Focus group of four).
- 5.82 Talent dump (Paladin only so far): `/r2f debug talentdump` printed 51 nodes in 1 tree, 8 edges, 45 conditions, and the field lists for node, entry, definition, condition and currency. Other classes are still unsampled; the talent audit (BACKLOG) uses these.
- 5.98 (login with Util.lua) was not answered; still to confirm by simply logging in without a Lua error.

## 2026-11-17 (owner round)
- 5.32 Recorder (owner's numbers kept), 5.68 General settings, 5.73 /bizway from the site, 5.89 BiZMe Viewing as, 5.92 Wishlist tracker, 5.93 Minimap Tracking foldout, 5.94 Character window upgrades panel, 5.95 Keep colour as a ghost, 5.96 Rare finder no longer blocked, 5.97 Planner removed.
- Scrapped, not tested: 5.65 route log, 5.70 Plan follows race and class, 5.71 Follow the plan, 5.72 Duo progress. The owner is done levelling, so the Plan tab and the leveling route were only needed at the start.

## 2026-11-16 (BiZMe round)
- 5.75 Combat banner with a pet (0.83.0)
- 5.81 Slim minimap menu and the Setup tab (0.86.0)
- 5.83 Talent check and the Hunter tree (0.87.2)
- 5.84 BiZMe probe: Encounter Journal (`/r2f debug ej`), out of combat, any zone
- 5.87 BiZMe: Next upgrades (`/biz`, the "Next upgrades" button under the class button)
- 5.88 BiZMe: Guide me
- 5.90 BiZMe: item tooltip line and BiZ code
- 5.91 BiZMe: Character slot marks (Tweaks > Bags > "Character slot marks", off until ticked)
- 5.84 result: the Encounter Journal is empty on Forever (0 tiers, 0 entrances on the map), so entrances and sources come from files, not the journal. 5.91: no taint reported, so the docked Character panel is allowed.

## 2026-11-15 (0.87.3 + BiZMe probes)
- 5.85 memory: the addon uses 21.2 MB at login, the Mr.BiZ data alone 14.4 MB of it (12,543 rows). 5.86 inspect: a targeted player within range can be inspected, 15 worn items read in 0.3 s.

## 2026-11-09 (0.85.3)
- 5.64 Setup hidden where it does not apply, 5.66 action bar overlays (range, resource, cooldown numbers), 5.67 Paladin seal timer, 5.74 Hunter aspect reminder, 5.76 Training tab, 5.77 talent board art, 5.78 Training list before the trainer, 5.79 Mr.BiZ at your level, 5.80 enchant line by level.

## 2026-10-21 (0.77.1)
- 5.62 Setup Druid (macros, spells, atk, Hearthstone on bar 6 button 12, the Druid's own key bindings), 5.63 the same extra buttons on the Hunter (keys fine there too).

## 2026-10-20 (0.76.4)
- 5.43 Setup Hunter's reload (the button opens /reload in the chat, Enter reloads), 5.61 Launch plan waypoint spacing and shopping list button, Ember corner, the gallery closing with the window; with that 5.52, 5.56 and 5.57 (Ember, Gnomish, light-theme readability) are done too.

## 2026-10-20 (0.76.3)
- 5.50 the Choose a look gallery (preview, keep, revert, Surprise me, wears the look in use), 5.51 Frost & Void, 5.53 Obsidian Night, 5.54 Azeroth Reforged (colours solid enough), 5.55 Scribe's Tome, 5.58 to 5.60 the first three fix rounds, 5.32 the recorder counts (35 creatures, 3 chests or nodes, 15 vendors, 39 quests).

## 2026-10-19
- 5.25 Seal and Slice and Dice timers, 5.33 theme switching basics, 5.43 Setup Hunter (all but the reload button).

## 2026-10-17 evening (0.66.6)
- 5.30 the No weather box on Home (page still tidy), 5.23 the food nag is quiet in the capitals, 5.24 the quest shopping list in the Plan tab, 7.7 the mail list lists characters that share a first name, 8.10 all eight arrow looks, 15.7 Shaper's Terrace entrance (owner gave 50.4, 7.8; set as approximate).

## 2026-10-17 round (0.66.5)
- 5.26 combat banner (lock, drag, size), 5.27 no /reload line at login, 5.28 Recommended builds after the talent-tree update.

## 2026-10-16 round (releases 0.66.2 and 0.66.3 and earlier builds)
- 4.14 Learn this build learns all points itself (commit retry fix, 0.66.2); the skull macro icon; 12.5 interface templates (answers in ADDON_PLAN 11); 2.15 split macros; 2.16 import twice says "0 new, 0 updated, N unchanged"; 4.5 an unapplied click in Blizzard's window stops the run; 5.4 training lines without double names; 5.10 next talent point line; 5.12 repair and pet reminders; 5.16 pick order; 5.17 "+5 points" button on the Builds page; 5.19 Rested XP icon (off by default); 5.21 newer-version notice; 8.9 arrows point into the scene; 9.11 pink enchant line; 12.4 `/r2f debug who`; 14.3, 14.5, 14.6, 14.7 macros.
- Owner note 2026-10-16: the Paladin Seal and Rogue Slice and Dice timers disappear in combat (listed as working earlier; now a backlog item).

## Earlier
- *Window and Home:* the sidebar layout (6 tabs on the left), window position and last tab kept, minimap button (drag, lock, hide, Reload UI), Size / Opacity sliders, Home Quick settings box and footer, `/r2ft`, `/r2f import`, `/biz`, the 24-hour clock box and the three other Quick settings, Settings, profession export.
- *Commands and bindings:* key bindings, `/r2f help`, `/r2f nonsense` (prints unknown command), `/r2f open` (only opens), `/r2f` alone toggles.
- *Macros (2026-10-14):* Import, paste speed, Macro Book (tabs, paging, counters, Shift-click, right-click), icon macros, Replace / Keep mine, full slots and relog, Tidy up, rank-aware macros, Import replaces, combat behaviour, Options menu (slots first, Remove all).
- *Tweaks (2026-10-14):* page buttons and Reset page, auto-repair, decline duels, hide red errors, XP numbers, quests (accept, turn in, reward prices, track-all, skip shop chat), ability alert, tracking reminder, group buffs, Warrior stance icon, Home Quick settings.
- *Macros (earlier):* tooltips, greyed "?" icons, no duplicate on re-drag, Replace popup, basic Tidy up, Druid macros appear in the Macro Book.
- *Corpse arrow (section 10, 2026-10-15):* all of 3 to 8.
- *Druid macros (section 13, 0.55.0, 2026-10-15):* form numbers, bear, cat from stealth, heals from any form, cleanse, rebirth / revive, travel forms, Balance. Still open: 9 (rune abilities) and 11 (Dire Bear Form at level 40).
- *Seal timer (Paladin) and Slice and Dice timer (Rogue), 0.66.0 (5.22, 2026-10-15):* work, also in combat.
- *Food buff, text only (5.20, 2026-10-15):* "No food" red text shows only while not fed.
- *2026-10-16 round:* SkullMark icon (the skull), 4.14 Learn this build learns the points itself (commit retry fix), 12.5 interface templates (answers in ADDON_PLAN 11), 2.15 split macros, 4.5 unapplied click stops the run, 5.4 training lines (no double names), 5.10 next talent point line, 5.12 repair and pet reminders, 5.16 pick order, 5.17 "+5 points" button, 5.19 Rested XP, 5.21 newer-version notice, 2.16 import twice, 8.9 arrows point into the scene, 9.11 pink enchant line, 14.3 / 14.5 / 14.6 / 14.7 macros, 12.4 (`/r2f debug who`: the client gives the full name via GetUnitName; fine).
- *Hunter ammo (7.16, 2026-10-15):* count, weapon-type label, red 0, hidden without a ranged weapon.
- *Talent learning (0.56 to 0.62, 2026-10-15):* 4.2 one point (applied, chat line, survives /reload), 4.3 no "didn't accept" (the addon learns talents itself, no Blizzard-window fallback needed), 4.4 five points across two trees, 4.6 combat (stops in combat, starts again after; Owner: not a real use case), 4.9 build in order (`<` `>`, order walk), 4.7 Copy link equals the site's, 4.11 "My current talents" loadout.
- *Talents tab (0.54.0):* the whole sandbox calculator, 3.1 to 3.12 including Share to Party and the Recommended builds.
- *2026-10-17 night:* 5.29 Rogue axes noted, 5.31 click an item of the shopping list opens the copy box (the game blocks a direct clipboard copy), 14.1 Raptor Strike and Mongoose Bite macros, 14.2 seal-swap macro.
- *2026-10-19:* 5.42 the ThreatMaster tick on the minimap menu (0.74.1); Obsidian Night looks right in game (5.40, layout and look).
- *2026-10-18 (later):* 5.35 corpse arrow points at the corpse again after releasing (0.68.2), the Azeroth Reforged brightness (it was the game's Gamma setting).
- *2026-10-18 themes (0.68.0, 0.68.1):* the four extra themes recolour the window and the text on every page, text is readable in all of them, the choice survives /reload.
- *2026-10-14 round:* updates in place (2.8), Universal list without the three Quick settings (2.12), gold ring on the selected class circle / tab (2.14), auto-sell in batches (7.3), `/r2f debug auras` probe (7.12), Copy chat window (7.15), Plan tab (8.1), waypoint arrow (8.2), `/r2f debug here` (8.3), arrow size and drag (8.4), `/bizway clear` and `size` (8.5), world map pin (8.6), BiZ rows, ranks, wishlist, menus, Alt + click arrow, enchant lines and tooltip line (9.1 to 9.7), corpse arrow setting and jump to corpse (10.1, 10.2), release checks (12.1 to 12.3).
- *2026-10-15 round:* the class picker jumps to the imported class (2.11), prerequisite arrows on the Talents tab (4.8), the pink enchant line (9.8), arrow dragging at every size (8.4), the arrow looks with the stone head and feathers (8.5 to 8.8), build in order (4.9, working, layout fixed in 0.57.1).
- *2026-10-15 evening:* the Druid tab icons in the Macro Book (4.17), the damage meter tick box in the minimap menu (4.18), the size sliders on every reminder icon, the repair reminder.
- *2026-10-15 night:* the Tweaks split into Alerts / Waypoint arrow / Class icons (7.14), the Walk on Air countdown (7.15), Class icons in two columns (7.19).
- *Other:* all of Bags (arrows, sort, movable), Plan weapon lines, Plan Waypoint buttons, `/bizway` with coordinates, Alt + right-click map arrow incl. Questie, 3D arrow, Home Training lines (Train now / Next), Interface number 16001, slot limits 120 + 30.
- *2026-12-08:* all macros confirmed good by the owner (13.9, 13.11, 14.1, 14.2, 14.4, 5.108; reopen if one turns out wrong). 7.12 buff reminder: silent in a fight, reminds in a dungeon out of combat.
- *2026-12-08:* 5.157, no "Next point in this build" line while a talent reset is needed; the line is back with a matching build.
- *2026-12-08:* 5.158, the X on the mail list of your characters.
- *2026-12-08:* 5.159 quest spells on the Training tab, 5.160 real icons for unlearned spells in the Macro Book.
- *2026-12-08:* 5.161 builds after the balance patch, website and Talents tab.

**Dropped by the owner:** combat drag steps of the old section 6, Questie Ctrl + click (TomTom stand-in code stays, harmless), TomTom waypoint tests, "Required level" slider (removed 0.50.0), the old Classic-API talent learning checks.
