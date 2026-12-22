# Changelog

Authoritative history of what's actually shipped: the site AND the addon, one project. Entries are by date; addon
releases are named in them. Working
history for whoever builds this next (including a future Claude session) — not
user-facing release notes.

Entries from before 2026-11-01 (site entries and the detailed addon version log 0.1.0 - 0.80.1) are in
`docs/history/changelog-2026-10.md`.

## 2026-12-22 (Honor and rank tracker, addon 0.100.0 to 0.100.5)

- Addon 0.100.5: `/r2f honor fix <points>` corrects counters that booked rank points twice, keeping the matches.
- Addon 0.100.4: rank-up no longer double counts rank points; quest rewards credited to the quest; number and layout polish.
- Addon 0.100.3: Standing page redrawn (rank as headline, rank-up in the Next box, bigger numbers, clearer digits), Battlegrounds and Alterac Valley tidied.
- Addon 0.100.2: scoreboard reading (killing blows, deaths), the current rank in words, a rank 14 estimate from matches that paid, early-left matches listed, quest rewards in a battleground kept apart, the off/on gap not booked, Alterac counter switched off on migration.
- Addon 0.100.1: PvP tab polish after the first look in game (label under the mouse, loss colour, spacing, columns, ETA counts the weekly quest).
- Addon 0.100.0: the PvP tab counts honor and rank points instead of only Alterac Valley reputation. Four pages: Standing (rank, weekly cap, road to rank 14, honor, today, this week, what counted), Battlegrounds (averages and honor an hour per battleground), Matches (the last matches, filtered), and Alterac Valley (the old counter, kept). New switch "Count my matches on this character" (off by default; on if the Alterac counter was on), `/r2f honor` and `/r2f honor reset`. Rank insignia and battleground sigils show with the Codex images. Plan: `docs/plans/honor-tab-plan.md`.

## 2026-12-21 (Honor probe, addon 0.99.1 to 0.99.3)

- Addon 0.99.3: the probe reads the Rank Points currency (3468).
- Addon 0.99.2: the probe also prints the rewards and objectives of PvP quests in the log.
- Addon 0.99.1: `/r2f debug honorprobe` (read-only, temporary) to settle the facts for the honor tab rework; plan in `docs/plans/honor-tab-plan.md`.

## 2026-12-20 (Home news links)

- Phone: the news headlines and "The whole chronicle" link on the home page have a 44px tap area, and the "Road to Forever" word in every page footer is 44px tall. The text stays where it was.

## 2026-12-20 (Builds: note centred, same wording as the tooltip)

- The note under the Builds filter row is centred and reads "Leveling: no build for Hunter yet.", the same words as the greyed button's tooltip.

## 2026-12-20 (Builds: note under the filter row)

- When a build type is greyed out (for example Leveling for Hunter), a line under the filter row now says why: "No leveling build yet for Hunter." Before, the reason was only a hover tooltip, so phones never saw it.

## 2026-12-20 (Talents credit link)

- Phone: the Wowhead credit link at the bottom of the Talent calculator has a 44px tap area. The text does not move.

## 2026-12-20 (Library Books tags)

- The small tags on Library Books (Group, Bonus, L60, Alliance-only) are 13px instead of 11.5px.

## 2026-12-20 (Professions source links)

- Phone: the ForeverChanges, WCLBox and AHledger source links on Professions now have a 44px tap area. The text does not move.

## 2026-12-19 (Talent calculator, first visit)
- When you open the Talent calculator for the first time (no class in the link, none saved), it now opens the Druid trees with the line "Showing Druid. Pick your class above to open its trees." instead of showing only the class buttons. The Druid is not saved as your class until you pick one.

## 2026-12-19 (fixes from the fresh-eyes review)
- "All Hunter macros" (and the same link on every spec page, and the Macros card on every class page) now opens the Macros page on that class; before, it opened whichever class was saved.
- Builds and Talents: "Bound Builds" is now "My saved builds", "Group picks" is "Suggested builds", the "+5 points" button says "Talented perk: +5 points" and the Level badge says "Talented +5" when the perk is on.
- The Tools menu says "Talent calculator" instead of "Talent / Legacy Calc"; the News page, its menu entry and the footer link all say "News".
- Hunter class page: the two developer-style lines are rewritten. The news entry about the top bar says "four menus".
- Macros on phones: class, spec and spell pills, the export buttons and the export menu are 44px tall.

## 2026-12-19 (News and Crafters tap targets)
- On phones, every news headline link and every recipe link on the Crafters tab is a 44px tall target, and so are the profession and sort buttons there and the shopping list close button. Desktop is unchanged.

## 2026-12-19 (Hunter hub tap targets)
- On phones, the link buttons on the Hunter class page (Talent calculator, Professions and enchants, PvP gear, Pet Database, addon) are 44px tall (they were 39px). The other eight class pages already were.

## 2026-12-19 (PvP index tap targets)
- On phones, the class names on the "All PvP gear" page are 44px tall links (they were 29px).

## 2026-12-19 (shorter Classes menu)
- The Classes menu rows are tighter on wide screens (about 670px tall instead of 830px), so all nine classes and the two "All" buttons show without scrolling on a laptop window. Phone sizes are unchanged.

## 2026-12-19 (menus on wide screens)
- The More menu opens right under its button (it used to sit at the far right edge of the screen). The Classes menu scrolls inside the window when the screen is too short for all nine classes, and the "PvP gear: Protection + Retribution" lines line up with the spec names.

## 2026-12-19 (wording and menu fixes from the first-visit review)
- Home: the "Latest addon" line has a dark backing, brighter text and a gap between label, version and date, and says "pre-release" like the Addons page (it follows the release flag). "What's new" is now "Site updates". Each "Fellow travellers" link has a one-line description.
- Classes menu: a class whose specs share one PvP page shows a single PvP gear chip (Mage, Hunter, Rogue, Warlock, Warrior) or one line naming the specs ("PvP gear: Protection + Retribution"), so the menu no longer shows three links for two pages.
- Builds: the "PvP" tab is "PvP build", and a greyed-out tab says why on hover. Library Books explains the 40 vs 36 count.

## 2026-12-19 (five-item top bar, shorter home page)
- The top bar has five entries: Home, Classes, Tools (Talent / Legacy Calc, Professions, Auction House, Macros), Addons and More (News, Library Books). The Builds tab is gone; every class has a Builds chip in the Classes menu, and the menu ends with "All builds: compare every class". On phones the drawer lists the same links as flat groups.
- Home page: the big button says "Choose your class" (it used to be a third link to Builds), the latest three news titles sit right under the picture, and the crossroads no longer repeats Builds.

## 2026-12-19 (PvP pages: second review round)
- "Still to get" says what it counts ("Counting 2 of 16 items as bought and 104 Marks entered", or "Nothing ticked or entered yet"). Marks cards use one wording: "Done: nothing left to buy here" / "Done: you have enough Marks here (99 of 10)". Reset asks in the page ("Clear all ticks and Marks on this page?" Yes / Keep them), no browser dialog. The class picture is written into each page by `tools/make_pvp_page.py`, so the banner no longer swaps art after loading. Darker banner behind the text on phones.

## 2026-12-19 (phone check at 390px)
- Checked 19 pages at 390px in mobile emulation: no overflow, no script errors. Fixed: the menu chips are 44px tall, the breadcrumb links on PvP pages and the "Latest addon" / "Pick it here" links on Home are 44px tap targets, and the Home picture is shorter on phones so the top of "Choose your calling" shows on the first screen. Not changed: the Talent Calculator's bottom bar (107px on a 844px screen) and the tap sizes of long link lists on News and Addons.

## 2026-12-19 (navigation pass after the first-visitor review)
- **Classes in alphabetical order** on the site (Druid, Hunter, Mage, Paladin, Priest, Rogue, Shaman, Warlock, Warrior): Classes menu, tab strips, home picker, Builds, Talent Calc, Professions and the Macros page. The addon keeps its armor-type order. `?v=` of the four talent scripts bumped together.
- **Classes menu**: each class has Builds and Macros chips (`builds.html?class=` and a new `macros.html?class=`), and an "All PvP gear" link at the bottom.
- **More menu** in the desktop bar (News, Library Books); the phone drawer keeps its flat "More" group. `nav.js` v14 runs both menus.
- **Home**: "Choose your calling" now comes right after the hero, with a "Playing a class? Pick it here" link under the buttons.
- **PvP index page** `guides/pvp-gear.html` (`tools/make_pvp_index.py`, `--check` in CI): how the gear works, every class and set with Alliance and Horde names, linked from the Classes menu.
- Count fix: there are 15 PvP gear pages (the entry below said 11).

## 2026-12-19 (PvP gear: first-visitor review fixes)
- Class hub cards name the spec ("Holy PvP gear", "Retribution / Protection PvP gear", ...). PvP totals are split into "Whole set" and "Still to get", with the Honor cap and the wrist/waist note beside them, a "saved on this device" line and a Reset button. Faction buttons show the selected one filled, plus "Showing: Alliance set, <name>". Hero and Step panels say which spec a set is for; Step 2 explains Rank. Each card's set list folds on phones. Home pill says "Check server status". Source: the first-visitor review, see `docs/pvp-gear-report.md`.

## 2026-12-19 (PvP gear for every class)
- **15 PvP gear pages, all nine classes**: Shaman (Enhancement, Elemental, Restoration), Paladin (Holy; Retribution/Protection), Priest (Holy/Discipline; Shadow), Druid (Feral, Balance, Restoration), and one page each for Warrior, Hunter, Rogue, Mage, Warlock (`guides/<specKey>-pvp.html`). Item data per set (Alliance and Horde, 16 items each) read from Metaforge item pages, set names, bonuses and prices cross-checked with Mobalytics. Armor type is the class standard (neither source states it). Specs that share a set link to the same page (`covers` in the data file).
- **Shared prices** in `data/pvp/prices.json` (Honor, Marks, rank per slot, honor cap, the "Premier Emboldened Seal"); the pages no longer hold prices. Epic cards show "Upgrades: <blue piece> + Premier Emboldened Seal"; a warning explains that wrist and waist are not part of the set bonus.
- **Alliance / Horde toggle** (remembered in `wf-pvp-faction`): Horde names, links, item ids, icons and set names; stats compared item by item (two real source differences kept: Warlock Horde boots Intellect 13, Feral Druid Horde helmet Strength 19).
- **Page generator**: `tools/make_pvp_page.py` (+ `tools/pvp_page_template.html`; `--check` runs in CI) writes the pages from the data; `tools/link_pvp_pages.py` adds the links on hubs and spec quick starts; `tools/sync_nav.py` builds the Classes menu and tab strips from the same data (`covers`, `tabLabel`).
- **Class art**: nine Gemini banners (`assets/bg/pvp-<class>.webp`, 47-85 KB) plus a default, listed in `data/pvp/backgrounds.json`; the missing-file 404s are gone.
- Report with sources and checks: `docs/pvp-gear-report.md`. Still open: browser-review of the new pages, a real-phone test, the tab strip wraps to two rows on classes with several PvP pages.

## 2026-12-19 (PvP gear page, Classes menu, class tab strip)
- **Enhancement Shaman PvP gear** (`guides/shaman-enhancement-pvp.html`): the blue Lieutenant Commander's set (Honor + Marks) and the epic Field Marshal's set (Honor + rank) as tooltip-style cards built from `data/pvp/shaman-enhancement.json` by `pvpgear.js` / `pvpgear.css`. Totals (59,200 Honor + 95 Marks, 16,650 seal Honor, 75,850 in all), Marks to farm per battleground, a Bought box per card (localStorage, works with storage blocked), set bonuses side by side, "verify in game" footer with the data date. Equip lines use the in-game wording; all 16 icons are the real ones from Metaforge. Data checked 2026-12-18; Metaforge's database changed on 2026-12-14.
- Other classes and specs: a new `data/pvp/<spec>.json` plus a copy of the page shell. The menu and tabs pick the page up by themselves.
- **Classes menu in the top bar** (nine classes, their specs and a PvP gear chip; a collapsible group in the phone drawer) and a **tab strip** on every class page (Overview, specs, PvP gear, Resto guide). Both are written into all 50 pages by the new `tools/sync_nav.py` (`--check` runs in CI, `gen_quickstart.py` uses it). Menu behaviour in `nav.js` (v13), its CSS in `tools/sync_topbar.py`, the tab CSS at the end of `pages.css` (v25). The ROADMAP rule "class pages stay out of the top bar" is replaced; plan and decisions in `docs/plans/nav-classes-dropdown-plan.md`.
- Links to the PvP page from the Shaman hub and the Enhancement guide.
- Report: `docs/pvp-gear-report.md`. (Backgrounds, the other classes and the Horde variant followed the same day, see above.)

## 2026-12-14 (edit saved talent builds, unreleased)
- Talents > Loadouts: after loading a saved build, the menu offers "Save changes to <name>" and "Delete <name>". Test 5.178.

## 2026-12-13 (home page: site icons under Fellow travellers)
- WoWSims added to the list. Nine links show the linked site's own favicon, stored in `assets/links/` (48px PNG, nothing loaded from the other sites). Server Status and the DPS tier list keep our drawn icons (neither site publishes an icon).

## 2026-12-13 (Keep 5 Ankhs, unreleased)
- New Gameplay option (Vendors page): a Shaman who knows Reincarnation gets Ankhs topped up to 5 at any vendor that sells them, as far as the gold reaches. Off until ticked. Test 5.177.

## 2026-12-13 (addon 0.99.0)
- Releases the Maelstrom Weapon stack count (also in combat) and "Hide the bag bar" (its box was missing from the Bags page at first; a test now checks every switch has one). Owner-tested in game: both. Prices refreshed.

## 2026-12-12 (addons page: WoWSims Exporter)
- New card in Dungeons & combat: WoWSims Exporter (CurseForge) with a link to the simulator at wowsims.com/forever (pick class and spec there).

## 2026-12-12 (Hide the bag bar, released in 0.99.0)
- New Gameplay option "Hide the bag bar" (Tweaks): hides the row of bag buttons (`BagsBar`, or the classic bag buttons); B still opens the bags. Plain Hide/Show with a Show hook, never in combat. Test 5.176.

## 2026-12-12 (Maelstrom Weapon count, released in 0.99.0)
- The Maelstrom Weapon warning also counts the stacks up (1/5 to 4/5) under the icon when the game lets the addon read them; option "Count the stacks up to 5" (on by default). In combat the buff is hidden, so the count is worked out from the Lightning Bolt cast time (about 20% shorter per stack, relative to the cast time seen with no stacks out of combat; the real ratios are learned whenever the stacks are readable); with no known base nothing is guessed and only the 5-stack warning shows. `/r2f debug maelstrom` prints the cast time and base. Test 5.175.

## 2026-12-12 (addon 0.98.0: BiZMe! tab)
- Addon 0.98.0 releases the BiZMe! tab (FMB adapter, effort chips, route details, AHledger prices refreshed 2026-12-12 from FMB 0.2.78, Shift-click link and Ctrl-click try-on), the combat keep-the-list fix and the own-market price pruning. Owner-tested in game: the tab, chat link and tooltip. Auction chips, route details and the combat check (5.171, 5.172, 5.174) are still open for a low-level character.

## 2026-12-11 (changelog archive)
- Entries before 2026-11-01 (site entries and the detailed addon log 0.1.0 - 0.80.1) moved unchanged to `docs/history/changelog-2026-10.md`; this file went from about 3600 lines to about 500. Recommendation 4 of the 2026-12-10 project review.

## 2026-12-10 (repo tidy: class guides in guides/)
- The 36 generated class hubs and spec quick starts, the Hunter hub and the Resto Shaman guide moved from the root into `guides/`. Each carries `<base href="../">`, so links in them resolve from the site root; `gen_quickstart.py` writes there, `sync_topbar.py`, `check_links.py` (also checks the base tag), `check_quickstart.py` and the site-checks workflow read it. New `404.html` forwards old root links (`/wow-forever/druid-balance.html`) to `guides/`, keeping `#` and `?`. Class chip (`nav.js` v12), Home crests, Builds' Hunter hub link and `news.json` point at `guides/`.
- `talentcalc.js` builds its "Copy link" URL from `document.baseURI` (correct on guide pages); talentcalc/talentsaved/legacycalc `?v=` bumped together.
- `ADDON_PLAN.md` moved to `addon/`; feature plans and handoffs moved to `docs/plans/`; references updated. `README.md` gained a "Where things live" folder map.
- Phone-width check, real mobile emulation at 390x844 (DevTools protocol, new `tools/phone_check.mjs`): 14 pages plus Talents with a class, Builds with a class and Professions. No horizontal overflow, no script errors, small tap targets only on inline text links. Talent Calc on phones: the sticky points bar drops its hint line (tapping a talent already shows + and -), about 15% of the screen down to 13%; buttons keep 44px; talentcalc/talentsaved/legacycalc `?v=` bumped together.
- Whole-project review: `docs/reviews/2026-12-10-project-review.md` (healthy; the gap is in-game testing). Release steps now start with the BiZMe! price refresh.
- Addon (unreleased): audit of the code since 0.95.0 for taint and combat (BiZMe!, item links, sliders, prices): nothing protected is touched; one fix, the BiZMe! tab keeps its list when an event arrives in combat (it swapped to the "not in combat" line) and refreshes after the fight. At login `BiZMe.KeepOwnMarket` drops the three price tables of other regions and the other faction (about 0.6 of 0.8 MB). Tests: 39186.
- Checked the BACKLOG question whether `addon/tools/builds_*from_*.py` are obsolete: no, they are the documented refresh path for the recommended builds (`docs/maintainers.md`, `docs/pipeline.md`); kept, item closed.
- Outside reviews of 2026-12-09, status: site findings 1-5 and 8-10 fixed (2026-12-09), 6 fixed in part (release approval, no remembered token; separate data repo not done), 7 (personal addresses in old commits) left as is by the owner's decision (no history rewrite); addon findings 2, 3, 5-9 fixed, 1 partly (repeatable quests wait for an in-game dump), 4 and 10 left alone on purpose.
- `.gitignore`'s `reviews/` (browser-review output) is now `/reviews/`: it was also hiding new files in `docs/reviews/`, so the two outside reviews of 2026-12-09 are now in the repo.

## 2026-12-10 (site and addon 0.97.0: one macro per spell, every macro has an icon)
- No modifier keys in macros (owner's rule): `macro_merge._unmod` with `tools/nomod.py` splits every Shift/Ctrl/Alt macro into one macro per spell at build time; a Shift-for-mouseover becomes one mouseover-first macro; splits that repeat an existing macro are left out. Kept: Warrior stance toggle and Druid Cat/Bear form key. Rule in `docs/macro-rules.md`.
- Every class macro on `macros.html` has a spell icon: `tools/macro-icons.json` (icons from Wowhead Forever's tooltips; Blessing of Salvation, Blessing of Sanctuary and Enslave Demon use their Classic icons, Forever's data does not list them), and macros with their own icon (pet, UI) show it.
- Quick start pages and the Resto Shaman guide point at the new single-spell macros.

## 2026-12-10 (addon 0.96.1)
- Version bump only, no change in game: released together with the class quick starts.

## 2026-12-10 (site: quick starts for every class)
- Every class has a hub (`mage.html`, `warrior.html`, `rogue.html`, `priest.html`, `warlock.html`, `paladin.html`, `druid.html`, with `shaman.html` and `hunter.html` before) and a quick start per spec (`<class>-<spec>.html`, 25 new pages; Druid has Balance, Feral DPS, Feral Tank, Restoration). All are generated from `tools/quickstart/*.json` by `tools/gen_quickstart.py`, with shared `quickstart.css` and `quickstart.js`, a level stepper on the talent tree (Wowhead's order, checked legal by `tools/check_quickstart.py --talents`) and macros read by name from `class-macros.js`.
- The class crests (`nav.js` v11, Home) open the class hub. CI runs the offline quick-start check. Facts come from Wowhead Forever's guides and tooltips; nothing is tested in game yet.

## 2026-12-09 (addon: review findings 4 and 10)
- Finding 4: `DB_VERSION` is 2 and `Library.Init` has its first migration: `recorder`, `bizQuality` and `bizProbe` are dropped from a version-1 file (parked code is in tag `archive/mr-biz`). `talentDump` entries older than 7 days, or without a time, are dropped per class; `DIAG_TD_SAVE` says so. Not shipped yet (unreleased).
- Finding 10: tests start from the three real states (new install, frozen 0.90 file, used install): `test_start_states` in `run_tests.py`, including the migration and the talent-dump expiry. The layout preview's `home-welcome` picture now starts from a new install (it showed "Reminders: 3 on"; a real new install shows 0).

## 2026-12-09 (site: leftovers from the independent browser review)
- Phone menu has a Home link (class `nav-home`, hidden on wide screens; in every page's top bar, CSS in `tools/sync_topbar.py`).
- Builds and Macros open on the class you picked last (the top bar's crest) when the address names none; a `?class=` link still wins.
- Addons page: addon names are plain links, not button lookalikes; the duplicate `v0.95.0` tag is gone (the "Latest version" line stays).
- Tank stat lists read "Stat order, survival first" and "Stat order, threat first" instead of "list 1 / list 2" (labels in `class-guides.js` and `tools/class_guides/gen.py`).

## 2026-12-09 (site: Elemental Shaman quick start)
- New `shaman-elemental.html`: icon rows for what to press (opening, one enemy, several enemies, interrupt, runner, low mana), totem rows with Call of the Elements and Totemic Call, Lightning Mastery as the big button, the Mana Tide 31/4/16 raid and dungeon tree, six macros read from `class-macros.js`. Facts from Wowhead Forever's Elemental guides and tooltip data; not yet tested in game. In `tools/sync_topbar.py`'s page list; linked from the Home page's Tools list.
- Quick start pages (Resto, Enhancement, Elemental): icon captions are larger and lighter.

## 2026-12-09 (site: Enhancement Shaman quick start)
- New `shaman-enhancement.html`: icon rows for what to press (one enemy, several enemies, interrupt, runner, tough fight), imbue and totem rows, Rage of the Farseer, the 17/34/0 raid and dungeon talent tree, a collapsed level-by-level table, six macros read from `class-macros.js`. Facts from Wowhead Forever's Enhancement guides and tooltip data (Stormstrike 8 s cooldown, level 40; Rage of the Farseer 3 min; Windfury Weapon and Totem stack; two-handed only). Not yet tested in game. In `tools/sync_topbar.py`'s page list; linked from the Home page's Tools list.

## 2026-12-09 (site: Restoration Shaman guides)
- New `shaman-resto.html`, a quick start for new healers: spell-icon rows for what to press in each situation, the before-the-pull totem row, mana row, the beginner 5/10/36 talent tree (compact Talent Calc), six macros with Copy buttons read from `class-macros.js`. New `shaman-resto-guide.html`, the full guide as collapsible cards (all start closed) with real totem numbers from Wowhead Forever's tooltip data. Both are in `tools/sync_topbar.py`'s page list and linked from the Home page's Tools list (quick start). Facts checked on Wowhead and tested in game (Riptide not consumed, +25% only on the first Chain Heal target, Call of the Elements 3 s cast, Nature's Swiftness 3 min, Reincarnation 1 h).
- `data.py`: the Riptide description and the "Riptide to Chain Heal" macro note no longer say "your next Chain Heal" (the Riptide is not used up and the bounces get no bonus); macros page, `wow-forever-macros.md`, `class-macros.js` and `MacroData.lua` rebuilt.
- `tools/check_links.py` accepts `builds.html?class=Shaman` (the Shaman layout has no `class-guides.js` entry).

## 2026-12-09 (addon, unreleased: fixes from an outside review, findings 1, 2, 3, 5, 6, 7, 8, 9)
- Auto turn-in (finding 1): a quest that costs gold is no longer completed by itself; the window stays open for you to confirm. Item hand-ins still complete by themselves (first version also stopped on items; owner asked for that to go). Uses `GetQuestMoneyToGet`. Without it nothing is handed in. Auto-accept is unchanged: the client's gossip quest entries showed no `repeatable` field to use. Test: stubbed gold and item costs.
- Reminders (finding 2): every reminder and its sound now defaults to off, so a reminder added in a later version no longer switches itself on (with a raid-warning sound for Clearcasting) for players who already have a profile. Saved values are never touched, so nobody's current setup changes. Test: a frozen 0.90 profile logged in as all nine classes.
- Profession windows (finding 3): opening one no longer clears "Have materials", the search box or the folded headers. That reset now happens only when the player presses Export on the window (or `/r2f profs` with a window open), right before it is read. Opening a window no longer saves recipes by itself: press Export on each profession window once. Site text and chat lines say so.
- Shaman procs (finding 5): Clearcasting and Maelstrom read nothing and run no 0.25 s timer while switched off; the timer starts when ticked on and stops when ticked off. The buff countdowns listen to the player's aura changes only.
- PvP tab (finding 7, the bug only): a window left on the PvP tab reopens there after a login. Showing the tab only at level 51 is not done.
- Hunter aspect (finding 8): the Cheetah / Pack warning in combat now also shows in battlegrounds and arenas; the "no aspect" nag stays quiet there.
- Version check removed (finding 6): `Version.lua`, the guild/party/raid version broadcast (prefix R2FV), the chat and Home "newer version" notice, `/r2f update` and the Tweaks switch are gone. Nothing inside the game can confirm a version is real (no internet), and a notice based on what other players say can be faked or caused by an unreleased local build. A saved `newerVersion` is dropped at login.
- Off until ticked (finding 9): the corpse arrow is off for a profile that never saved it; the TomTom stand-in has its own switch, "Let other addons use this arrow" (Tweaks > Arrow, off, installed at login only when ticked, removed when unticked, never touches a real TomTom). A saved value is never changed. The 3D arrow stays on (a look, not a behaviour). The version broadcast is gone with finding 6.
- Not done: finding 1 (auto turn-in cost check) waits for the owner's `/dump` output; findings 4 and 10 left alone on purpose.

## 2026-12-09 (site: fixes from an outside review)
- Talent calculator (outside review finding 1): from 701 to 1140 px the three trees stay in one row (cell and gap scale with the screen); with a class chosen the title, Talents/Legacy switch and Rites share a row, the intro is hidden and the click hint moved into the points bar, so trees start at y≈190 and show to row 5 at 1024×768, 1280×720 and 1366×768. `?v=` bumped to `20261209a`.
- Professions, Crafters: a lookup that fails or never answers now gives up after 6 seconds per request, says some items could not be sorted, and logs why in the console. Failed lookups are no longer saved in the browser (new cache key).
- Builds and Macros "updated" date follows a hash of the content files; site checks fail when `build.py` was not run.
- Auction House: a new search clears the old rows at once.
- Addons: the download tray and checkbox are gone; every addon shows one line about what it does. The Download button now follows the newest release found on GitHub (it kept the written-in version before).
- Macros: no empty band above a macro without a description, a check mark after copying, class row inside the page column.
- Talent Calculator: a first visit asks for a class instead of opening Hunter. Builds puts the chosen class in the address.
- Builds cheat sheets: the second stat list is labelled as an alternative, with a line saying which to follow (own wording for Fury and Warlock).

## 2026-12-09 (release approval and owner token)
- Releasing the addon now needs the owner's approval in GitHub (environment `release`), so a pushed tag alone cannot publish a zip. The owner login no longer offers "Remember on this device"; the token lives in the tab only and an old saved copy is deleted. Not changed on purpose: the full git history still holds two old personal commit addresses (owner decided to leave it).

## 2026-12-08 (addon 0.95.0: PvP tab; Auction House default)
- New PvP tab with Alterac Valley numbers and a match list; Alterac Valley counter; upkeep reminders and rare alerts quiet in battlegrounds and arenas.
- Auction House and Professions pages always open on Normal Alliance EU; the dropdown choice is no longer saved.

## 2026-12-08 (builds after the balance patch)
- Followed Wowhead's updated builds (read 8 Dec): Subtlety deep, Marksmanship and weaving Survival raid, both Elemental raid and PvP builds, Enhancement dungeon, Feral tank leveling; "pure bear" became "deep bear" and a "cat first" tank build is new. Other sources were not compared. Addon 0.94.5.

## 2026-12-08 (addon 0.94.4: quest spells, macro icons, talent text)
- Training lists class quest spells (race-bound ones only for that race), outside the train-now count. Macro Book shows real icons for unlearned spells. Training data re-read from Wowhead (31 quest spells added, 313 estimated prices changed, Tiger's Fury no longer listed there).

## 2026-12-08 (addon 0.94.3)
- Mail list: an X takes a character off, "Show removed" brings them back. Macro notes lost their "Test in beta" labels.

## 2026-12-08 (price trends and AHledger terms)
- Professions price lists: a 7-day line per material with "cheap now" / "dear now", linking to the item's chart on AHledger.
- AHledger terms (from 10 Dec): credit links are `nofollow` with the exact words; live prices are dropped after 5 minutes; `prices.json` holds only the owner's own prices (the copied AHledger snapshot and `tools/refresh_prices.py` are gone); "Save as site prices" saves typed prices only. When the live service is down, unpriced materials now show "no price".

## 2026-12-08 (site polish and weekly check)
- Professions: class and spec are in the address (`#bis/druid/feral-tank`); phone material rows put the unit price under the name. Home: the title carries the current-page marker, stacked phone buttons centre their labels. Hunter texts say enchants, not gear.
- The Rehearsal workflow runs every Monday (pages and accessibility); `--only` takes a comma list and a run that checks nothing fails.

## 2026-12-08 (library books)
- Ataeric has been found (The Sepulcher, 43.4, 41.2); The Liminal and the Arcane cannot be collected in Forever. 40 books listed, 39 obtainable.

## 2026-12-08 (macros confirmed)
- All macros confirmed good by the owner: "Test in beta" labels removed from the site and the addon (addon part unreleased).

## 2026-12-08 (addon 0.94.2)
- Released: no "Next point" line on the Talents tab while a talent reset is needed.

## 2026-12-08 (repository cleanup)
- Removed finished screenshots and old one-off documents (all still in git history); backlog rewritten to open work only. The cut themes (`archive/themes/`, recoverable from the git tag of the same name) and the November 2026 review files are removed too.

## 2026-12-08 (phone floating buttons)
- Shopping list and Bound Builds buttons no longer sit on the text while you read: on phones and tablets they stay hidden after scrolling down and return on scrolling up, at the end of the page or after adding to the list.

## 2026-12-08 (two small bugs)
- Builds: a link ending in `#priest` opens that class, like `?class=Priest`. Addon (unreleased): no "Next point" line while the talents need a reset (test 5.157, confirmed in game).

## 2026-12-08 (site: link preview, sound buttons retired)
- Link preview and page descriptions no longer mention the countdown and launch plan; the preview picture address is versioned so chat apps fetch it again. The Home sound buttons (horn and pink square) are removed at the owner's request.

## 2026-12-08 (site: enchant badges and recommendation)
- Professions badges are told apart by shape as well as colour: 1 to 3 solid, 4th outlined, "your call" a blue diamond, "not confirmed" dashed; the legend wraps on phones. Each slot highlights the row we recommend (number 1, except boots: always movement speed, currently Minor Speed because Speed has no known recipe source). Speed is now marked "not confirmed" instead of "your call". Effect text and notes a step larger (`enchants60.js?v=9`). After review: clearer intro, effect text stays together on phones, shorter and quieter "not confirmed" note, brighter outline badges. "Your call" is a hollow blue ☆ instead of "?", and a recommended "your call" row (boots) shows a gold ★.

## 2026-12-07 (site: Bound Builds)
- The Saved builds drawer (Talent Calc and Builds) is now the "Bound Builds" grimoire: a leather-bound panel, and every saved build is a book with a spine in its class colour and gold bands (`talentcalc.css`, heading in `talentsaved.js`, `?v=20261207i`). Macro boxes wrap long lines on desktop too (no sideways scrolling); the Talent Calc phone-tap hint is hidden on mouse devices; Hunter Hub card text says what Builds really offers (raid, dungeon, PvP). All listed enchants checked against client build 1.60.1.71309; recipes with no known source listed last, unnumbered, as "not confirmed yet", raid-only formulas labelled and never promoted. Where an enchant beats ForeverChanges' pick in the same stats it now ranks first and theirs second, both labelled. Hunter gets a one-hand list for dual wielding; weapon blocks say which enchants fit which hands. Professions after review: AHledger credit always shows (site prices are their scans), clearer flags and "no price", spec chips on their own row. Professions fix: weapon picks are filed by the source's slot heading, so Crusader shows under Two-hand for Enhancement, Retribution and Arms (it sat under One-hand); two-hand is listed first and Fury gets a one-hand list. Professions moved to level 60: per class and spec, each slot lists ForeverChanges' first pick, up to three fallbacks of our own ranking and "your call" options (speed, subtlety, riding ...); data in `enchants60.js`, written by `tools/build_enchants60.py`; cost views, Our crafts and the shopping list follow; level 30 and beta wording removed. New site icon: the road-to-infinity logo from the addon replaces the gold R in the browser tab, the home-screen icon and the installed app. Small text a step brighter site-wide (`theme.css?v=4`); Professions material rows keep each price and its "each" on one line, with a gap before the total. Macros phone: the Style patterns cards shrink to the screen instead of widening the page to 440px; top bar links tighten again at 701-780px so 701px keeps two rows. Home top bar at 701-1250px (nav links tighten under 900px so they keep one row, buttons clear the nav): the horn, pink square and class chip sit beside the title (two rows, like the other pages), chip shows its class name. Top bar: the stacked two-row layout now lasts up to 1250px, so the title no longer wraps at 1190-1240px. Top bar: Library Books and News now show on wide desktop screens (1600px and up, where the bar has room), matching the phone menu. Legacy Calc hint follows the device like Talent Calc. Talent Calc on touch screens shows only the tap hint (mouse instructions hidden; `?v=20261207o`). Hunter Hub: "Hunter builds" opens the Hunter view on Builds directly. Talent Calc phone spec tabs: unselected labels a step brighter (`?v=20261207m`). Library ticks show a faint check when empty and a bold gold check when done, with a gap before the title on phone; bottom room only on Builds and Professions, where a button floats (`pages.css?v=18`). Floating buttons stay off the first screen on tablets and short windows too (`pages.css?v=21`). Phone: Builds, Professions and Talent Calc keep 76px of room at the bottom so the floating buttons never cover the footer text (`pages.css?v=17`). Library book ticks sit in a bronze frame so they look tickable (`pages.css?v=16`). Phone tap targets 44px: Talent Calc per-tree reset, Library Reset all and book ticks, Macros Export macros, Auction House toggle; drawer footnote a step brighter (`pages.css?v=15`, `?v=20261207l`). Drawer footnote fixed after a quoting slip showed raw code. Drawer polish: Open button centred, dark bronze scrollbar, empty-state message stronger than the footnote, "Copy all as links" only mentioned once builds exist, drawer width no longer wider than the screen. The buttons say Bound Builds too (one name everywhere); on phones every control in the drawer is 44px and the small print is brighter (`?v=20261207i`).

## 2026-12-07 (site: last reviewer round)
- Phones: the floating Saved builds / Shopping list buttons stay hidden on the first screen (until scrolled 260px); Addons tray buttons 44px. Auction House search hint shorter; the WCLBox credit leads with "WCLBox" (Chinese name in brackets). Still open (BACKLOG): small controls (tree reset ×, Library Reset all and book ticks, Macros Export, Builds search), tab labels a step brighter, Library tick look.

## 2026-12-07 (site: Legacy sepia, phone leftovers)
- Legacy calculator: a sepia wash over the perk trees, a warm vignette and a parchment-gold title (`body.lc-on` in `talentcalc.css`, `?v=20261207i`).
- Phones: Reset/Copy link/Save build buttons, the Talents/Legacy switch, Library Books `/way` chips and Addons Details toggles are 44px; Auction House market and sort selects share a row; the Addons tray is two slim rows; banner emblems align to the top.

## 2026-12-07 (site: swipe between trees)
- Talent Calc on phones: swipe sideways on the trees to move to the next or previous spec tab (70px, quick, mostly horizontal; not on the bottom bar or tooltip); `?v=20261207i`. Checked in headless Chrome with synthetic touch events; a real finger is still to be tried.

## 2026-12-07 (site: small leftovers)
- Home: the Hunter Hub card styles in `pages.css` were leaking onto Home's cards (offset Talents card, three-column grid, small caps); they are scoped to the Hunter Hub now. Home has three even crossroads cards; Library Books lives under Cozy Sleeping Bag only.
- Phones: Macros spec filters and Professions slot links are 44px; the floating Saved builds / Shopping list buttons slide away while scrolling and return when it stops (`nav.js`).

## 2026-12-07 (site: polish batch 1 from the visual identity list)
- Top bar: a "your character" chip (class crest and name, opens your builds or the Hunter Hub) from the class last picked on Builds or Talent Calc (`wf-my-class`, set only when a visitor clicks a class picker on Builds or Talent Calc, never by opening a shared link; drawn by `nav.js`, which updates at once; Talent Calc opens on it when the link names no class).
- Talent Calc: the browser tab icon wears the sigil of the tree you are putting points in, in its colour (the normal icon when none); phone spec tabs show the sigil.
- Content pages: a thin bronze divider with a gold diamond under each intro. Builds: Builds/Macros/Sources, Raid/Dungeon/PvP/Leveling and the search sit in one row. `?v=` bumped (talentcalc 20261207i, pages.css 6, nav.js 3).

## 2026-12-07 (site: newest addon on Home, leftovers)
- Home: a "Latest addon: vX.Y.Z" line under the hero buttons (written-in fallback, then the newest `r2f-v` GitHub release) and a glowing "New" pill on Install the addon until the visitor has opened the addons page for that version (`wf-seen-addon-v1`; no glow with reduced motion). Maintainers: refresh the fallback on each release (docs/maintainers.md).
- Hunter Hub: spec cards aligned to the top so the emblems show whole; link buttons are the bronze ones. Home phone class picker: two rows of named crests. Professions desktop: price column 112px so the arrow no longer hides under 3-coin prices. Addons: slimmer bottom bar until something is ticked. News: two stale lines reworded.

## 2026-12-07 (site polish after the second browser review)
- Home: a Library Books card under Cozy Sleeping Bag. Builds: a "Hunter Hub" link in the banner when Hunter is chosen; Hunter Hub left out of the phone menu.
- Professions phones: 44px chips and add buttons, the Shopping list button moved to the bottom edge. Realm names: one format everywhere (no "(EU) (EU)", no raw ids). Auction House: "Searching the ledger..." replaces the start page while a search runs.
- Shaman text colour lightened to #4C8BFF on Builds, Professions and Macros. Addons: the Road to Forever card is smaller (still the only relic-framed one). news.json: "In the next addon release" lines now read "Now in the Road to Forever addon".

## 2026-12-07 (addon release 0.94.1, site fixes from the browser review)
- Addon 0.94.1: Training "Hide all" button; the title bar always wears the Road to Forever logo (not the spec sigil).
- Talent calculator: switching class left the old calculator's click and hover handlers attached, which threw `reading 'id'` errors; each new instance now removes its predecessor's listeners (`talentcalc.js`, `?v=20261207i`).
- Site: Library Books third reward title fixed; Macros, Addons and Library Books headers centred like the other pages; drop cap removed; Professions intro says the BiS lists are level 30 and the level 60 ones follow; "Coming next" in news.json reworded (game is live); Library Books, Hunter Hub and News added to the phone menu (More group); Builds shows only "Choose your calling" before a class is picked; class pickers on phones are two rows of named 44px+ buttons; macro code boxes wrap on phones and have a thin scrollbar on desktop; Addons install path breaks at the backslashes; bottom room under the floating Saved builds / Shopping list buttons on phones; talent rank counters 12px.
- CI installs pillow for the image tests. Browser reviewer set up: `DESIGN-BRIEF.md` (reports in `reviews/`, not committed).

## 2026-12-07 (addon release 0.94.0 prepared, not tagged: phases 8 to 10 of the visual overhaul)
- TOC version 0.94.0, addon changelog section 0.94.0, news entry. The minimap dot now works for a LibDBIcon button too (the data object's icon changes to `logo64dot.tga`, new file); it showed nothing for the owner because another addon supplies the minimap button. The title bar keeps the spec sigil once points are spent, so the new logo only shows before that.

## 2026-12-07 (addon visual overhaul, phase 10: polish, unreleased)
- `UI.Motion` / `UI.Fade` (own hidden driver frame, nothing on game frames): window open 150 ms, page change 120 ms, spec painting crossfade 350 ms, talent ring pulse 250 ms, reminder pulse 400 ms; none of them in a fight except the reminder pulse. Settings: **Interface sounds** (`settings.sounds`; off on a new install, kept on for an existing profile; `UI.PlaySound` gated, at most one sound a second) and **Reduce motion** (`settings.reduceMotion`); a tick or chime per talent point. The size note moved into the sliders' tooltips.
- New logo (`addon/art/logo.svg` recoloured: stone disc, bronze rim, gold road and infinity sign; `export_logo.py` rewrote `logo64.tga` and `logo128.tga`), and a gold waiting dot on our own minimap button (talent point to spend or spell to train). New installs put the waypoint arrow at y 260 (saved positions untouched; the HUD defaults were already inside the screen). README and the addons page text rewritten for the new pages; layout preview runs with motion off. Tests: sounds, motion, dot, defaults, no font under 12.
- After the Claude Desktop screenshot review: Restoration's Nature's Swiftness heal was filed under Damage (its group label `Cooldowns` maps to Damage) and the cure macro under Class QoL: now `Healing` and `Dispel` in `data.py` (rebuilt). Macros: our own padlock tile (`codex_locked`, `make_codex.py`) instead of the game's question mark for entries the client cannot name (Codex), slot meters 10 px high with a hairline track. Home: cards 24 px taller, shortcuts moved down and the XP bar the full width of the plate (no empty band). Tests: hiding every Training spell, the pinned heading.

## 2026-12-07 (addon visual overhaul, phase 9: Training, Macros, dialogs, unreleased)
- One dialog skin: `Deco.Dialog` (Codex: stone and the panel frame, no stock dialog backdrop; Classic: the game's backdrop as before; menus get a hairline) and `UI.Dialog` for Confirm, the name prompt, Copy, Import, the chat copy box and the HUD edit bar; `Deco.Box` dresses the multi-line paste boxes. A test fails if any file outside `Widgets.lua` builds a bare `DialogFrame`.
- Training tab: one list (icon, name and rank, level, cost right-aligned in coin icons), header plate ("N spells to train now, cost" and "You have X" in `good` or `bad`, follows `PLAYER_MONEY`), the heading of the block you are in stays pinned, "Later" folded until opened, scroll position kept, "~" explained in the tooltip. Per-spell hide (`cdb.training.hidden`, additive; `Training.All(showHidden)`) removes a spell from the page, Home and the minimap line; a "Show hidden (n)" button undoes it.
- Macros page: section tabs across the top (replacing the side icons), 3 columns x 6 rows (18 a page; the owner preferred it to two columns although the longest names can be cut), entries for unlearned spells last, two thin slot meters and one footer line, mouse wheel turns the page. The "You also have macros for ..." paragraph is gone (the class buttons' tooltips carry the counts; `OTHER_CLASSES` removed from `Locale.lua`). New Theme roles `good` and `bad`.

## 2026-12-07 (addon visual overhaul, phase 8: HUD, unreleased)
- HUD edit mode (`/r2f move`, button on Tweaks > Reminders; 8 px grid; Done / Revert / Reset positions; ends in combat), one 40 px icon slot with state colours from Theme roles (`hudMissing`, `hudWarn`, `hudReady`, `hudIdle`, `hudPlate`) and outlined HUD fonts (`R2FHud*`), safe defaults for NEW installs only (`Library.HudPos`, seeded when there is no saved data: everything and every sound off, centred row at y -140, procs stacked above the centre). Saved positions are never moved (tested). Banner, flight timer and arrow text restyled; the arrow's first three waypoints show a clear hint. Tests 34167 passed, 0 failed.

## 2026-12-06 (addon size job, unreleased)
- Every addon TGA is written run-length encoded (`addon/art/tga_rle.py`) and without alpha when opaque: addon 13.02 MB to 7.93 MB, pixels unchanged; test for power-of-two, type and a media budget (`MEDIA_BUDGET_BYTES`). Confirmed in game (5.141).

## 2026-12-06 (addon overhaul phase 7: Tweaks, unreleased)
- Tweaks has a text rail of categories (Quests, Vendors and mail, Chat and screen, Bags, Action bars, Alerts, Reminders, Arrow, Game) with an "on" count each; rows run the full width; options (alert size and outline, each reminder's lock and sliders) unfold behind a chevron and show only while the feature is on.
- Reminders is one list with a status and a chevron per row; group buffs are a grid of class crests and buff icons.
- Reset page is a small button in the page header and asks first. The Arrow page has a live preview.
- The rail got its own strip and a band on the chosen row, and the page its own thin scroll bar, after the first in-game look (the rail read as page text; the game's scroll bar drew stray icons).
- Waiting for the in-game round (5.136 to 5.139).

## 2026-12-05 (addon overhaul phase 6: Talents and class identity, confirmed in game 2026-12-06, unreleased)
- 27 spec paintings (256 x 256, 24-bit TGA) and a sigil atlas from the site's own art (`addon/art/make_spec_art.py`); hues, scrims and cells generated into `SpecData.lua` by `build.py` from `specs.css`. Addon 13.0 MB (budget 15).
- New `Spec.lua`; Talents: leading tree (relic frame, hue rim), ledger line, button regroup, Codex cells; title bar sigil, Home plate art, class-colour tab mark and plate edge.
- Waiting for the in-game round (5.130 to 5.134), as is phase 5 (5.124 to 5.129).

## 2026-12-05 (addon overhaul phase 5: Traveller's Page, unreleased)
- Home rewritten: character plate, Train now card, Next talent card, three shortcuts, version footer; one gold frame on the card that wants action.
- Settings page holds everything: look, combat, minimap, macros, maintenance, alts, class setup. Setup tab removed; Quick settings are the new Tweaks > Game page. `/r2f settings` opens the settings page.
- First login of a new install opens Home once (additive `settings.welcomed`); size 70 to 130%, opacity 70 to 100% with old values clamped; training and talent lines in the minimap tooltip.
- Bug fix from the in-game round: `cdb.followLink` was read but never written since 0.56.2, so no next talent point ever showed; the board now saves it. New "your talents differ" state.
- Layout check at 0 findings (Priest, Shaman, Hunter) and now blocking in CI. Waiting for the in-game round (5.124 to 5.128).

## 2026-12-05 (addon release 0.93.0: overhaul phases 3 and 4)
- Released the two entries below that are marked unreleased (Codex foundation and the new window shell), both confirmed in game. addons.html fallback updated to 0.93.0.

## 2026-12-05 (addon overhaul phase 4: Shell, unreleased)
- The main window is 680 x 560: title bar, tab strip, combat band and one 656 x 480 page rectangle; every page reflowed onto it. New `UI/Options.lua` behind a cog (look, size, opacity, combat, Reload UI), size clamped to 85% of the screen height, close-in-combat on by default.
- Saved data: additive `settings.combatClose`, `combatReopen`, `shellRev`; the saved window spot is cleared once, HUD positions untouched (tested).
- Layout check at scale 1.0: only the two Home training lines are left (Priest and Shaman); the Shaman labels past the Tweaks scroll area are fixed. Waiting for the in-game round (5.120 to 5.123).
- Confirmed in game over three rounds; phase 4 closed.
- First screenshots: ornament removed from the divider, bottom buttons raised, rank numbers in the body font. Closing and reopening around a fight confirmed.

## 2026-12-05 (addon overhaul phase 3: Codex foundation, unreleased)
- The Codex skin replaces Azeroth Reforged: palette and font roles in `Theme.lua`, a rewritten skin engine (`UI/Deco.lua`), widget kinds in `UI/Widgets.lua`, four bundled OFL fonts, 22 textures drawn by `addon/art/make_codex.py`. Classic stays complete; both share one layout.
- Saved data: additive `settings.themeRev`; everyone moves to Codex once with one chat line; tested with a frozen 0.92.0 save.
- Azeroth art moved to `archive/themes/`. Waiting for the in-game round (5.116 to 5.119).
- First screenshots: stock red art showed under secondary buttons and a stock blue hover on the sidebar; both fixed. Secondary made opaque stone with gold text, a Codex close button added, the layout preview draws our textures, a test pins where danger may be used. Phase 3 closed.

## 2026-12-05 (addon release 0.92.0: overhaul phases 1 and 2)
- Released the entries below that were marked unreleased (phases 1 and 2, the talent read fixes). Phases 1 and 2 confirmed in game; 5.114 closed as covered by the automated test. addons.html fallback updated to 0.92.0.

## 2026-12-05 (addon: two fixes from the phase 2 screenshots, unreleased)
- Classic kept Azeroth's fonts after switching back: the game font is now set explicitly on our font objects.
- Empty scroll bar on a Tweaks page that fits: the bar is shown or hidden by page height.

## 2026-12-04 (addon overhaul phase 2: theme and weight cut, unreleased)
- Five looks, the gallery, ten fonts and six arrow sprite sheets moved to `archive/themes/` (git tag `archive/themes` is the last commit with all of them). Classic and Azeroth Reforged remain; Home has a two-button choice.
- Saved data: a cut look loads as Azeroth Reforged, a cut arrow as Gilded, places and sizes untouched; test with a frozen old save.
- Dead layout code removed (tile, tab, chain and contents navigation, per-look Home layouts and control placement). Addon folder 39 MB to about 7 MB. In-game tests 5.113 to 5.115.

## 2026-12-04 (addon: safer stray-talent filter, unreleased)
- A node is now skipped only when it is past the median limit and also detached (over 1.5 times as far out as the farthest kept node), so a real bottom row cannot be dropped. Tests run it over all nine classes' trees (laid out from `TalentData.lua`) and over real position dumps of Hunter, Paladin, Priest and Shaman (`addon/tests/talent_positions.json`).

## 2026-12-04 (addon: Priest talent read fix, unreleased)
- The Priest tree holds a second Holy Specialization parked at posY 21300, 5.4 times the median row, under the old limit of 8. It counted as an eighth row and the reader refused the tree. The row limit is now 3 times the median (columns stay at 8). Replaying the owner's talent dump: 18 / 17 / 17 talents, share-code hash matches. Test added.
- Owner confirmed phase 1 tests 5.109 to 5.111.

## 2026-12-04 (addon: layout preview test tool)
- `addon/tools/layout_preview.py` (with `addon/tests/layout_stubs.lua`) resolves where every frame of the addon's windows ends up without the game, draws each page, and with `--check` fails on overflow, cut-off text, window size, overlapping buttons and broken anchors. Limits and reasoned exceptions: `addon/tools/layout_budget.json`.
- New CI step, allowed to fail until phase 4; the release-tree check now rejects developer tools in the addon folder. No addon code changed.

## 2026-12-04 (addon: visual overhaul, phase 1 "Repair", unreleased)
- Plan: `docs/reviews/2026-12-addon-visual.md`; state: `docs/reviews/2026-12-addon-visual-progress.md`.
- Talents page 630 to 600 high (it ran past the 664 window). Tweaks is a 650 x 600 page with the scroll view inside it; the Alerts text options moved to a second column.
- Launch countdown removed from Home and every look, with its strings, drawing helpers and tests. Empty "Next talent point" heading fixed. A failed talent read stays quiet until its retries are used up.
- Leftovers removed: `media/upgrade.tga`, the `bizBack` colour role, the retired `bis` tab key, the `/r2f plan` help line, "BiZNav" and "best in slot" texts.

## 2026-12-04 (site: visual identity overhaul done)
- The five-phase overhaul (`docs/reviews/2026-12-visual-identity.md`) is approved and closed. Design rules are now in CLAUDE.md; later ideas in BACKLOG.
- Drop caps only on the Library Books and Macros intros. Fixed the `WH.Gatherer.addData` script error on talents.html and builds.html (a no-op stub in the calculators' data loader).

## 2026-12-04 (site: visual identity, phase 5 "Content pages", last phase)
- Builds: class banner, ribbon spec tabs, parchment cheat sheets. Library Books: illuminated tome. Macros: scroll inscriptions, wax-seal Copy, spell icons. Professions: ledger with coin glyphs. Addons: relic card and stone ledge.
- Auction House as The Broker's Ledger, Hunter Hub as the class-hub template, own icons for external sites, drop caps, fade-in, 16px body text, framed class chips, dust on the homepage. New `pages.css`.
- Summary and open points: `docs/reviews/2026-12-visual-identity-progress.md`.

## 2026-12-04 (site: five more addons)
- addons.html "What we use" adds CrateScope, DungeonJournal, Forever Fishing, QuestieDB and Books on Map Forever, now grouped (Questing & maps, Dungeons & combat, Professions & gold, Collections). library-books.html links to Books on Map Forever.

## 2026-12-04 (site: visual identity, phase 4 "Shared chrome")
- Phones: the sideways link strip is replaced by a menu button and a leather drawer (`nav.js`). Desktop: leather nav band, see-through over the homepage art. New stone plinth footer.
- Homepage sound buttons restyled as a bronze horn and a pink gem (same behaviour). Talented perk switch moved into a "Rites" popover on talents.html.
- Empty states on Builds and Auction House, bronze buttons instead of blue links, and a line sigil for each of the 27 specs.
- Report: `docs/reviews/2026-12-visual-identity-progress.md`.

## 2026-12-04 (site: talent art on the Builds page)
- builds.html build calculators now use the full tree component: spec painting, title, scrim and frame, three trees side by side (one with spec tabs on phones), the build's main spec lit. Paintings load only for calculators near the screen. Spec tabs are bronze book-edge tabs with a thin spec-colour line (talents.html phone view too).
- New link preview image (`assets/og.jpg`, from the arrival painting). Removed the unused `assets/hero-1..4.webp` and the alternate forest source.

## 2026-12-04 (site: visual identity, phase 3 "Homepage")
- New homepage: four journey paintings (`assets/hero/`, from `assets/hero-src/`, three sizes with srcset) in the same 2-day rotation, title, status plaque and "Begin your build" / "Install the addon" in the right half (above the art on phones). Below: portals, tool shelf, nine class crests, latest news from `news.json`, external links with our own line icons (no Google favicons), Cozy Sleeping Bag note. The floating side panels are gone. Unmute and pink square unchanged.
- `tools/rehearse.js` home checks rewritten for the new layout.

## 2026-12-04 (site: visual identity, phase 2 "Talent calculator")
- talents.html: each tree is a framed page with its own artwork (`assets/art/specs/`, 27 webp, owner's art) and title; per-spec scrim and light in `specs.css`. The spec with most points lights the page and gets the relic frame, the others dim. New talent slot states, sticky points ledger with a 51-point rail, game-style tooltips, one tree at a time on phones.
- Class pickers (talents, builds, macros) on one row; crests only on narrow screens. Share links, storage keys and the addon unchanged. Report: `docs/reviews/2026-12-visual-identity-progress.md`.

## 2026-12-04 (site: visual identity, phase 1 "Foundation")
- Whole site moved from navy and flat yellow to stone and bronze. New `theme.css`, linked last on every page, defines all design tokens (old names like `--bg` and `--gold` are aliases), the stone background (noise + vignette), three frame tiers, buttons, inputs, type scale and hover/focus/motion basics. Textures in `assets/ui/`.
- Pills and rounded corners squared off (2px), new fonts (Cinzel Decorative, Marcellus SC, Alegreya Sans), top bar recoloured. No layout or feature changes. `tools/rehearse.js` contrast check now reads the page colour from `<html>`.
- Report: `docs/reviews/2026-12-visual-identity-progress.md`.

## 2026-12-03 (addon 0.91.0: Wowhead talent order; Mr.BiZ parked)
- Addon: recommended builds with a Wowhead guide order are learned and previewed in that order (`TalentData.orders`, `Calc.GuideOrder`, `Talents.LearnList`).
- Mr.BiZ parked in `archive/mr-biz/` (tag `archive/mr-biz` = last commit with it wired in): `bis.html`, its data pipeline, the Gear tab, upgrade arrows and score, character panel and marks, wishlist tracker, recorder, BiZMe research and their tests. Our item data was not good enough and other addons do this better. Kept: the waypoint arrow, Professions BiS enchants, the Auction House search (`tools/wclbox_pull.py`). Not tested in game.

## 2026-12-03 (site: talent order on every build)
- builds.html: each build has a collapsed "Talent order" list (level, talent, rank). Wowhead's own order where its guide has one (`talent-orders.js`, made by `tools/class_guides/orders.py`), otherwise ours (deepest talents first, same rule as the addon).

## 2026-12-03 (addon 0.90.0 released, tag r2f-v0.90.0)
- Macros split into General and one tab per spec, many more of them (community macros), level 60 recommended builds, the hotfix corrections below and the Clearcasting stand-in fix. Untested in game (TESTING 5.108).

## 2026-12-03 (macros checked against the hotfixes since launch)
- All class macro texts compared with Blizzard's hotfix notes up to 2026-12-01. Fixed: Windfury Weapon and Windfury Totem stack (10 Nov); Wrack speeds up the dots; Wild Growth has a cast time ("Drop form and heal"). Elemental: "Flame Shock > Lava Burst" removed and "Elemental Mastery" macros now cast Lightning Mastery (2 Nov changes). Not tested in game.

## 2026-12-03 (site: Builds and macros rebuilt for all classes)
- builds.html: level 60 only, spec tabs in talent tree order, Raid / Dungeon / PvP tabs, stat order, rotation and macros for all nine classes. Level 30 builds removed.
- Macros: split into General and one section per spec (`macro_merge.py`); community macros added, repeats pruned. Not tested in game.
- Addon side of the same change is on `main` but unreleased (see the addon changelog).

## 2026-12-02 (addon 0.89.1 released, tag r2f-v0.89.1: Clearcasting warning)
- Shaman Clearcasting (Elemental Focus) warning (`Clearcasting.lua`): aura readers out of combat, and in combat a stand-in, since buffs are hidden there: a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack) below 80% of the cost remembered while the buff was known absent. Untested (the owner does not have the talent yet); `/r2f debug clearcasting` lists each reader.

## 2026-12-02 (addon 0.89.0 released, tag r2f-v0.89.0)
- Maelstrom Weapon warning works in combat (owner confirmed). Finding: in combat every aura reader (`GetUnitAuras`, `UnitBuff`, `AuraUtil.FindAuraByName`, by spell id) is hidden, but spell data is not: at 5 stacks Lightning Bolt is instant, so `Maelstrom.lua` reads its cast time (`/r2f debug maelstrom` lists each reader). Nature's Swiftness looks the same.
- New Shaman weapon imbue reminder (`Imbue.lua`, Reminders tab, `/r2f imbue`, `/r2f imbue lock`): a red "No imbue" icon when the main hand has no imbue, in or out of combat. Uses `GetWeaponEnchantInfo`; any imbue counts (Windfury, Rockbiter, Frostbrand, Flametongue). Main hand only. Not yet tried in game.

## 2026-11-30 (addon, unreleased: Maelstrom Weapon warning)
- Shaman: an on-screen warning and raid warning sound (can be unticked) at 5 stacks of Maelstrom Weapon (`Maelstrom.lua`, Tweaks > Class icons, on by default, `/r2f maelstrom`, `/r2f maelstrom lock`, `/r2f debug maelstrom`). Not yet tried in game: it is unconfirmed whether this client lets addons read buffs in combat (TESTING 5.104).

## 2026-11-22 (level 30 builds from RankedBoost: two applied)
- Restoration Druid and Beast Mastery Hunter level 30 talent codes now follow RankedBoost (owner's choice); Arcane Mage, Fire Mage and Assassination Rogue left as they were. `builds_from_rankedboost.py` skips level 60 (Wowhead owns it) and takes `--only`. `TalentData.lua` regenerated. The rotation text of those two builds was not rewritten. `/wm` ground markers confirmed working by the owner (`/wm 8` = skull).

## 2026-11-22 (addon 0.88.1 released, tag r2f-v0.88.1)
- Release `r2f-v0.88.1` published (pre-release, `RoadToForever-0.88.1.zip`): the flight timer ships 72 learned flight times (`FlightData.lua`, read from the owner's account file; times are account-wide in `R2FDB.flightTimes`), so those routes count down from the first flight. All Alliance; Horde and unflown routes are still learned in game. `addons.html` fallback moved to 0.88.1.

## 2026-11-22 (addon 0.88.0 released, tag r2f-v0.88.0)
- Release `r2f-v0.88.0` published (pre-release, `RoadToForever-0.88.0.zip`): BiZMe, Util.lua, planner removal, macro trims. CI was red on luacheck (undeclared API globals, long lines); fixed, green on the release commit. Real bug found by it: the Mr.BiZ rank line in item tooltips never got its colour (GearScore.lua).  `addons.html` fallback moved to 0.88.0.

## 2026-11-21 (owner test round: macros trimmed, Builds page grouped)
- Macros: removed the universal macros nobody uses: Smart target enemy, Assist mouseover / friendly target, Clear dead target, and the whole Focus group (Set focus, Clear focus, Target focus, Assist focus). Class macros with focus are untouched.
- Builds page: one heading and one spec button per spec (Arms, not Arms Arms Arms); its builds (PvE, PvP, Raid, Dungeon ...) sit under it with the cheat sheet once at the end.

## 2026-11-21 (level 30 cheat sheets re-checked)
- Builds: the 26 level 30 cheat sheets were checked against Wowhead's Forever leveling guides (rotations only: Wowhead gives no level 30 stat order). Changed: Discipline (Penance from 30, wand-first), Demonology (Searing Pain for Demonic Brand), Destruction (do not open with Immolate), Restoration Shaman (Riptide), Arms (Mortal Strike, Victory Rush, Spearing Strike), Fury and Protection Warrior, Protection and Holy Paladin, Fire Mage (Blast Wave removed, Heating Up rotation), Arcane Mage (2 Blast stacks), Balance and Restoration Druid, and the Hunters (Arcane Shot every third rotation with Summon Hawk). Every intro notes the check.

## 2026-11-21 (nine new level 60 cheat sheets)
- Builds: cheat sheets written for the nine level 60 specs that had none (Discipline, Demonology, Arcane, Assassination, Subtlety, Balance, Feral Cat, Survival, Arms): stat order from Wowhead's stat priority pages, rotation, opener and cooldowns from its rotation pages, in `GUIDES` (builds.html). Confidence medium; ability icons resolve from each class's talents and rotations, so a few may show as text chips.

## 2026-11-21 (level 60 cheat sheets re-checked)
- Builds: all 18 level 60 cheat sheets in `builds.html` (`GUIDES`) plus the Druid Feral bear one now use the stat order from Wowhead's Forever stat priority pages instead of the Classic order (new caps such as 17% Hit for casters, 8% / 6.5% Expertise for melee, 440 Defense; Spell Piercing and Haste added). Tanks use Wowhead's Balanced list. Intro text says the source and that Wowhead calls level 60 numbers a best estimate. Rotations untouched.

## 2026-11-21 (Professions BiS re-scrape)
- Professions: re-read ForeverChanges' BiS pages (build 71037, now 21 PvE spec pages; its PvP lists are gone) and its Enchanting recipe data. Every BiS enchant is still on the lists; skill levels all match. Fixed values: Bracer Lesser Intellect +5 -> +3, Cloak Defense +60 -> +30 armor, Cloak Lesser Protection +20 armor, Chest Minor Stats +2 -> +1. Because of that Cloak Defense and Chest Minor Stats are no longer "same bonus" stand-ins in `LADDER`. "Checked" date on the page is now 21 Nov 2026.

## 2026-11-21 (Mr.BiZ refreshed to ForeverDB build 70959)
- Mr.BiZ data refreshed (`bis/README.md` steps 1-4): all 27 specs x 51 levels re-downloaded (build 1.60.1.70862 -> 70959), parsed, 245 new item sources read, `found_sources.py` and `items_build.py` re-run, `UPDATED` 2026-11-21; 9,505 runs, 12,974 rows. ForeverDB's lists dropped some picks (the "Paragons of Power" and Atiesh quests among them); the 52 `places.json` entries nothing uses any more are parked in `bis/own/places_parked.json` (build_bis refuses unused places; move one back if its item returns). Some sources moved (Petrolspill Leggings is now a Mechano-Frostwalker world drop, Barbaric Cloth Gloves drop in Ragefire Chasm); four addon tests that pinned the old ones were updated.

## 2026-11-21 (level 60 builds from Wowhead, three macros)
- Builds: the 19 level 60 builds in `builds.html` now use the first (standard PvE) build of Wowhead's Forever guide for their spec (`addon/tools/builds_from_wowhead.py`, dry run / `--apply`; ranks capped at the live maximum, all 19 legal 51-point fills). Level 30 builds unchanged (still RankedBoost, 0.84.2). The `rotation` text of all 19 was rewritten to match (new note, removed Blast Wave / Wild Growth which the new builds do not take, added the key cooldowns and buffs the builds now take). Comparison: `docs/reviews/builds-recheck-2026-11-21.md`.
- Builds, all Wowhead variants: 85 more level 60 entries (`addon/tools/builds_variants_from_wowhead.py`, idempotent, marked `wh: 1`): every raid / dungeon / PvP / leveling / named variant (Shockprot, Impale, Weaving, ...) of every spec, labelled in the title and the note; identical codes are merged ("Raid / Dungeon"); specs we had no entry for (Discipline, Demonology, Arcane, Assassination, Subtlety, Balance, Feral Cat, Survival, Arms) now have builds. PvE variants copy the spec's rotation, PvP variants and the new specs have none yet. The 19 main entries say which Wowhead build they are in their note.
- Addon housekeeping: new `Util.lua` (loaded after Locale) holds one `R2F.Util.isSecret`; the eight private copies (ActionBars, Buffs, CombatBanner, Diagnostics, GameplayExtras, GameplayTravel, Recorder, Timers) now use it. The `safe` helpers differ per file and stay. Unreleased.
- Macros (`data.py`): Rockbiter Weapon (Shaman buffs), "Aspect: Hawk in combat, Pack out" (Hunter buffs), Deeprun Rat Catcher's Flute with a star mark (Misc / UI, all classes).

## 2026-11-17 (the launch planner is gone, addon changes unreleased)
- Removed because levelling is done: the site's Launch plan page (`launch-plan.html`, its steps / waypoints / weapons / schema data, `progresscodec.js`, `tools/plan_snapshot.js`) and its links (top bar on every page, home start-here strip, Hunter hub, Addons page text).
- Addon: the Plan tab, Follow the plan, Duo progress, the route log (`/r2f route`), the quest weapons on the plan and the "Arrow follows the plan" tweak, with `Plan.lua`, `PlanData.lua`, `Progress.lua`, `RouteLog.lua`, `QuestWeapons.lua`, `QuestWeaponData.lua`, `UI/Plan.lua`. Kept: BiZNav and the map / dungeon-entrance lookup Mr.BiZ uses, now in `Waypoint.lua`. Home's plan card became a "Gear upgrades" card that opens Mr.BiZ.
- Build and checks: `build.py` no longer runs `gen_plan_data.js` or `build_quest_weapons.py`; `check_links.py`, `rehearse.js`, CI paths and the tests were trimmed to match. Saved plan / route data in old SavedVariables files is ignored.
- Left on purpose: `bis/quest-weapons.json` and its Wowhead tool (research data, no longer built into anything), and old news entries and CHANGELOG lines that mention the plan.

## 2026-11-15 (BiZMe: Mr.BiZ for you, offline data research; addon changes unreleased)
- Plan, inventory, audit and research in `addon/BiZMe/docs/`. Addon: Next upgrades view, Viewing as, Guide me, tooltip rank line, BiZ codes (details in `addon/RoadToForever/CHANGELOG.md`, "Unreleased").
- Data (`bis/`): places 9 -> 335 plus profession trainers; QuestieDB decoded from its `.toc` (`questiedb_decode.py`), the client's vendor table + map bounds (`collectable_vendors.py`), ForeverMyBis and QuestieDB as source tiers in `found_sources.py`; unknown-source rows 1,718 -> 967. Site: BiZ code import ("Paste") and export ("Copy this set"), credits for Questie, ForeverDungeonJournal, ForeverMyBis.

## 2026-11-13 (addon 0.87.3 released, tag r2f-v0.87.3)
- Release `r2f-v0.87.3` published (pre-release, `RoadToForever-0.87.3.zip`); the first release since 0.86.1, so it also carries 0.87.0 (flight timer, rare finder), 0.87.1 (talent dump) and 0.87.2 (talentcheck, Hunter reader fix). CI had been red since the 0.87.0 work landed (undeclared API globals and two long lines): fixed in `.luacheckrc` / wrapped, green on the release commit. `addons.html` fallback moved to 0.87.3.

## 2026-11-13 (addon 0.87.3: talentcheck ignores backwards arrows)
- First in-game result on the owner's Hunter: 50 talents and 7 of 8 arrows match (52 nodes, 2 of them parked); the one difference was the game listing Bestial Wrath -> Intimidation next to Intimidation -> Bestial Wrath (impossible as a requirement). `Talents.CompareWithData` now reports a reversed copy of one of our prerequisites as a note (`reversed`), not a difference.

## 2026-11-13 (addon 0.87.2: /r2f talentcheck and the Hunter talent read, Track B)
- `Talents.lua`: `/r2f talentcheck` (`Talents.Check`, `CompareWithData`, `ReadEdges`) compares the live C_Traits tree with `TalentData.lua` by cell (rows and columns ranked like the reader does): name, max rank, prerequisite arrows (`visibleEdges`). The game wins; result in `R2FDB.talentCheck`. The points-needed field is not compared (the game's `spentAmountRequired` is points still missing).
- Reader fix: nodes the game parks far off the grid (over 8 times the median coordinate: Hunter's second Lightning Reflexes at x 102800 and Improved Serpent Sting at y 39300) are skipped; before, `ReadTrees` returned nil for the Hunter. Findings: `docs/talent-audit-hunter-2026-11-13.md`. Tests: `test_talent_check` (stub now reports prerequisite edges).

## 2026-11-13 (addon 0.87.1: talent dump, Track B step 1)
- `/r2f debug talentdump` (`Diagnostics.lua`): read-only copy of the live C_Traits tree into `R2FDB.talentDump[CLASS]` plus the field names the game exposes. First step of the in-game talent audit (`docs/plans/claude-code-wclbox-handoff.md`); the owner runs it per class (`addon/dev/TESTING.md` 5.82), then `/r2f talentcheck` is built on the fields that exist. Tests: `test_talent_dump`.

## 2026-11-13 (item data moved from Wowhead to WCLBox)
- `bis/items.json` is now built from WCLBox's open item API: 11,622 live weapons and armor at build 1.60.1.70888 (was 12,684 beta-era ids, 19% of which no longer exist). New tools: `bis/tools/wclbox_pull.py` (resumable, ~1 request/s, no retries, skips a failed item and stops after 5 in a row, `--keep-cache` finishes the cached build), `wcl_parse.py` (tooltip -> record, WCLBox's Equip wording), `wclbox_diff.py` (`bis/own/wclbox-diff.md`). `items_build.py` rewritten (`src: "wcl"`) and also writes `bis/quality.json`.
- Diff findings (`bis/own/wclbox-diff.md`): quality, levels and main stats agree on ~99.5%; the old armor mismatches were bonus armor stored apart (285 of 346); the old dps was computed from client tables and is a few percent off, WCLBox prints the game's value; many old spell-power staves lost it in the live build. 595 items carry Equip lines no rule maps yet (spell crit, spell hit, ranged attack power).
- Mr.BiZ is unchanged: `build_bis.py` takes picks from ForeverDB and never read `items.json`. `bis/own/rerank-review.md` lists how many picks WCLBox flags changed/new/absent (ForeverDB lists are build 70862). Owner decision: Mr.BiZ keeps picking from ForeverDB.
- `bis.html` (rarity colours) and `professions.html` (slot, levels, bags, "Use:", rarity) read WCLBox in batches of 100 instead of the Wowhead tooltip endpoint; WCLBox credit added to both. localStorage `wf-item-meta-v4`. Wowhead hover tooltips (`tooltips.js`) stay.
- `ah-items.json` (Auction House fallback) now has all 21,855 items.
- Retired: `wh_items.py`, `wh_quality.py`, `wh_tooltip_pull.py`. `wh_quest_weapons.py` stays (own copy of the two helpers). Build 70938 exists since 2026-11-13 and is not pulled yet.

## 2026-11-13 (data-source rule changed, terms read)
- `bis/DATA_SOURCES.md`: the "never depend on anyone / websites are checks" rule is dropped by the owner; new rule is use open sources with credit and inside their terms. Wowhead's robots.txt and the Fanbyte EULA and WCLBox's usage conventions were read in Chrome and are recorded there. `auction-house.html` credit now uses WCLBox's requested wording and links each result to its WCLBox page.

## 2026-11-13 (new page: Auction House)
- `auction-house.html` (nav: after Professions): search an item by name, see live AHledger min buyout, median, listed count and sales/day. Market picker shares `wf-prof-market` with Professions (default `forever.normal.alliance.eu`); results cached 5 min per market; query kept in the URL hash.
- Names come live from WCLBox's open item API (`wowforever.wclbox.com/api/open/v1/items?q=`, every Forever item, English or Chinese, 100 per page, 5 requests/s/IP; credited on the page). `ah-items.json` (GENERATED by `tools/build_ah_items.py`, run from `build.py`) is only the fallback when WCLBox cannot be reached: all `bis/items.json` armor and weapons, `MATS`, quest weapons and crafters' recipe items.
- `tools/sync_topbar.py` PAGES and every page's nav got the new link.

## 2026-11-13 (Professions: beta data cleared, live prices)
- `crafters.json`: removed the three beta characters (Falseaim, Venom Oathbreaker, Venom Falselight); only the live Wrongaim (Vipershot) export stays. `professions.html`: hand-typed `CRAFTERS` base list (Venom, beta recipes) emptied; crafters now come only from live exports.
- `prices.json`: rescanned from AHledger `forever.normal.alliance.eu` (observed 2026-11-12); `DEFAULT_MARKET` is now the EU Normal Alliance market (visitors who picked a market keep theirs); Sulfuric Acid kept at the owner price (`LIVE_OFF`); added `sthread`.

## 2026-11-12 (Mr.BiZ: sources for items ForeverDB leaves unknown)
- New `bis/tools/found_sources.py` writes `bis/found_sources.json`: for every pick still "source not known yet" it takes our own recordings
  (`bis/own/recorded.json`, "Seen in Forever"), then ForeverDungeonJournal's boss loot, shared dungeon loot and quest rewards and AtlasLoot Continued ("Clue"),
  then hand-added lines in `bis/own/web_sources.json`. `build_bis.py` applies it only where the source is unknown; each line carries a
  `via` credit. 593 -> 460 distinct items unknown (133 placed: 88 Journal, 35 recordings, 10 AtlasLoot Continued).
- `recorder_import.py` keeps what an earlier run wrote (larger count wins), default input is now the Forever client's WTF folder; `--fresh` rebuilds.
- Checked 2026-11-12: foreverdb.net item pages, Wowhead (404 for these ids), wowforevertalents.com, wowf.io, foreverchanges.pro: none lists a source for
  the items ForeverDB marks "hidden item, revealed 7-8 November". Only a player who owns one can supply it.

## 2026-11-09 (Launch Plan: Green Hills page tracker)
- `launch-plan.html`: "Green Hills pages" frame (fixed on the right at >=1260px, folded block above the page otherwise). Pages I: 1,4,6,8; II: 10,11,14,16; III: 18,20,21,24; IV: 25,26,27, checkboxes saved in localStorage `wf-green-hills-pages-v1`.

## 2026-11-13 (addons page: CurseForge addons are links, daily check stopped)
- `addons.html`: the five CurseForge addons (AtlasLoot Continued, Forever Bestiary, Leatrix Maps, Questie, ThreatMaster) are plain cards. The name button links to the CurseForge project page, and the card says to download the WoW Forever (1.60.x) file there by hand. Removed their Select box, Download button, file links, "Forever version" lines and the "Versions checked on CurseForge" line.
- The "Addon version check" scheduled task is disabled (owner's request). Only Road to Forever is still checked, and it updates itself in the browser from GitHub releases.
- `docs/addons-page.md` rewritten to match; `CLAUDE.md` index line updated.

## 2026-11-10 (addons page: Road to Forever fallback 0.86.1)
- `addons.html`: Road to Forever card fallback (link, `.ver-tag`, version line, zip name) moved from 0.84.3 to 0.86.1 (tag `r2f-v0.86.1`). The CurseForge version check was blocked this run, so the "Versions checked" date was left as it was.

## 2026-11-10 (addon 0.86.1: Setup tab position)
- `UI/SetupTab.lua` `Tab.PAGE` (640 x 590) and the `MainWindow` custom-page list: the default page overlapped the top bar in the list themes.

## 2026-11-09 (addon 0.86.0: slimmer minimap menu, Setup tab, per-character setup undo)
- `Minimap.lua` `MenuItems()` builds sections (top: title, Open, Setup <class> via `Minimap_.SetupDef()`; meters; Reload) joined by single dividers.
  New `UI/SetupTab.lua` (`R2F.SetupTab`, tab `setup`, Character group, toc + `MainWindow` TABS / TAB_INDEX / TITLES / LABELS / NAV / refresh, grid / top layouts, `Deco*` icon maps).
- `Setup.lua`: undo data now `R2FCharDB.setupUndo`, `R2FCharDB.setupDone` set in `Finish` and cleared by `Undo`; `Setup.IsDone()`. `Library.lua` defaults, drops `R2FDB.setupUndo`, `lastTab` accepts `training` and `setup`.
- Removed strings MENU_MACROS / MENU_TALENTS / MENU_LOCK / MENU_HIDE (nothing else used them). Tests: menu, per-character undo, dividers, tab buttons and combat greying.

## 2026-11-09 (addon 0.85.5: Aspect reminder label)
- `Aspect.lua` Init re-anchors `frame.count` TOP/BOTTOM centre under the icon (small font); `ASPECT_CHEETAH` "Swap to Hawk" -> "Swap Hawk".

## 2026-11-09 (addon 0.85.4: Combat banner secret-value error)
- `CombatBanner.lua` `engaged()`: `UnitHealth` returns a secret number in combat on this client; `safe()` now drops secret results (`issecretvalue`) and the health comparison runs in a pcall.

## 2026-11-09 (addon 0.85.3: Class icons column inside the window)
- `UI/Gameplay.lua`: right column offset 430 -> 330, scroll 760 -> 660 wide; 0.85.2 let the sliders draw past the window border.

## 2026-11-09 (addon 0.85.2: Tweaks scroll area widened)
- `UI/Gameplay.lua`: scroll 500 -> 760 wide (content/pages 750) so the moved right column of Class icons is no longer clipped.

## 2026-11-09 (addon 0.85.1: two overlap fixes)
- Mr.BiZ option rows: the confidence tag is part of the rank line (was a separate right-aligned label that collided). Tweaks > Class icons: right column moved 180 px right (`UI/Gameplay.lua`).

## 2026-11-09 (addons page: Road to Forever 0.84.3 fallback)
- Addons page fallback for Road to Forever set to tag r2f-v0.84.3 (the newest tag; the card's script still reads GitHub live). CurseForge cards not re-checked: the check was blocked by a permission gate on curseforge.com in this run; their version and date lines are unchanged.

## 2026-11-09 (addon 0.85.0: Mr.BiZ for every level 10-60)
- ForeverDB serves any level (`?lvl=N`, server-rendered), so the BiS data is now per level: `bis/tools/foreverdb_levels.py` (27 specs x 51 levels, 1 request/s, cache in `bis/own/cache/levels/`),
  `foreverdb_segments.py` (runs of levels with the same pick -> `bis/raw/levels/`, plus ForeverDB's own enchant text per level), `foreverdb_sources.py` (1,305 next picks' sources from the item pages),
  `wh_quality.py` (2,451 rarities). `build_bis.py` writes `bis-data.json` / `BiZData.lua` as per spec and slot runs `[from, best row, [next rows], text?]` plus one shared `rows` table
  (3.0 MB / 3.5 MB; gzip about 420 KB); `bis.html` (`slotsAt`, level dropdown 10-60, remembered, `?lvl=`) and `BiZ.lua` (`BiZ.SlotsAt`, `spec.slots` follows `BiZ.Level()`, stepper on the tab) resolve a run for one level.
  The old level 30 `bis/raw/*.json` are gone. New source wording: "Found in", "Sold by X" with no zone or price. Tests: addon = site at 9 levels x 27 specs x 17 slots, level API, enchant gate (`BiZ.ENCHANT_LIST_MAX` 39).
  `check_release_tree.py` lets "Highperch Venom" (a quest name) through in BiZData.lua. `tools/refresh_prices.py` refreshed `prices.json` from AHledger (32 materials). Professions lede points at Mr.BiZ for per-level enchants.

## 2026-11-09 (addon 0.84.3: post-launch pass after the project review)
- Review of the whole project by six roles (`docs/reviews/2026-11/`), then the fixes that do not need the game or a data refresh:
  index loses the Beta ribbon block and hides the launch date line and the launch-night link once the countdown ends; `DATA_STATE` in `build.py`
  is "live client" (a page can override with `data-state`, bis.html says "level 30 list, level 60 refresh pending"), and `data-version.json` keeps its
  `updated` date when nothing else changed; beta wording rewritten on builds, bis, professions, launch-plan, addons and talentcalc.js (`?v=` bumped on the
  four talent files together); addons.html install path `_forever_`; Mage macro "Remove Lesser Curse"; `check_macro_spells.py` (run by `build.py`, warnings);
  `builds_from_rankedboost.py` (the 0.84.2 conversion made repeatable, reproduces it exactly); `check_links.py --external` no longer reports bot walls,
  bare hosts and JavaScript fragments; Setup re-checks combat while it waits for the cursor; `Training.Status` takes the list `Upcoming` already built;
  Training tooltip falls back when `SetSpellByID` leaves it empty; loadout ids from a counter; addon README lists Setup, General settings, Training and Aspect;
  TESTING.md labels, BACKLOG 0 and a new 5b with the review's open items, `addon/ARCHITECTURE.md`, `docs/maintainers.md`.
- Second round: the TomTom stand-in gained SetCrazyArrow / ClearCrazyArrow / AddMFWaypoint / ClearWaypoint / ClearAllWaypoints / WaypointExists / GetClosestWaypoint (explicit, not a catch-all `__index`; 4 new tests); launch-plan.html and `launch-plan-steps.json` no longer speak pre-launch (sections renamed Getting ready / Starting out (levels 1-12) / Still to confirm in the live game, ids unchanged; the dated "Reserve names" step removed; the night-mode button reads "Short list (levels 1-12)"); TESTING.md notes the themes as confirmed good.
- Not done (needs the game or the browser pipeline): Mr.BiZ and professions refresh, the "Test in beta" macro verification, the Rehearsal run in Actions, the test week.

## 2026-11-08 (addon 0.84.2: builds from RankedBoost)
- The 23 builds replaced in 0.84.0 (from talentsforever.com's most-used builds) are now taken from RankedBoost's recommended builds: each class page embeds a JSON `builds` list with `alloc` {Wowhead talent id: rank} for game build 1.60.1.70790 (fetchable with a plain `curl -A "Mozilla/5.0"`). The ids are Wowhead's talent ids, so the conversion to our codes is exact; every result was checked valid on the regenerated trees. Mapping per spec in the session notes: leveling build where RankedBoost has one (Combat Rogue, BM Hunter, Feral Druid, Enhancement Shaman, Retribution Paladin), otherwise its DPS / tank / healing build of that spec. Level 30 = first 21 points in the calculator's deepest-first order. 23 of the 24 mapped; Rogue Combat 60 kept its 0.84.0 build (RankedBoost's lists Lethality above the live max of 2 and its dependants become illegal); Assassination 30 capped Lethality and Seal Fate. Rotations in `builds.html` still describe the old picks.

## 2026-11-08 (addon 0.84.1)
- Training tab given the large page (`TrainingTab.PAGE`, like Home and Talents): 640 x 590, two 304 px columns, scroll view 622 x 540. Confirmed in game (talent board art and the Training list read well; the "couldn't read your talents" line was the names not loaded yet).

## 2026-11-07 (addon 0.84.0: talent trees refreshed, 23 of 49 builds rebuilt; talent board art; Training list shipped)
- `TalentData.lua` regenerated from Wowhead (live data of 2026-11-07, after the 3-4 Nov hotfixes). The drift check was red and 25 recommended builds were invalid. Repair method (ledger D12): decode with the old trees, follow talents by icon and name across trees, clamp ranks, validate on the new trees. 6 builds repaired exactly (Mage Frost 30, both Fury 30s, Shaman Enhancement 60, Hunter BM 60 and their like); 23 whose foundation is gone were replaced by talentsforever.com's popular build of the same lead tree (`popular.js`, codes verified valid on our trees), cut to 21 points for level 30. `builds.html` codes and fallback talent rows updated; rotations unchanged and still written for the old picks: re-read them against the new builds.

## 2026-11-07 (addon 0.83.0: Hunter aspect reminder, Training tab, combat banner with a pet)
- Hunter aspect reminder (`Aspect.lua`, Tweaks > Class icons, on by default): a red Hawk icon when no aspect is up (quiet when mounted, dead, feigning death, or before the first aspect is learned), a gold "Swap to Hawk" icon while Cheetah or Pack is up in combat. Same read-only look as the pet and stance icons; `/r2f aspect`, `/r2f aspect lock`. Aura names matched in English.
- Training tab (`UI/Training.lua`, Character group, between Builds and Gear): the class trainer's list as spellbook slots, split Train now / Next level / each later level up to 60, trainer tooltip on hover. `Training.Read` now also saves each spell's icon and tooltip lines (older saves show a question mark until the trainer is visited again); `Training.Upcoming` feeds the page. Theme tables for the extra tab (`NAV_ICON` reuses the talents art, `DecoBook` order, `DecoToy` colour).
- Combat banner with a pet out: "Entering Combat" waits until the fight is real (target or pet target in combat, something targets you, health drops), or 4 s at most; a flag that ends first shows nothing. Without a pet nothing changed.
- After 0.83.0 (unreleased): talent board in the game's own art (node frames by state, arrows, tree paintings, next-row note, next-point glow, hover chain), Training tab shipped list (`TrainingData.lua`, `gen_training_data.py`).
- Tests: aspect, banner with pet, Training tab; tab count 6 to 7 in the window tests; `AddDoubleLine` in the tooltip stub. Open tests 5.74 to 5.76.

## 2026-11-02 (Home: start here)
- Home got a "New here? Start with these" strip under the countdown: 1 Pick your plan, 2 Set your build, 3 Add the addon, plus a link to the launch night list. In a browser that has used the launch plan it also shows "Continue your plan: <race> <class>, level N" (read from the plan page's own saved choice; a damaged saved value is ignored and never breaks Home).
- Two layout faults found while doing it and fixed: from 761px to about 1750px wide (every laptop) the side panels met the title and countdown in the middle, so the title block now sits in the room left of the panels; on phones the title and countdown were about 1000px down, below both link lists, now they come first.
- The rehearsal got a Home section (`--only home`): the steps and their links, the continue link with good and broken saved values, no overlap with the side panels at 800 to 1920px, nothing runs off the right edge, and the phone order. Removing the fix makes 8 of those checks fail.

## 2026-11-02 (accessibility pass)
- The rehearsal got an accessibility audit (`--only a11y`, part of the normal run): link / button names, image alt, form labels, text contrast, tap size (WCAG 2.2: 24px), landmarks, headings. First run found, all fixed: tap targets under 24px (launch plan jump links, library checkboxes 20 to 24px, "+ Shopping list" buttons, Addons "Details", footer links, the top bar title, the Home secret-sound dot 18 to 24px); no `main` landmark on Home, Launch plan, Professions, Talents and Addons (added `role="main"` on the existing wrapper); heading order (launch plan card titles h4 to h3, Hunter hub cards h3 to h2, a hidden "Talent trees" h2 on Talents); low contrast text (Mr.BiZ "via" source tag and Horde-only tag, library zone names, Shaman class chip on Professions, and rare-item blue on the launch plan and Mr.BiZ, which Wowhead's own stylesheet forced to a darker blue with `!important`, now overridden). Screenshots before and after for every changed page show only a few pixels of spacing changed. Top bar CSS: the site title is at least 24px tall (`tools/sync_topbar.py`).

## 2026-11-02 (link checker and launch-day rehearsal)
- `tools/check_links.py` (runs in `site-checks.yml`): every internal link, file reference, `#anchor`, hash route (Mr.BiZ spec, professions class, talents class / legacy) and launch plan URL value (`?plan=`, `?race=&class=`, `?level=`, `?mode=`) must resolve; duplicate ids and manifest icons are checked too. `--external` asks outside URLs once (warnings only). Checked by planting a dead page, class, spec and profession link: all four failed.
- `tools/rehearse.js` + manual `Rehearsal` workflow: headless Chrome with a faked clock opens every page (no script errors, matching top bars), the Home countdown at T-2d, T-1h, T-1s and after launch, all 29 launch plans (each phase must draw exactly the step ids `plan_snapshot.js` resolves), launch night mode and all 27 Mr.BiZ specs. 403 checks pass. Checked by planting a wrong launch time and a script error: both failed. Not part of the push checks, so a slow browser never blocks a deploy.

## 2026-11-01 (launch night mode)
- Launch plan: a "Launch night mode" button (or `?mode=night`, remembered in the browser) shows only the launch-night steps with big tick boxes: the race / class pickers, level box and Now/Next bar stay, everything else (rules, other phases, tips, Legacy points, notes, weapon lines, the shopping-list pill) is hidden. Press it again for the full page. Not offline: there is no service worker (a stale cached plan on launch day would be worse than none).

## 2026-11-01 (launch plan location buttons)
- The 📍 location buttons next to a launch plan step did nothing when clicked (no handler had ever been written). Now a click copies the addon's `/bizway <zone> <x> <y> <label>` line and the button turns green; Shift-click copies the `/way` line for TomTom. A test checks that every site waypoint makes a well-formed line. In game: TESTING 5.73.

## 2026-11-01 (Hunter hub)
- `hunter.html`: one page that links to everything for the Hunter (launch plan per race and the 2 Hunters plan, builds and the calculator, Mr.BiZ per spec, professions, macros, the pet database, the addon). Nothing is copied into it. Linked from the Home page's Tools list, not from the top bar. Added to `tools/sync_topbar.py`.

## 2026-11-01 (Mr.BiZ)
- Mr.BiZ: the spec's stat weights are now a row of chips above the list (they were a line of text at the very bottom), the badge legend (Seen / Client / Classic / Clue / Unknown) moved up under them, each row shows its next best pick and how far behind it is without opening the row, and "Copy these picks for the addon" copies every pick on screen as an `R2FW1:` wishlist string (the same format as the starred list; nothing is added to your wishlist). All hidden at level 60.

## 2026-11-01 (launch plan steps in their own file)
- The launch plan's steps moved out of `launch-plan.html` into `launch-plan-steps.json` (schema: `launch-plan-steps.schema.json`); the page fetches it after the first paint and says so in each section if it cannot. `gen_plan_data.js` reads the file and a new `--validate` mode (run by `build.py`, the addon tests and CI) fails on duplicate ids, unknown races / classes / presets, a missing level or title, unknown fields, or a phase with no section on the page. `tools/plan_snapshot.js` snapshots every step of every phase for every plan, to prove an edit to the data changed only what was meant. Checked for this move: `PlanData.lua` byte-identical, snapshot identical (29 plans, 1670 resolved steps), and the rendered checklist HTML identical for all 29 plans in the browser.

## 2026-11-01 (duo progress)
- Progress string `R2FP1:` (plan, level, ticked launch-day step ids; no character name; 2 KB cap; `R2FP2` and up refused with "update the addon"): addon `Progress.lua` + the Plan tab's "Copy my progress" / "Compare with partner", and the site's `progresscodec.js` + a "Duo progress" panel on the launch plan (copy mine, paste partner's with an optional name, level gap, steps only one of you has, "Use theirs as my ticks"). Tests cross-check the Lua and JS sides byte for byte (`test_progress`). In-game UI is TESTING 5.72.

## 2026-11-01 (mobile top bar)
- Phones (700px and narrower): the top bar is one row of 48px (54px on Home) with the links scrolling sideways under an edge fade; the current page's link is scrolled into view (`footer.js`). The floating "Buyable quests" pill is hidden there (the section nav link opens the same drawer). Desktop CSS unchanged.
- The top bar CSS now lives once in `tools/sync_topbar.py` between `/* topbar:begin */` markers on all 11 pages; `--check` fails on CSS or nav link drift, run by the new `.github/workflows/site-checks.yml`. Home's sound button rules moved out of the shared block.

## 2026-11-01 (provenance strip)
- Provenance strip (client, update date, beta data, plan step counts) on the launch plan, Mr.BiZ, Builds and Macros, from a new `data-version.json` that `build.py` writes (`provenance.js`, `gen_plan_data.js --stats`). Launch plan: "Verified only" button hides every step tagged unverified (saved in the browser).

## 2026-11-01 (launch plan)
- Level box on the launch plan ("My level", 1-60, `?level=N`, remembered in the browser): steps whose level range contains it are marked, the next two are marked too, and a bottom bar lists up to 3 now and 2 next steps (click one to jump). Steps without a numeric level are never "now". No change to `PlanData.lua`.
