# Road to Forever addon: outside review (addon only)

Reviewed 2026-12-09 against addon 0.95.0 (`main` at 853abb7). Review only: no code changed.

**Checks run (all green):** `addon/tests/run_tests.py` 35,393 passed / 0 failed; `layout_preview.py --check` 0 findings
(40 pictures looked at); `check_release_tree.py` ok (0.95.0, 140 files); `gen_talent_data.py --check` exit 0.
luacheck was not run (not installed locally; CI runs it). The game's `Logs` folder has no `taint.log` and no line that
names the addon.

**Overall:** the dangerous parts are in good shape: the talent engine, macro writes, combat guards, the bag mover and
action-bar overlays. What is still weak is **what the addon does without the player asking**. That covers defaults on
older profiles, side effects of features the player never turned on, and saved data that only grows. It also covers
two automations that can cost a player items or gold.

Ranked by how much each matters to a player. "Verified" = read in the code and, where possible, reproduced under the
test stubs. "Suspected" = the code path is certain, but what the game does needs an in-game test.

---

## 1. Auto turn-in hands in items and gold without asking (repeatable quests can drain a stack)

- **What is wrong:** with "Auto turn-in quests" on, `QUEST_PROGRESS` calls `CompleteQuest()` whenever
  `IsQuestCompletable()` is true. It does not check whether the quest takes gold or valuable items. Then `QUEST_COMPLETE`
  calls `GetQuestReward(1)` when there are 0 or 1 reward choices. Repeatable reputation hand-ins (Runecloth, Argent Dawn
  Scourgestones, Timbermaw feathers, Thorium Brotherhood, and AV hand-ins) take items each time. They come back on
  gossip right away, so with "Auto-accept" also on, the pair can loop and hand in everything the player carries. Quests
  that cost gold are paid the same way. The tooltip (`Locale.lua:345`) only promises that rewards are never chosen, so
  the player is not warned. Holding Shift pauses it, but only if the player knows to.
- **Evidence:** `GameplayQuests.lua:119-130` (no money or item check); `GameplayQuests.lua:80-97` (accept picks the first
  available quest, repeatables included). The test `test_gameplay_quests` (`addon/tests/run_tests.py:2933`) covers reward
  choices only, not cost.
- **Suggested fix:** in `QUEST_PROGRESS`, skip the quest when `GetQuestMoneyToGet and GetQuestMoneyToGet() > 0`. Also
  skip it when `GetNumQuestItems and GetNumQuestItems() > 0` (it takes items). Optionally keep a small allow-list for
  plain item-delivery quests. In `GOSSIP_SHOW` / `QUEST_GREETING`, do not auto-accept quests the gossip marks as
  repeatable (`C_GossipInfo.GetAvailableQuests()` entries carry `repeatable`; classic `GetGossipAvailableQuests`
  returns an `isRepeatable` field per quest). Add the cost rule to `GP_QTURNIN_TIP`. Add tests with stubbed
  `GetQuestMoneyToGet` / `GetNumQuestItems` > 0 that expect `COMPLETED` to stay 0.
- **Effort:** small. **Status:** verified in code. In-game behaviour suspected. In-game test: tick both quest boxes, talk to
  a repeatable reputation quest giver (for example the Runecloth quartermaster) carrying 40+ of the item. Today it should
  hand in more than once. After the fix it should stop at the progress window.

## 2. Every new reminder switches itself on, with sound, for players who already have a profile

- **What is wrong:** a new install is seeded "everything off" (`seedHud`, `Library.lua:103-120`). The ordinary
  defaults below it still default many reminders to `shown = true`. The rule "everything optional is off until ticked"
  therefore holds only for brand-new installs. Every reminder added later turns on for every existing player the first
  time they load the new version. This already happened. The Clearcasting warning (added 2026-12-02, shipped by 0.93.0)
  defaults `shown = true, sound = true`, so every existing Elemental Shaman got a raid-warning sound on each proc without
  ticking anything. The same pattern holds for stance, tracking, buffs, ammo, aspect, imbue, Maelstrom and the four
  countdown timers.
- **Evidence:** `Library.lua:145` (stance), `183` (tracking), `194` (buffs), `243` (Maelstrom), `252` + `254`
  (Clearcasting shown and sound), `261` (imbue), `288` (timers). Reproduced under the stubs: `reminder_runtime('PRIEST',
  'nil')` gives 0 reminders on, while the same login with `R2FDB = {}` (an existing profile missing the keys) gives 4.
  No test covers an existing profile that lacks a newer key. The phase-8 test (`run_tests.py:8440`) only checks a fresh
  install.
- **Suggested fix:** change every `shown` default (and `sound`) in the ordinary defaults to `false`. A key that is
  missing means the feature is new to this profile, never that the player chose it. Existing values are untouched, so
  nobody's current setup changes. Add a test: `R2FDB = { settings = { welcomed = true } }` (an old profile), log in as
  each class, assert `Home.RemindersOn() == 0` and `R2FDB.clearcasting.sound == false`. Optional: a one-time
  migration (see finding 4) that sets `clearcasting.shown/sound = false` for profiles that never touched it. This is not
  detectable today, so leave it to the owner.
- **Effort:** small. **Status:** verified (stub runtime).

## 3. Opening any profession window clears the player's own filters, for every player

- **What is wrong:** on every `TRADE_SKILL_SHOW` / `CRAFT_SHOW` the addon runs `prepare()`. It turns off "Have
  materials", empties the search box and expands every header, so it can read all recipes for the site's Crafters export.
  This runs for every player, whether or not they ever export. A player who ticks "Have materials" or types a search
  finds it reset at each opening and cannot tell why. It also runs Blizzard's own filter functions from addon code on
  every opening. HARDENING M6 flagged this as needing in-game QA; it is still unconditional.
- **Evidence:** `Professions.lua:236-243` (`OnShow` always calls `pcall(API[api].prepare)`), `Professions.lua:56-59`
  and `76-78` (the filter, search and expand calls). Core wires the events unconditionally (`Core.lua:152-158`).
- **Suggested fix:** (a) read what the window shows without changing anything, and only call `prepare()` when the player
  presses "Export professions" (Settings > Maintenance, `/r2f profs`) while a window is open. Or (b) save the state
  first and put it back after the read (`GetTradeSkillItemNameFilter`, the makeable flag from
  `TradeSkillFrame.filter`-style getters if the client has them). Or (c) make the recipe reading a Tweaks switch, off by
  default ("Remember my recipes for the site"). (a) is simplest and matches "everything optional is off". Update the
  file header comment, which says it is "plain UI state" and fine.
- **Effort:** small (a) to medium (b). **Status:** verified in code. In-game test: open Tailoring, tick "Have materials",
  type "bolt" in search, close, reopen. Today both are cleared. After the fix both should stay.

## 4. Saved data only grows: dead and one-off data is loaded and rewritten at every login and logout

- **What is wrong:** the account file on the owner's PC is about 780 KB. About 510 KB of it is data no code reads any
  more, or debug output meant to be sent once:
  - `recorder` (~230 KB): the loot, vendor and quest-reward recorder from 0.67.0, removed with the Mr.BiZ park in 0.91.0.
  - `talentDump` (~278 KB): `/r2f debug talentdump` output, kept forever (`Diagnostics.lua:179-180`).
  - `bizQuality`, `bizProbe` (~6 KB): Mr.BiZ leftovers.

  `Library.Init` never removes anything ("Never wipe data we don't understand"), and `DB_VERSION` has been 1 since the
  start (`Library.lua:38`, `127-128`), so no migration has ever run. Every player who ran 0.67 to 0.90 carries the
  recorder table. A further ~196 KB is `library`, the bundled macro set copied into SavedVariables. That is by design
  (custom imports live there too) but worth knowing.
- **Evidence:** top-level key sizes measured on the installed SavedVariables file (names and values not copied).
  `grep` finds no reader of `recorder`, `bizQuality` or `bizProbe` in `addon/RoadToForever/`.
- **Suggested fix:** add the first real migration in `Library.Init`:
  `if db.version < 2 then db.recorder, db.bizQuality, db.bizProbe = nil, nil, nil; db.version = 2 end` (set
  `DB_VERSION = 2`). The parked Mr.BiZ code is in the git tag `archive/mr-biz`, so if it ever returns, its data can be
  rebuilt. Make `talentDump` one-shot: store a `ts`, and drop it on the next login after 7 days, or add
  `/r2f debug talentdump clear` and say so in `DIAG_TD_SAVE`. Add the frozen old-profile migration test that BACKLOG
  "Maintenance" already asks for. Use a literal `R2FDB` as 0.90 wrote it, with `recorder` and `bizQuality`, and assert
  that they are gone, that `version == 2`, and that every place and setting is kept.
- **Effort:** small. **Status:** verified (file measured, code searched).

## 5. Shaman procs poll four times a second forever, even when switched off

- **What is wrong:** Clearcasting and Maelstrom each start a `C_Timer.NewTicker(0.25)` at login, for every Shaman. Each
  tick runs the full reader chain: aura list, `UnitBuff` loop up to 40, `AuraUtil.FindAuraByName`, and for Clearcasting
  also `GetSpellPowerCost` on the shocks. Only after that does `Update` look at `d.shown`. On a new install both are off,
  so this is pure waste for every Shaman, every second of play, including out of combat. The ticker is never stopped.
  Smaller cases of the same kind: `Timers.lua:299` registers `UNIT_AURA` for all units (raid-wide bursts) and filters
  for the player afterwards. `Gameplay.Init` registers every feature's events even when the feature is off
  (`Gameplay.lua:100-104`, including `SPELL_UPDATE_USABLE` and `UPDATE_MOUSEOVER_UNIT`), although HARDENING 4b says
  "Gameplay features register events only while switched on". The dispatcher is cheap, so this is a correctness-of-docs
  issue more than a cost.
- **Evidence:** `Clearcasting.lua:188`, `Clearcasting.lua:135-140` (reads before checking `shown`); `Maelstrom.lua:191`,
  `150-158`.
- **Suggested fix:** at the top of both `Update` functions, `if not d.shown then wasUp = false; frame:Hide() return end`.
  Keep the ticker handle, and start it only while `shown` is true (in `Apply`, `ticker = ticker or NewTicker(...)`; on
  off, `ticker:Cancel(); ticker = nil`). Better still, run it only between `PLAYER_REGEN_DISABLED` and
  `PLAYER_REGEN_ENABLED`, because the comment says it is a backstop for missing aura events in combat. Register
  `UNIT_AURA` in Timers with `RegisterUnitEvent(..., "player")` like the other reminders do. Fix the HARDENING sentence.
  Test: with `shown = false`, stub `C_Spell.GetSpellPowerCost` to count calls, run the timers, and expect 0 calls.
- **Effort:** small. **Status:** verified in code.

## 6. Any guild member can make every copy show a "newer version" that does not exist, for good

- **What is wrong:** the version check saves the highest version heard from anyone in guild, party or raid
  (`db.newerVersion`, account-wide). Home then shows the gold "newer version" line and chat announces it until the
  player's own version passes it. One message `V\t9.0.0` (a typo, a joke, or the owner's own unreleased local build,
  which broadcasts at every login) makes every guild member see a release that is not on the releases page, for months.
  The owner runs builds ahead of the tagged release, so this happens without anyone meaning it.
- **Evidence:** `Version.lua:80-81` (saved on one sender's word), `Version.lua:113-114` (cleared only when the player's
  own version catches up), `Version.lua:122` (broadcast 8 s after every login).
- **Suggested fix:** keep the heard version for the session only, or save it with a timestamp and drop it after 14 days.
  Require two different senders before showing it. Do not broadcast from a dev copy: skip `announce()` when the TOC
  version is not a tagged release, for example by making the release workflow write `## X-R2F-Release: 1` into the zipped
  TOC and broadcasting only when it is there. Tests: one sender gives no Home line, two senders give the line; a value
  older than 14 days is dropped at login.
- **Effort:** small. **Status:** verified in code.

## 7. The PvP tab is a full tab for one switch that is off, and the window forgets it

- **What is wrong:** PvP became the sixth top-level tab in 0.95.0. Every character sees it, from level 1, although
  Alterac Valley opens at level 51 and the counter on it is off until ticked. For a new player it is a table of zeros and
  dashes (see `addon/tools/out/codex-pvp.png`). It pushes the tab strip to six, while ARCHITECTURE still says five. There
  is also a bug: `Library.Init` keeps its own copy of the tab list without `pvp`, so a window closed on PvP reopens on
  Home at the next login.
- **Evidence:** `UI/MainWindow.lua:25,29` (TABS and STRIP include `pvp`); `Library.lua:337-339` (the whitelist lacks
  `pvp` and resets `lastTab` to home); `ARCHITECTURE.md` "the strip has five tabs".
- **Suggested fix:** show the PvP tab only when `UnitLevel("player") >= 51`, or when `R2FCharDB.av.log` has entries, or
  when the `avcount` switch is on. Otherwise leave it out of `STRIP`, and make `/r2f av` and the Tweaks row open it on
  demand. Replace the hard-coded `TABS` in `Library.Init` with a lookup on `MainWindow.TABS`. MainWindow loads later, so
  either move the list to `Library` and let MainWindow read it, or validate `lastTab` in `MainWindow` at build time.
  Update ARCHITECTURE. Test: set `lastTab = "pvp"`, run `Library.Init`, and expect it to stay `pvp`.
- **Effort:** small. **Status:** verified (code; the lastTab bug reproduces by reading `Library.lua:337-339`).

## 8. The hunter's Cheetah/Pack daze warning is silenced in battlegrounds, where it matters most

- **What is wrong:** `Reminders.Quiet()` exists to hide upkeep reminders in battlegrounds ("Procs, stance and countdowns
  do not ask this", `Reminders.lua:52-53`). The Aspect reminder applies it to both of its states, including "Cheetah or
  Pack is up while you are in combat". That is a combat-safety warning, and it is most useful in a battleground.
- **Evidence:** `Aspect.lua:84` (`... and not R2F.Reminders.Quiet()` covers both problems); `Aspect.lua:75` (the cheetah
  state).
- **Suggested fix:** apply `Quiet()` only to the `"none"` state:
  `local quiet = problem == "none" and R2F.Reminders.Quiet()`, then `show = d.shown and (problem ~= nil or not d.lock)
  and not quiet`. Test: stub `IsInInstance` to return `true, "pvp"`, put the player in combat with Aspect of the Cheetah,
  and expect the frame to show. With no aspect at all, expect it hidden.
- **Effort:** small. **Status:** verified in code.

## 9. Several things are on without being ticked, which goes against the addon's own rule

- **What is wrong:** ARCHITECTURE says "Everything optional is off until ticked". These are on for every new install:
  "Arrow to corpse" (`Library.lua:158`), the 3D arrow (style, harmless), and the version broadcast (`Library.lua:161`;
  an owner decision of 2026-10-16, disclosed in the README). Also on: the global `TomTom` stand-in, installed at every
  login when TomTom is absent (`Nav.lua:608-612`, `737`). It changes how other installed addons behave without the player
  knowing. Books-on-map and Questie send their waypoints to our arrow because `TomTom` now exists. On a new install the
  Tweaks rail therefore shows "Chat and screen 1" and "Arrow 1" for settings the player never touched (seen in
  `codex-gameplay-alerts.png`).
- **Evidence:** as cited. The stand-in is listed as an open decision in BACKLOG "Maintenance".
- **Suggested fix (owner's call; flagged, not decided here):** either write the exceptions into ARCHITECTURE ("on by
  default: corpse arrow, version check, TomTom stand-in, because ...") so the rule is honest, or put the TomTom stand-in
  behind a Tweaks > Arrow switch ("Let other addons use this arrow"). For that switch, default on only if the owner
  wants it, and show a line that names it. Do not change the version-broadcast decision without the owner.
- **Effort:** small. **Status:** verified.

## 10. The tests and the layout preview miss the cases that broke

- **What is wrong:** the suite is large and mostly checks behaviour, but its gaps line up with the findings above:
  - Every runtime except `reminder_runtime(..., "nil")` starts from `R2FDB = {}` (`run_tests.py:72`). That is neither a
    new install nor a real old profile, and it is the state in which finding 2 shows. The layout preview uses the same
    start, so `codex-home-welcome.png`, the picture of the first-login welcome, shows "Reminders: 3 on". A real new
    install has 0. The visual check of the first-run screen is checking a state no player sees.
  - No frozen old-profile test exists (BACKLOG asks for one), and `DB_VERSION` has never moved (finding 4).
  - The quest tests check reward choice but not cost (finding 1). The Professions tests do not check that the player's
    filter survives (finding 3).
  - The stubs encode the same client assumptions as the code (for example the 6-field stride of
    `GetGossipActiveQuests`), so those tests cannot catch a wrong assumption. Only TESTING.md can.
  - `run_tests.py` is one 9,782-line file. Splitting it is in BACKLOG.
- **Suggested fix:** add three named start states in the test helpers: `new_install()` (`R2FDB = nil`), `old_profile_090()`
  (a literal saved file from 0.90 with recorder data and without newer keys) and `existing_now()`. Run the
  defaults, HUD and Home tests under all three. In `layout_preview.py`, set `R2FDB = nil` before `ADDON_LOADED` for the
  `home-welcome` picture. Add the tests named in findings 1 to 8.
- **Effort:** medium. **Status:** verified.

---

## Good enough: leave alone

- **Talent learning** (`Talents.lua`): one write path, re-verified point by point against the live game, stops on combat,
  `ADDON_ACTION_BLOCKED` and failed commits, and checks staged trait changes before a commit. This is the most careful
  code in the addon.
- **Macro writes** (`Macros.lua`, `Ranks.lua`): every `CreateMacro` / `EditMacro` / `DeleteMacro` is behind the combat
  check or queued. Rank sync after `SPELLS_CHANGED` is merged into one run per second.
- **Action-bar overlays** (`ActionBars.lua`): only reads `button.action`, draws its own child frames made out of combat,
  and the timer runs only while a box is ticked.
- **Bag mover** (`Bags.lua`): hooks only, never calls the game's placement code, and postpones work until combat ends.
- **Error filter** (`Gameplay.lua:262-294`): no longer replaces Blizzard's method. It moves the event and hands it back.
- **Selling greys**: re-checks the merchant is still open before each batch, so it never "uses" an item away from a vendor.
- **Fresh-install defaults**: correct for every class (verified under the stubs). The problem is only old profiles
  (finding 2).
- **Locale**: no player-facing string outside `Locale.lua` except `/r2f debug` output, which is fine.
- **Input from other players**: shared talent loadouts are validated like a pasted link, capped (`MAX_SHARED`) and never
  applied.
- **Alterac Valley counter**: read-only, does not count a match left before it ended, and keeps 50 matches.

## What I could not check, and why

- **Anything in the game:** the review could not run the client. The in-game steps for findings 1 and 3 are above. These
  are still open in `addon/dev/TESTING.md`: 5.162 (AV counter), 5.107 (Clearcasting in combat via the mana-cost guess)
  and 5.144 (new-install defaults). The cost guess can also be fooled by other effects that lower a shock's cost. The
  normal cost is learned only when the aura list says "not up", and that has not been seen in game.
- **luacheck:** not installed locally. CI runs it.
- **CPU cost in the game:** the estimates in finding 5 come from reading the code, not from measurement. Use
  `/console scriptProfile 1`, reload, then compare the addon's CPU with the Shaman reminders off before and after the fix.
- **Real fonts and textures:** the layout preview counts characters, so near misses in text width are not certain either
  way.
- **The character SavedVariables file** and other accounts' files were not opened. Only the one account file was
  measured (finding 4), and only top-level key sizes were read.
- **Client API details not confirmed on Forever:** whether `GetQuestMoneyToGet`, `GetNumQuestItems` and the
  gossip quest `repeatable` field exist on this client (finding 1). Check with `/dump GetQuestMoneyToGet` and
  `/dump C_GossipInfo.GetAvailableQuests()` at a quest giver before relying on them.
- **Taint from the profession filter calls** (finding 3): low risk by reasoning (C functions, not secure code), but not
  proven without `taintLog` in game.
