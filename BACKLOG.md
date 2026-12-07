# Backlog

Open work only (Shape B: the active todo list). Done items live in [CHANGELOG.md](CHANGELOG.md); someday ideas in
[ROADMAP.md](ROADMAP.md); what needs in-game testing in [addon/dev/TESTING.md](addon/dev/TESTING.md).

## Addon visual overhaul (docs/reviews/2026-12-addon-visual.md)
- Phases 1 (Repair) and 2 (theme and weight cut) are done, confirmed in game and released as 0.92.0. Phases 3 (Codex foundation) and 4 (Shell) are done, confirmed in game and released as 0.93.0. Phase 5 (Traveller's Page) is confirmed in game except 5.127 (welcome). Phase 6 (Talents and class identity) is done and confirmed in game (unreleased). Phase 7 (Tweaks) is confirmed in game. Phase 8 (HUD) is confirmed in game except 5.144 (new-install defaults, needs a fresh account file; unreleased). Phase 9 (Training, Macros, dialogs) is done and confirmed in game. Phase 10 (polish) is confirmed in game except 5.155 and 5.156 (full restart needed); release 0.94.0 is tagged and published. The size job (addon 13.0 to 7.9 MB) is confirmed in game (5.141).

- Phase 10 leftovers: final screenshots of every window in Codex and Classic (owner), the in-game result of 5.151 to 5.155, then the release (version, tag) when the owner says so.
- Macros: an entry for a spell you have not learned shows the macro's own icon or the question mark; the client cannot name an unlearned spell by name, so the real spell icon (review 7.5) needs the spell id from `TrainingData`. Parked, small.

- Talents: the line "Next point in this build" still shows next to the red "reset your talents first" warning; Home refuses in that case. Hide it while the conflict shows (seen 2026-12-06, phase 7 or sooner).

## Site fixes from the browser review (2026-12-07, report in reviews/, not committed)
Owner decisions: prices shown as coin icons are fine; phone is low priority for macros and class pickers (macros are copied on desktop).
- **Talent calculator console errors (do first):** `TypeError: Cannot read properties of undefined (reading 'id')` in `talentcalc.js` (`rank`, from `showTip` and `add`) after switching class (Priest to Mage) and clicking talents; about 10 errors. Probably stale handlers from the previous class.
- Library Books: third reward card title reads "25 books — 25 books · lvl 30".
- Professions / News wording: "level 30 BiS lists" and "Coming next" still say "once the live game is up" and "in the beta".
- Drop cap breaks the first word on Macros and Library Books ("A  ll 40 ...").
- Page headers: Builds, Talents, Professions, Auction House, News centred; Macros, Addons, Library Books left-aligned.
- Nav: Library Books, Hunter Hub, News not in the top bar or phone menu.
- Builds: two class pickers on one screen before a class is chosen.
- Addons (phone): install path breaks mid-word ("AddOn / s"); break at backslashes.
- Small dim text: talent rank counters, phone spec tabs, calculator help line, footnotes.
- Low priority (phone): macro code boxes clip commands; class pickers 35-39px and unlabeled; floating Saved builds / Shopping list buttons cover content; prices cut off on Enchanting and Leatherworking cost tabs only if the coin icons are not enough (owner: fine).

## Welcome on a fresh install (2026-12-07)
- The automatic first-login welcome did not show on a brand-new profile (the flag was set, the window did not stay). A 3-second retry was added (0.93.0+, unreleased); check it the next time there is a fresh profile (new PC, or move `SavedVariables\RoadToForever.lua` and its `.bak` out with the game closed).

## Visual identity — later
- Nav "Your character" chip (class crest and spec; bible 7.7).
- Builds: filter rows and search in one row.
- Extra animations (7.15): spec-switch flash, point-spent tick, title "ink in".
- Talent calculator extras (Part 10): "Bound Builds" grimoire, sepia Legacy mode, swipe between trees.
- Section divider ornaments.
- Per-spec favicons.
- Spec sigils on the phone spec tabs.
- Art, if the owner makes it: Warrior Arms painting (faint hard-edged centre strip).

## Library books count (2026-12-04)
- Books on Map Forever lists 38 books, library-books.html 40. Likely Ataeric and The Liminal and the Arcane (marked not found on our page); confirm in the addon's book list before changing ours.

## Found 2026-12-03 (Shaman builds work)

- Three Shaman Elemental codes keep one point in the talent that replaced a removed one (Call of Thunder, where Wowhead's older link had it): confirm that is wanted.

- Class pages and addon macros: community macros not tested in game (addon test 5.108). Released in 0.90.0, awaiting in-game testing.
- Cleanup: remove the dead `DATA60` / `GUIDES` code in builds.html and the obsolete `addon/tools/builds_*from_*.py` writers of it.
- `check_macro_spells.py` warns about some new community macros (items, racials, Revive Pet, Tranquilizing Shot, Binding Heal): confirm in game.


## Mr.BiZ (parked 2026-12-03)
- `/bizway` keeps its name (it is the waypoint arrow, not part of Mr.BiZ); rename if the owner wants.

## 0. Launch follow-ups (launch was 2026-11-04; open ones only)
The one page to follow: [docs/launch-day.md](docs/launch-day.md).
1. The launch-day data refresh did not happen: see section 5 (overdue since 2026-11-04). (Beta backup / Setup Hunter: done, owner is playing on the release client.)

4. **Ground markers (`/wm`)**: confirmed working by the owner 2026-11-22 (`/wm 8` = skull; other numbers too). Left: add macros/coordinates for the Hunter trainer and the general goods vendor in the Skyborne starting zone.

## 1. Bugs
1. **RankedBoost, level 30:** applied 2026-11-22 for Restoration Druid and Beast Mastery Hunter; the owner left Arcane Mage, Fire Mage and Assassination Rogue as they are (RankedBoost would swap Wand Specialization / Arcane Geometry, Burning Soul -> Accelerant, Venom -> Relentless Strikes). Level 60 is skipped by `builds_from_rankedboost.py` (Wowhead owns it). `--only "<title part>,..."` applies a subset.
None else open (talent-tree drift fixed 2026-11-07; before each release run `python addon/tools/gen_talent_data.py --drift`).

## 2. Addon
1. **Talents tab follow-ups** (0.54.0 is built, ADDON_PLAN 20): re-run `python addon/tools/gen_talent_data.py` whenever Wowhead changes the trees or builds.html gets a build.
4. **More countdowns** on request (Timers.TRACK). Pet / repair / rested XP / food / Walk on Air / Seal / Slice and Dice reminders are all shipped (CHANGELOG 0.62.0 to 0.66.0).
5e. **Copy beta settings to release** (owner): found 2026-10-16 in `<WoW folder>\_classic_beta_\WTF\<Account>\` (only the beta client exists there yet). Account level: `edit-mode-cache-account.txt` (Edit Mode layouts, 11 KB), `bindings-cache.wtf` (keybinds), `config-cache.wtf`, `macros-cache.txt`, `character-list-order.txt`, `SavedVariables\` (addon settings, incl. RoadToForever). Per character (`70\<Name-Surname>\`): `layout-local.txt`, `edit-mode-cache-character.txt`, `bindings-cache.wtf`, `click-bindings-cache.txt`, `config-cache.wtf`, `macros-cache.txt`, `chat-cache.txt`, `AddOns.txt`, `SavedVariables\`. To copy when the release client exists: same folder shape under its own WTF; rename the character folders to the release realm's names. Nothing was copied or changed.
5d. **Rested XP icon**: owner keeps it. It is already off until ticked (Tweaks > Class icons); nothing to change.
5. **Buff "upper display"**: built (Buffs.lua). The aura probe (TESTING 7.12) showed the game hands out your buffs readably out of combat; what it does in a fight / in a dungeon is still to be sent, the reminder stays silent when the list is unreadable.
8. **CurseForge upload / sharing**: HOLD until the owner says the addon works 100% for him and his friends.
9. Releases: push tags ONE OR TWO at a time (GitHub starts no build for more than three).


## 4. Site: builds and macros
1. **Marksmanship tree**: Mobalytics lists an Improved Serpent Sting that Wowhead's Forever data does not have yet; our code ends before it, but old share links could shift if it is added (check share links then). All level 30 builds are owner-confirmed (2026-10-15).
1b. **Talent pick order**: owner rule (2026-10-15): reach the deepest talents the build asks for as early as possible (5 points per row), then fill the rest; done in 0.63.0 (`Calc.Order`, deepest first). Still open: one-click "learn next point" after TESTING 4.2 passes.
4. **"Test in beta" macros** (42 of them carry the label; 33 are the Druid set, see TESTING 13; the other 9 are TESTING 14).
5. **Paladin "Crusade" talent**: missing from Wowhead's Forever data; when it appears, re-check the level-30 Ret build (`DATA30` code shifts by one talent).
6. **`/console` combat lockdown**: unconfirmed which CVars are blocked in combat (low priority).

## 4b. Flight timer
1. `FlightData.lua` holds 72 Alliance routes (shipped 0.88.1). Horde routes and unflown ones are learned in game; when someone flies them, copy `R2FDB.flightTimes` from their account file and extend the table (see `docs/maintainers.md`).

## 5. Launch-day refresh (launch 2026-11-04)
1. **Professions BiS**: re-scraped 2026-11-21 (ForeverChanges still has only level 30 lists, so nothing at 60 to scrape). Left: Wowhead Forever spell pages (blocked from the shell today) to double-check the changed Cloak Defense / Minor Stats values, and the faded PvP spec tags (FC dropped its PvP pages, cannot be re-verified).
3. **Cheat sheets**: all level 30 and 60 sheets re-checked against Wowhead 2026-11-21. Left: level 30 stat orders (Icy Veins, October; Wowhead has no level 30 stat order and Icy Veins blocks the shell).

5. **Talent audit in game (Track B)**: read-only C_Traits dump command first, then `/r2f talentcheck`; see `docs/claude-code-wclbox-handoff.md`.

## 5b. Review findings still open (docs/reviews/2026-11, 2026-11-09)
1. **Run the GitHub "Rehearsal" workflow once** (never run) and put a `--only pages,a11y` subset on a weekly schedule.
2. **In-game tests**: close the open `addon/dev/TESTING.md` items (16 at the review).
3. **Macros marked "Test in beta"** (about 40): decide each in the live game; Paladin Blessing of Salvation / Light / Sanctuary are not in the current data and probably cannot work.
4. **Professions enchant list**: still the ForeverChanges level 30 list. If ForeverChanges publishes level 60 BiS pages, re-scrape them (they render by script, a browser is needed).
5. **Trainer list**: decide whether to include quest-given spells (Bear Form, Berserker Stance, Felhunter) as "quest" rows without a price.
6. **Maintenance**: `R2F.Util` now has `isSecret` (done 2026-11-21); `safe` / throttle still duplicated and differ per file; split `addon/tests/run_tests.py`; a SavedVariables migration test with a frozen old `R2FDB`; `addon/ARCHITECTURE.md` (150 lines) and `docs/maintainers.md`.
7. **TomTom stand-in** (`Nav.lua`): other addons may call methods it lacks; decide whether to add safe no-ops.
8. **Builds**: a second source for the three most played specs; remember the last class on builds.html; class buttons 9 in one row.

## 6. Owner to do
1. Group picks: not needed for now (owner updates builds through Claude); the token is only for publishing from the site.
