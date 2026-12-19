# Road to Forever (wow-forever)

Static site (GitHub Pages, `main` / root, https://nobody174.github.io/wow-forever/) plus the in-game addon
`addon/RoadToForever/` for WoW Forever (Classic+, Interface 16001, vanilla spell names, level cap 60).
Pages: `index` (countdown), `builds`, `talents` (+ Legacy), `professions`,
`auction-house`, `macros` (generated), `addons`, `news`, `library-books`; class guides and hubs in `guides/`
(generated, `<base href="../">`; `404.html` forwards old root links). Folder map: `README.md`, "Where things live".

General WoW knowledge (taint rules, macro patterns, data sources, addon checklist, roles) lives in the
**WoW dev support folder**: `../wow-dev-support-folder/` next to this repo (GitHub: `nobody174/wow-dev-support-folder`,
private). Read the file you need, not the whole folder, and check its
`06-findings-and-decisions/findings-ledger.md` BEFORE researching a client or data question. When something
reusable turns up, add a ledger row there (generalized, no duplication). Role definitions live in
`personal-dev-support-folder/08-meta-ai-roles`. Per-page and per-pipeline notes for THIS project are in `docs/`:

| Doc | Read when you touch |
|---|---|
| `docs/pipeline.md` | `data.py`, `build.py`, anything generated, addon art |
| `docs/macro-rules.md` | macros, `data.py` structure and helpers |
| `docs/site-pages.md` | index, news, builds, talents, saved builds, Legacy calc |
| `docs/professions-bis.md` | `professions.html` (enchants, prices, Crafters) |
| `docs/addons-page.md` | `addons.html` (no version check: CurseForge addons are links) |
| `docs/assets-and-meta.md` | images, link previews, manifest |
| `addon/ARCHITECTURE.md` | any addon work (one page: layers, rules, how to add things); then `addon/ADDON_PLAN.md` (history, by section) and `addon/HARDENING.md` |
| `addon/ARCHITECTURE.md`, "Layout preview" | addon layout: run `addon/tools/layout_preview.py --check` after any change to a window or page |
| `docs/maintainers.md` | releasing, data refreshes (what needs a browser), known traps |
| `docs/reviews/` | `2026-12-visual-identity.md` = design bible for the visual overhaul (phased, Part 12) |
| `docs/plans/bizme-tab-plan.md`, `docs/plans/class-quickstarts-plan.md` | the BiZMe! addon tab (FMB), the class quick-start pages |
| `docs/plans/wclbox-migration-plan.md`, `docs/plans/claude-code-wclbox-handoff.md` | moving item data from Wowhead to WCLBox, talent audit (in progress) |
| `BACKLOG.md` / `ROADMAP.md` / `CHANGELOG.md` | todo / someday / shipped (before 2026-11: `docs/history/`) |

## Hard rules
1. **Never hand-edit generated files**: `macros.html`, `wow-forever-macros.md`, and the addon's
   `MacroData.lua`, `TalentData.lua`, `PriceData.lua` (from `tools/build_bizme_prices.py`). Edit the source, run `python build.py`. Addon tests fail if generated files are stale.
2. Macros: edit `data.py` only. Every macro <= 255 characters, no ranks, `/targetmarker` never `/tm`.
3. The top bar CSS must stay identical on every page (hand-written pages each carry a copy between `/* topbar:begin */`
   and `/* topbar:end */`; `macros.html` gets it from `template.html`). Edit the CSS in `tools/sync_topbar.py`, run it, then
   `python build.py`; CI (`site-checks.yml`) fails on drift. Page-specific topbar rules stay outside the markers.
4. Addon: never write into game-owned tables, hooks only, no writes in combat (WoW library: taint note).
5. No secrets or personal data in the repo or commits: no tokens, real name, email, local paths. Git identity
   is the GitHub noreply address. `addon/tests/check_release_tree.py` guards the release zip.
6. Credits stay: AHledger link wherever its prices show.
7. Bump the `?v=` query on `talentcalc.js` / `talentcalc.css` / `talentsaved.js` / `legacycalc.js` together.
8. All code and comments in English.

## Workflow
1. Change source, run `python build.py`, run the addon tests (`addon/tests/run_tests.py`).
2. Test the site locally (`python -m http.server`) before pushing.
3. Commit and push to `main` (Pages redeploys in about a minute).
4. When something ships: move it from BACKLOG/ROADMAP to CHANGELOG, add a plain-words entry at the top of
   `news.json`, keep `next` in step with BACKLOG.
5. Addon release: all checks green, then tag `r2f-vX.Y.Z` (see `release.yml`).
6. Bugs: the owner tests and fetches the error log; teammates only tell the owner. `addon/dev/TESTING.md` holds ONLY open
   tests; a confirmed test moves to `addon/dev/COMPLETED_TESTING.md` in the same pass.

## Project conventions
- Class order on the site: alphabetical (Druid, Hunter, Mage, Paladin, Priest, Rogue, Shaman, Warlock, Warrior), from 2026-12-19. The addon keeps its older armor-type order (Priest, Warlock, Mage, Rogue, Druid, Shaman, Hunter, Paladin, Warrior) until changed on purpose.
- Nav order follows the player's path: character (builds, talents, professions), UI
  (macros, addons). New pages go in their group and need the shared `<head>` block (meta, icons, manifest).
- Launch was `2026-11-04T23:00:00Z` (index shows it); the home page switches to its live state by itself.
- Sandbox cannot reach Wowhead, CurseForge or AHledger: use a browser or WebFetch and commit the result.

## Design system
- Tokens live in `theme.css` (linked after page styles; content-page skins in `pages.css`). No new hard-coded colours in components.
- Three frame tiers only: hairline, panel, relic (one relic per screen). Radius 2px at most.
- Buttons are bronze (primary, secondary, danger): no pills, no flat yellow, no blue link-buttons.
- Headings: Cinzel / Cinzel Decorative and Marcellus SC; body Alegreya Sans 16px.
- Spec art and sigils come from `specs.css` (`data-spec="<class>-<spec>"`, `<i class="sig">`); our own drawings, no Blizzard art.
- New pages follow Part 7 of `docs/reviews/2026-12-visual-identity.md` (the design bible).

## Parked
Mr.BiZ (best in slot, site and addon) was parked on 2026-12-03: `archive/mr-biz/README.md`, git tag `archive/mr-biz`.
Do not extend or ship anything from `archive/` unless the owner asks to bring it back.

## Planning files
Planning files: Shape B. `BACKLOG.md` = active todo list, `ROADMAP.md` = someday ideas and locked decisions, `CHANGELOG.md` = shipped history. Move items to CHANGELOG the moment they are done.
