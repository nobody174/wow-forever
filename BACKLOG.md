# Backlog

Open work only (Shape B: the active todo list). Done items live in [CHANGELOG.md](CHANGELOG.md); someday ideas and
locked decisions in [ROADMAP.md](ROADMAP.md); what needs in-game testing in [addon/dev/TESTING.md](addon/dev/TESTING.md).

## Addon
- **Next release:** unreleased since 0.94.1: the "Next point" fix (confirmed in game). Open tests: `addon/dev/TESTING.md`.
- **Welcome on a fresh install:** the first-login welcome did not show on a brand-new profile; a 3-second retry was added.
  Check it with the next fresh profile (new PC, or move `SavedVariables\RoadToForever.lua` and its `.bak` out with the game closed).
- Macros: a spell you have not learned shows the macro's own icon or the question mark; the real icon needs the spell id from
  `TrainingData`. Parked, small.
- Buff reminder: still to be sent what the buff list does in a fight and in a dungeon (aura probe, TESTING 7.12).
- Ground markers: add macros / coordinates for the Hunter trainer and general goods vendor in the Skyborne starting zone.
- One-click "learn next point" (after TESTING 4.2 passes).
- More countdowns on request (`Timers.TRACK`).
- Flight timer: `FlightData.lua` holds the Alliance routes; add Horde and unflown routes from a player's `R2FDB.flightTimes`
  (see `docs/maintainers.md`).
- `/bizway` keeps its name (it is the waypoint arrow, not part of Mr.BiZ); rename if the owner wants.
- CurseForge upload / sharing: HOLD until the owner says the addon works 100% for them and their friends.
- Releases: push tags one or two at a time (GitHub starts no build for more than three).

## Game data
- Talents: re-run `python addon/tools/gen_talent_data.py` when Wowhead changes the trees or `builds.html` gets a build;
  before each release run it with `--drift`.
- Talent audit in game (Track B): read-only C_Traits dump command first, then `/r2f talentcheck`
  (`docs/claude-code-wclbox-handoff.md`).
- Professions enchants (level 60): check the unconfirmed recipe sources again later (re-read ForeverChanges, run
  `tools/build_enchants60.py`); head and shoulder enchants are not covered.
- Marksmanship tree: Mobalytics lists an Improved Serpent Sting that Wowhead's Forever data lacks; check share links if it is added.
- Paladin "Crusade" talent is missing from Wowhead's Forever data; re-check the Retribution build when it appears.
- Three Shaman Elemental codes keep one point in the talent that replaced a removed one (Call of Thunder): confirm that is wanted.
- Macros marked "Test in beta": decide each in the live game (TESTING 13 and 14). Paladin Blessing of Salvation / Light /
  Sanctuary are not in the current data and probably cannot work.
- Community macros not yet tested in game; `check_macro_spells.py` warns about some (items, racials, Revive Pet,
  Tranquilizing Shot, Binding Heal).
- `/console` combat lockdown: unconfirmed which CVars are blocked in combat (low).
- Library books: Books on Map Forever lists 38, our page 40 (likely Ataeric and The Liminal and the Arcane); confirm in the
  addon's book list first.
- Trainer list: decide whether quest-given spells (Bear Form, Berserker Stance, Felhunter) show as "quest" rows without a price.

## Site
- Phone: Home and Builds button labels are not vertically centred beside two-line neighbours; some material names on
  Professions wrap to three lines.
- Home has no current-page marker.
- Macro panels without a description may show an empty band above the code (needs a screenshot).
- A Professions spec cannot be linked (the address stays on the class).
- Builds: a second source for the three most played specs.
- Art, if the owner makes it: Warrior Arms painting (faint hard-edged centre strip).
- Extra animations (7.15 of the visual identity review): spec-switch flash, point-spent tick, title "ink in".

## Maintenance
- Run the GitHub "Rehearsal" workflow once and put a `--only pages,a11y` subset on a weekly schedule.
- `safe` / throttle helpers are duplicated and differ per file; split `addon/tests/run_tests.py`; add a SavedVariables
  migration test with a frozen old `R2FDB`.
- TomTom stand-in (`Nav.lua`): decide whether to add safe no-ops for methods other addons may call.
- The build writer scripts `addon/tools/builds_*from_*.py` may be obsolete; check before removing.
