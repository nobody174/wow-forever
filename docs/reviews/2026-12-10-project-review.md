# Whole-project review (2026-12-10)

Project Reviewer pass over the site and the addon, at `main` after the repo tidy, the taint audit and the phone check
(commits 09e41a5 to f22145b). Read-only except where noted. The earlier outside reviews (`opus-review.md`,
`opus-addon-review.md`, 2026-12-09) are the baseline; their status is in CHANGELOG (2026-12-10, repo tidy).

## Verdict

Healthy. Every automated check is green, the docs say where everything lives, nothing is half-built in the code.
What stands between the project and "done" is testing in the game, not code: the addon has a full release's
worth of unreleased work, and much of what shipped since November has never been tried in game by the owner.

## Measured

| Check | Result |
|---|---|
| Addon tests (`run_tests.py`) | 39186 passed, 0 failed |
| Layout preview (`--check`) | 0 findings |
| Site: top bar, data date, links (49 pages, 1443 refs), quick starts | all pass |
| CI on the last push (addon checks, site checks, Pages) | green |
| Phone width, 390x844 emulation, 14 pages + 3 states | no overflow, no script errors |
| TODO / FIXME in code | none |
| Every addon Lua/XML file listed in the TOC | yes |
| Addon size | 25.7k lines of Lua; release zip 8.1 MB, of which 4.7 MB spec paintings (TGA) |

## Findings, most important first

1. **Unreleased addon work is piling up (medium).** Since 0.97.0: BiZMe! (5 phases), item links, the combat fix
   and the price-memory trim. In-game tests 5.169 to 5.174 gate the 0.98.0 release. The longer it waits, the bigger
   the release and the harder a bug is to pin to one change. *Recommend:* run 5.169 and 5.174 first (tab shows, no
   errors in combat); release 0.98.0 when those pass and treat the rest as follow-ups.

2. **Shipped but never tried in game (medium).** BACKLOG lists: all class quick-start rotations, the Shaman
   Enhancement and Elemental rotations, the welcome on a fresh install, the talent audit (Track B), the
   repeatable-quest dump. None blocks a release, but news.json's "next" promises "a full test pass in game before
   1.0". *Recommend:* one test session that walks BACKLOG's "owner tests" lines, then a 1.0 decision.

3. **BiZMe! depends on two outside sources that will change (medium, later).**
   - ForeverMyBIS: only data format 0.2 is accepted (`FmbAdapter.SUPPORTED`). When FMB ships 0.3, the tab says
     "FMB version not supported yet" for everyone (safe, but the feature is off). *Recommend:* when FMB updates,
     run the lupa smoke test against the new copy and widen `SUPPORTED` if the shapes hold.
   - Prices: `PriceData.lua` is dated 2026-12-10 and the tab marks it old after 30 days. Done in this pass: the
     release steps in `docs/maintainers.md` now start with rerunning `tools/build_bizme_prices.py`.

4. **The two big history files cost every future session (low).** `CHANGELOG.md` is 3600 lines (316 KB) and
   `addon/ADDON_PLAN.md` 3270 lines. They are read in parts, but searching them is slow and noisy.
   *Recommend:* move CHANGELOG entries before 2026-11-01 into `docs/history/changelog-2026-09-10.md`
   with a pointer line; leave ADDON_PLAN as is (it is read by section).

5. **`addon/tests/run_tests.py` is one 676 KB file (low).** Already in BACKLOG (split it). It works; it is just
   hard to navigate. Do it in a quiet week, not before a release.

6. **Owner token on pages that run third-party scripts (low, known).** The token is never remembered (tab only).
   The release approval step that was added on 2026-12-09 was removed again on 2026-12-10 at the owner's request,
   so a pushed `r2f-v*` tag publishes by itself once checks are green. That is the owner's call; noted only so it
   is a known trade-off. A separate data repo remains the full fix for the token; not urgent.

7. **Release zip size (low).** 8.1 MB, mostly the 27 spec paintings as uncompressed TGA. Fine for a direct
   download; worth a look only before a CurseForge upload (which is on HOLD).

## Good, leave alone

- Structure after the tidy: root = served pages and their shared files, `guides/` = class pages, `tools/` = site
  scripts, `addon/` = addon plus its dev files, `docs/` with `plans/` and `reviews/`, `archive/` parked.
- Generated files are guarded: every generator has a `--check`, and CI fails on drift.
- Planning files are Shape B and current: BACKLOG holds open work only, ROADMAP someday ideas and locked decisions.
- Addon safety: no writes in combat, nothing protected touched (audit 2026-12-10), the release tree is checked for
  developer files and personal data.
- `media/arrow_gilded.tga` is referenced by no code but stays: kept at the owner's request in 0.61.0.

## Not checked

- The game itself (the owner's tests above).
- A real phone and Safari (emulation only).
- Whether game data (talents, prices, quest rewards) is correct: out of scope.
