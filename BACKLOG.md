# Backlog

Open work only (Shape B: the active todo list). Done items live in [CHANGELOG.md](CHANGELOG.md); someday ideas and
locked decisions in [ROADMAP.md](ROADMAP.md); what needs in-game testing in [addon/dev/TESTING.md](addon/dev/TESTING.md).

## Addon
- Open in-game tests: `addon/dev/TESTING.md`.
- **Welcome on a fresh install:** the first-login welcome did not show on a brand-new profile; a 3-second retry was added.
  Check it with the next fresh profile (new PC, or move `SavedVariables\RoadToForever.lua` and its `.bak` out with the game closed).
- Ground markers: add macros / coordinates for the Hunter trainer and general goods vendor in the Skyborne starting zone.
- One-click "learn next point" (after TESTING 4.2 passes).
- More countdowns on request (`Timers.TRACK`).
- Flight timer: `FlightData.lua` holds the Alliance routes; add Horde and unflown routes from a player's `R2FDB.flightTimes`
  (see `docs/maintainers.md`).
- **BiZMe! tab** (easiest upgrade per slot, ForeverMyBIS as data source): Phase 0 audit done, plan and open
  questions in [docs/plans/bizme-tab-plan.md](docs/plans/bizme-tab-plan.md); Phases 1-5 built (tab, route details, AHledger prices, Addons page card); waiting for in-game tests 5.169-5.172, then a release (CHANGELOG + news.json then).
- `/bizway` keeps its name (it is the waypoint arrow, not part of Mr.BiZ); rename if the owner wants.
- CurseForge upload / sharing: HOLD until the owner says the addon works 100% for them and their friends.
- Releases: push tags one or two at a time (GitHub starts no build for more than three).

## Game data
- Talents: re-run `python addon/tools/gen_talent_data.py` when Wowhead changes the trees or `builds.html` gets a build;
  before each release run it with `--drift`.
- Talent audit in game (Track B): read-only C_Traits dump command first, then `/r2f talentcheck`
  (`docs/plans/claude-code-wclbox-handoff.md`).
- Professions enchants (level 60): check the unconfirmed recipe sources again later (last read 2026-12-08, no change) (re-read ForeverChanges, run
  `tools/build_enchants60.py`); head and shoulder enchants are not covered.
- Marksmanship tree: Mobalytics lists an Improved Serpent Sting that Wowhead's Forever data lacks; check share links if it is added.
- Paladin "Crusade" talent is missing from Wowhead's Forever data; re-check the Retribution build when it appears.
- Three Shaman Elemental codes keep one point in the talent that replaced a removed one (Call of Thunder): confirm that is wanted.
- `/console` combat lockdown: unconfirmed which CVars are blocked in combat (low).
- Library books: check that The Apothecary's Metaphysical Primer really cannot be handed in by Alliance (our page says so; newer guides only rule out Ta'zo).

## Site
- **PvP gear, next:** per-class background art (`pvp-<class>.webp` + its name in `data/pvp/backgrounds.json`; prompts in `docs/pvp-background-prompts.md`; the default picture is in); Elemental and Restoration Shaman pages, then other classes (new `data/pvp/<spec>.json` + page shell); Horde (Premier Linked) variant; test on a real phone (touch, drawer). Report: `docs/pvp-gear-report.md`.
- Builds: a second source for the three most played specs.
- Art, if the owner makes it: Warrior Arms painting (faint hard-edged centre strip).
- Extra animations (7.15 of the visual identity review): spec-switch flash, point-spent tick, title "ink in".
- Class quick starts: all nine classes are built and shipped (see CHANGELOG). Still to do: owner tests the rotations in game and reports mistakes; phone width checked in emulation 2026-12-10 (fine), a real phone still untested; tap size of the talent toolbar buttons (about 28px); optional local fallback for the hotlinked zamimg icons; library (full guide) pages for the other classes.
- Shaman guides: all three quick starts are built (Resto and Enhancement pushed, Elemental in review). Owner tests the Enhancement and Elemental rotations in game. Still to do: library guides for Enhancement and Elemental, an Elemental leveling table, maybe a Shaman hub page. Same pattern (quick start + library), maybe a Shaman hub linking all three. Check Copy button feedback on a real phone.

## Maintenance
- Outside addon review, finding 1 (auto-accept part): repeatable quests are still auto-accepted; `C_GossipInfo.GetAvailableQuests()` returned an empty list at the quest giver tested, so a `repeatable` field is unconfirmed. Re-dump at a giver that offers a quest. Findings 4, 6, 9, 10 and the rest of 7 (tab only from level 51) are parked in `docs/reviews/opus-addon-review.md`.
- `safe` / throttle helpers are duplicated and differ per file; split `addon/tests/run_tests.py`.
- TomTom stand-in (`Nav.lua`): decide whether to add safe no-ops for methods other addons may call.
