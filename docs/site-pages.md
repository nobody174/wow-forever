# Site pages: landing, news, builds, talents

Per-page notes for the hand-written pages. Moved out of CLAUDE.md 2026-10-16.

- `index.html` — hand-written landing page. Fold 1 (`.hero`): painting with the title, countdown / live line, status
  plaque and two buttons; from 1000px wide (and 5:4 or wider) they sit in the right half over the art, otherwise above
  it. Heroes are lower-left in every painting; per-painting crop and copy position are CSS variables on
  `.hero[data-art=...]`. Countdown target: `2026-11-04T23:00:00Z`. Below (`.road`): portals, tool shelf, class crests
  (every crest opens its class hub), four newest `news.json` entries, external links
  (our own line icons, never favicons) and the Cozy Sleeping Bag note. `tools/rehearse.js` checks the layout.

- `news.html` + `news.json` + `footer.js` — **What's new** page (latest changes, Coming
  next, Discord ideas button) rendered from `news.json` (`{discord, news: [{date, title,
  text, link}], next: [{title, text}]}`, newest news first). `footer.js` (loaded with
  `defer` on every page, incl. template.html) injects the shared footer: What's new (red dot
  when `news[0].date` differs from localStorage `wf-news-seen`, which news.html sets),
  Coming next, and "Send an idea" = the Discord invite to the #r2f-feedback forum
  (`https://discord.gg/Yh2sTMZksq`). It lifts itself above fixed bottom trays (`.tray`,
  `.xtray`). When something visitor-facing ships, add a plain-words entry at the top of
  `news.json` (and keep `next` in step with BACKLOG) — that's what lights the dot.
- `prices.json` — the owner's own checked prices for professions.html (never AHledger values,
  their terms forbid storing them; written from the site, hand edits fine, keep valid JSON and copper integers).
- `library-books.html` — hand-written library-book checklist + Alliance route
  from Stormwind. Not in the top-bar nav (linked from the index plaque), but it
  carries the shared top bar CSS like every other page. Book data is the `BOOKS`
  object (id → name, zone, coords, where, tags) and the route is `TRIPS` (steps
  are either a book id or a travel line). Checkboxes persist in localStorage
  `wf-library-books-v1`, keyed by book id — keep ids stable. Hand-edit directly.
- Since 2026-12-03 `builds.html` is level 60 only (`DATA60`; the level 30 data is gone and `gen_talent_data.py` reads the builds from `class-guides.js`, `class-notes.js` and `shaman.js`). Shaman is drawn by `shaman.js` + `shaman.css` (specs, builds, cheat sheets, macros from the generated `class-macros.js`). Older notes below about `DATA30` / levels are history.
- `builds.html` — hand-written, JS-rendered page. Each build card's header has an
  "Enchants for <Class> →" link to `professions.html#bis/<class>`. A class-icon roster (same pattern
  as `macros.html`) picks one class at a time; classes with more than one build
  (Mage: Arcane/Frost Ice Lance/Frost Piercing Ice/Fire; Paladin: Retribution/
  Protection; Warrior: Tank/Fury) get a second spec-picker row. Since 2026-11-21 each spec appears once (one heading, one spec button) with all its builds (PvE, PvP, Raid, Dungeon ...) under it and its cheat sheet once at the end (`render()` groups by `b.spec`). All build+talent+
  rotation content lives in the `DATA30` / `DATA60` objects in the page's script (level 20 builds removed 2026-10-12) — edit builds
  there, not as hand-written HTML. Each build has a talent row (icons + hover
  tooltips, arrows between picks) and a Rotation section (single-target/AoE ability
  lists, same icon+arrow style, a repeat icon on loop-based rotations, plus a
  confidence badge: "high" = matches a build-specific guide, "medium" =
  reasoned from mechanics/ability-level-gating with no exact build-matched source
  found — flagged for the user to double-check in beta). Pattern notes:
  Verify talent icons against Wowhead before adding. A build may also carry an optional `guide`
  (cheat-sheet card shown right after it, see `guideHTML()`; builds without an inline guide read `GUIDES[level][class][spec]`, icons by name via `iconFor()`, text chip when unknown; optional `pullLabel`): `{title, confidence, intro, modes: [{name, sub,
  stats[], statTip, pull[abilities], pullLoop, pullTip}], foot}`. Used by Druid Level 30 Feral (bear tank
  stat order + pack pull) at Level 30 and Level 60; a mode can add `extra: [{label, abilities, loop, tip}]` rows. Hand-edit directly.

- `talentcalc.js` + `talentcalc.css` — shared calculator engine used by `talents.html`
  (full mode: all three trees) and `builds.html` (compact mode, one per build card:
  tree tabs, "Reset to build", "Copy link", "Open in Talent Calc"). API:
  `TalentCalc.load()`, `TalentCalc.mountSync(el, raw, {cls, code | preset, compact,
  onChange})`. Builds preload from their `talents` list (`preset: [[name, rank]]`,
  matched by talent name) — keep build talent names identical to Wowhead's Forever
  names or the preset is dropped. All CSS classes are `tc-` prefixed.
  Extra API: `inst.split()`, `inst.mainTree()`, `inst.total()`,
  `TalentCalc.presetCode(raw, cls, preset)`; `opts.saveName` = default name for the
  "Save build" button, which every calculator bar shows when `talentsaved.js` is loaded.
- `talentsaved.js` — "Saved builds" sidebar on `talents.html` and `builds.html` (load
  after `talentcalc.js`; styles are the `ts-` block at the end of `talentcalc.css`).
  Floating gold button under the top bar (bottom-right on narrow screens) opens a
  right-hand drawer, same look as the Professions page's shopping-list drawer. Two tabs:
  **My builds** (per browser, localStorage `wf-talent-builds-v1`: `{id, code, name,
  note, ts}`; save from any calculator's "Save build", update the build you last
  opened, import a pasted talents.html link, edit/delete, copy one or all links) and
  **Group picks**, read from `group-builds.json` in the repo root
  (`{picks: [{id, name, by, note, code, ts}]}`, code = `"<class>/<digits>"`).
  Only the owner changes Group picks, from the site: "Owner login" (bottom of the
  Group picks tab) takes a GitHub fine-grained token (this repo only, Contents read
  and write), checks it via `GET /user` + repo permissions, and stores it in
  sessionStorage only (key `wf-owner-gh`; no "remember on this device" since 2026-12-09, an old saved copy is deleted on load).
  Signed in, "Publish to group" on a saved build and Edit/Remove on picks read the
  latest file + sha and `PUT` it through the GitHub contents API (one retry on a sha
  conflict), so each change is a normal commit on `main` and Pages redeploys it for
  everyone in ~1 minute. Never put a token in the repo. The token sits in the same
  page as Wowhead's data script, which is why it must stay scoped to this one repo.
  Editing `group-builds.json` by hand still works. `#saved` in the URL opens the drawer.
  Pages load `talentcalc.js`, `talentcalc.css`, `talentsaved.js` (and talents.html also
  `legacycalc.js`) with a `?v=` query
  string; bump it on both pages whenever any of them changes, or browsers
  can mix a cached old engine with a new sidebar (happened on 2026-10-01).
- `group-builds.json` — Group picks data (see `talentsaved.js`). Written by the site's
  owner login; hand edits are fine, keep it valid JSON.
- `legacycalc.js` — Legacy calculator engine (`window.LegacyCalc`: `load()`,
  `mountSync(el, data, {code, onChange})`, `hideTip()`), shown in the Legacy mode of
  `talents.html`. Like the talent calc, data is NOT in the repo: it loads Wowhead's
  public script `https://nether.wowhead.com/forever/data/legacy-calculator`, which calls
  `WH.setPageData("wow.legacyCalculator.classicplus.calc", {build, cap, trees})`, so new
  perks appear when Wowhead adds them. Tree: `{name, art, blurb, nodes, edges}`; node:
  `{id, x, y, name, icon, maxRanks, locked, requiredSpent, castMs, cdMs, ranks[text]}`;
  x/y are canvas coords, turned into a grid from their distinct values. Rules, checked
  click-for-click against Wowhead's calculator on 2026-10-06: `cap` (16) points total;
  a perk with requiredSpent R needs R points in that tree's perks whose requiredSpent
  is lower than R (gates act like tiers); edge from→to = "to" needs 1 rank in "from";
  a removal is blocked if it breaks any taken perk; `locked` perks ("Unknown", not in
  game) can't be taken and render dashed. Link: `talents.html#legacy/<t1>-<t2>-<t3>`,
  one digit per perk in grid order (row, then column), locked perks included so codes
  don't shift when they're filled in; invalid codes reset to empty. Tree art and icons
  hotlinked from `wow.zamimg.com`. Styles are the `lc-` block at the end of
  `talentcalc.css` (it reuses `.tc-bar`, `.tc-tree`, `.tc-tip`). Test locally by
  routing the Wowhead URL to a `WH.setPageData(...)` fixture (cloud can't reach it).
- `talents.html` — hand-written talent + Legacy calculator page. A Talents / Legacy
  switch (`.lc-mode`) under the title swaps between the class roster + talent calc and
  the Legacy calc; `#legacy...` hashes open Legacy mode, every other hash is a talent
  link. Legacy data only loads the first time Legacy mode opens. The Saved builds
  button is hidden in Legacy mode (`body.lc-on`). Talent part: roster + full-mode mount + saved-builds sidebar. Talent data is NOT
  stored in the repo: the page loads Wowhead's public Forever data script
  (`https://nether.wowhead.com/forever/data/talents-classic`) with a `<script>` tag and a
  tiny `WH.setPageData` shim, so it always shows Wowhead's latest beta trees. Data shape
  per tree id: `{ talentId: { id, row, col, icon, name, ranks[], descriptions{1..n},
  requires[{id,qty}], requiredPoints } }`. `CLASSES` maps each class to its 3 tree ids
  in in-game tab order (ids from Wowhead: e.g. Hunter 361 BM / 363 MM / 362 Survival).
  Rules: 51 points, 7×4 grid, `requiredPoints` per tier, prerequisites; removal is
  blocked if it breaks a dependent talent or a deeper tier. Share links are
  `talents.html#<class>/<tree1>-<tree2>-<tree3>`, one digit per talent in row/col order
  (invalid codes reset to empty). Icons hotlinked from `wow.zamimg.com`. Desktop:
  click +1, right-click −1, Shift = max, hover tooltip; touch: tap opens a bottom
  sheet with −/+/Close. Test locally by routing the Wowhead URL to a fixture in the
  same `WH.setPageData(...)` format (the cloud session can't reach Wowhead).

## Hunter hub (`hunter.html`)
A page of cards that only link to the pages that hold the data (`builds.html`, `talents.html#hunter`, `professions.html#bis/hunter`, `macros.html`, the external pet database, `addons.html`). No Hunter facts are repeated on it, so nothing can drift. It is in `tools/sync_topbar.py`'s page list; it has no top bar entry (class pages do not belong in the shared nav), the Home page's Hunter crest links to it.

## Class quick starts: template and generator
The quick-start pages (`shaman-resto`, `shaman-enhancement`, `shaman-elemental`, more to come) are **generated, never hand-edited**. One JSON file per spec in `tools/quickstart/<class>-<spec>.json`; `python tools/gen_quickstart.py` writes `guides/<class>-<spec>.html` (since 2026-12-10 all class pages live in `guides/` with `<base href="../">`, so every link in them is written as from the site root; `404.html` forwards the old root URLs) (`--check` fails when a page differs from its data). The look is one shared `quickstart.css`, linked first (its rules used to be inline, so it keeps coming before `talentcalc.css`, `specs.css`, `theme.css`, `pages.css`). Its `?v=` is the constant `QS_VERSION` in the generator: bump it there and regenerate, so every page moves together. The top bar CSS still comes from `tools/sync_topbar.py` (hard rule 3); the pages are in its list.

Data fields: `class`, `spec`, `spec_key` (the macro spec in `data.py`, e.g. `res`), `title`, `tagline`, `art` (a `data-spec` from `specs.css`), `description`, `patch`, `checked`, `tested` (`yes` or `no`, picks the foot note), and `sections`, a list of typed blocks:
- `press`: `rows` of `{label, seq:[{n,i,c}], note}`; arrows between the icons are added for you; optional `after` line.
- `icons`: `groups` of `{tag, items}` (a tag makes a labelled sub-row: default totems, pet, stance...); `big` is the same for the one big cooldown.
- `talents`: the compact `TalentCalc` tree for `code` (share code) with `split` (points per tree in game order, checked against the code), `links`, and optional `steps` (`[[talent, points], ...]` in the order our own guide takes them, plus `order_from`). The **Level by level stepper** under the tree (slider, back and forward buttons, Full build) comes with every talents section: it spends the build's points one by one, point n at level n + 9 (`TalentCalc.levelFor`), highlights the talent just taken in the class colour (`--c`) and shows its description. Order of the points: `steps` if given, else Wowhead's own order from `talent-orders.js` (the generator embeds the string for that code and links the guide), else our rule (deepest talent first, as on the builds page).
- `macros`: `items` of `{name, i, when}`. **No macro text in the data**: the page looks the name up in `class-macros.js` (spec key or `all`), so it follows `data.py`; a missing name hides its card and fails the check.
- `links`: a "want the details" card.
The page script is the shared `quickstart.js` (macro copy buttons, talent tree, stepper); the generated page only carries a `window.QS` config. Icons are zamimg file names (`i`, without `.jpg`); the base URL is one constant (`ICON_BASE`). `sub`, `after` and `note` are trusted HTML; everything else is escaped.

`python tools/check_quickstart.py` (offline) checks: pages match data, macro names exist, talent code decodes to the stated split and is at most 51 points, `steps` add up to the code, banner art exists, one `quickstart.css` version everywhere. `--icons` also asks zamimg for every icon. `--talents` (network, data cached in `tools/cache/`, helper `tools/qs_talents.py`) replays each build's level order against the game's rules (tier points, prerequisites) and checks it ends at the code. CI runs only the offline checks. Runs in CI (`site-checks.yml`), offline.

## Class hubs (generated, `"kind": "hub"`)
`tools/quickstart/<class>.json` with `"kind": "hub"` makes `<class>.html`: banner, one line of intro, three spec portals that lead to the spec quick starts (`portals`: `spec` = `data-spec` art id, `name`, `small`, `href`), and link cards (`cards`: `id`, `title`, `text`, `links` of `{t, small, href, ext}`) that only point at pages that hold the data, so nothing is copied and nothing drifts. Hub styles are in `quickstart.css` under `body.pg-hub` (the portal look is a copy of `hunter.html`'s in `pages.css`; the hand-written Hunter hub stays as it is). `check_quickstart.py` checks that portal pages and art exist; `check_links.py` checks every link. `shaman.html` is the first one; it is in `sync_topbar.py`'s list. The Shaman crest (`nav.js`, v10) and the Home page's Shaman crest link open it.

## Quick starts for the other seven classes (Mage, Warrior, Rogue, Priest, Warlock, Paladin, Druid)
Made 2026-12-10 in one pass from data scripts (kept outside the repo): each class has a hub (`<class>.html`) and one page per spec (`<class>-<spec>.html`), all generated from `tools/quickstart/*.json`. Druid has four spec pages (Balance, Feral DPS, Feral Tank, Restoration); both Feral pages use the `druid-feral-combat` art, and a hub with four portals gets the `n4` class (4 across, 2x2 under 1000px). The hub banner shows each distinct art once. Builds are the raid builds from `class-guides.js` (Rogue Assassination 31/19/1, Combat 16/35/0, Deep Sub 12/8/31; Priest Disc 31/20/0, Holy 17/34/0, Shadow 15/3/33; Warlock Wrack 35/11/5, Demo Fire 2/31/18, Destro Sayaad 14/4/33; Paladin Holy 31/7/13, Prot 0/35/16, Ret Unsealed Wrath 12/8/31; Druid Balance 31/0/13, Feral DPS 9/32/10, Feral Tank 0/41/10, Resto 18/0/33, Mage and Warrior in their JSON). Rotations, icons and cooldowns come from Wowhead Forever's rotation guides and tooltip data (`qs_spells.py`); macros are read by name from `class-macros.js`. Nothing is tested in game. Every class crest (`nav.js` v11, Home) now opens its hub. Known open points: the hotlinked zamimg icons have no local fallback; phone width was only checked in an emulated 390px frame; Warlock "Sayaad" is Wowhead's word for the Succubus/Incubus line; Priest Shadow and Paladin Ret rotations lean on Wowhead's priority lists and sheet, not on a full reading of every tab.

## Hunter quick starts (`hunter-beast-mastery.html`, `hunter-marksmanship.html`, `hunter-survival.html`)
Generated like the Shaman ones (`tools/quickstart/hunter-*.json`); the Hunter hub (`hunter.html`, still hand-written) now links its three spec portals to them, its other cards unchanged. Spell icons, cooldowns and numbers were read from Wowhead Forever's search and tooltip data with `tools/qs_spells.py` (class mask, cached in `tools/cache/`), rotations from Wowhead's rotation guides (Docoda, 4 Dec, patch 1.60.1): BM Mark, Sting, Summon Hawk (Arcane Shot every third time), Aimed Shot; MM Mark, Sting, Arcane, Aimed, Sniper Shot; SV full-melee priority (Raptor Strike, Mongoose Bite, Immolation Trap, Strider Kick); AoE Multi-Shot, Explosive Trap, Volley. Talent codes are the raid and dungeon builds from `class-guides.js` (BM 31/20/0, MM 7/39/5, SV melee 16/10/25); the stepper uses Wowhead's order. Hunter rows: before the pull has an untagged Aspect/aura row and a tagged "Your pet" row (Call, Mend, Revive, Feed, Kill Command). Six macros each, read by name from `class-macros.js`. Kill Command is shown because the tooltip says so, not because Wowhead's priority lists use it. Not tested in game by the owner. No library pages yet.

## Restoration Shaman quick start (`shaman-resto.html`)
The page a new player lands on: no walls of text. Rows of spell icons per situation ("What do I press?"), a before-the-pull totem row, a mana row, other buttons, the beginner talent tree (compact `TalentCalc.mountSync` with a name preset, 5/10/36), six macros to copy, and one link to the full guide. Icons are the zamimg names from `shaman.js`; macros are read by name from `class-macros.js`, so they follow `data.py`. Pattern for the other Shaman specs: one quick-start page plus one library guide each.

## Enhancement Shaman quick start (`shaman-enhancement.html`)
Same pattern as the Resto quick start, written with `shaman-resto.html` as the template: icon rows (one enemy / several enemies / interrupt / runner / tough fight / heal), imbue and totem rows, Rage of the Farseer, other buttons, the 17/34/0 raid and dungeon tree (compact `TalentCalc.mountSync` with a code from `shaman.js`'s BUILDS), six macros read by name from `class-macros.js` (spec `enh` or `all`). Facts: Wowhead Forever (Yebb's rotation and talent guides, 6-7 Dec) and its tooltip data (Stormstrike 8 s cooldown, level 40 talent; Rage of the Farseer 3 min, +30% attack speed 25 s; Windfury Weapon level 30, Windfury Totem level 32, they stack; Enhancement is two-handed only, no dual wield). Not tested in game by the owner yet. The old hand-typed level table (from the Drakanthos user guide, Oct) was removed on 2026-12-10: it took Improved Ghost Wolf at level 18, but the tree needs 15 points in Enhancement before that talent, so the order was not possible. The stepper now uses Wowhead's own order for the 17/34/0 build. There is no full-guide library page for Enhancement yet.

## Elemental Shaman quick start (`shaman-elemental.html`)
Same pattern again (copied from the Enhancement page): icon rows (opening a fight / one enemy / several enemies / interrupt / runner / low mana), before-the-pull totem rows with Call of the Elements and Totemic Call, Lightning Mastery as the big button, other buttons, the Mana Tide raid and dungeon tree (31/4/16, code from `shaman.js`'s BUILDS), six macros read by name from `class-macros.js` (spec `ele` or `all`). Facts from Wowhead Forever (Lucenia's rotation, talent and overview guides, 5-8 Dec) and tooltip data (Lightning Mastery 2 min cooldown, 15 s, Bolt 0.5 s faster, Chain Lightning no cooldown; Searing before Magma, Magma costs far more mana). Not tested in game by the owner yet. No leveling table (no Elemental leveling guide was checked) and no library page.

## Restoration Shaman full guide / library (`shaman-resto-guide.html`)
A hand-written beginner guide, deliberately short: four quick tiles on top, then 16 collapsible `<details>` cards that all start closed (priorities, spellbook with nested collapsible spell cards, Riptide / Chain Heal / Nature's Swiftness, totems, cooldowns, talents, scenarios, macros, mistakes, cheat sheet), plus Open all / Close all. A hash link to a card opens it. Totem numbers (mana, durations, levels, effects) come from Wowhead Forever's tooltip endpoint (`nether.wowhead.com/forever/tooltip/spell/<id>`, spell ids from `wowhead.com/forever/search?q=`), top rank, checked 9 Dec 2026. It is in `tools/sync_topbar.py`'s page list, has no top bar entry (like the Hunter hub) and is linked from the Home page's Tools list. Facts were checked against Wowhead Forever (patch 1.60.1) and tested in game by the owner (Riptide is not consumed, +25% only on the first Chain Heal target, Call of the Elements 3 s cast, Nature's Swiftness 3 min, Reincarnation 1 h). The macros in section 13 are not typed into the page: a small script reads them by name from `class-macros.js` (generated from `data.py`), so they cannot drift. If a macro is renamed in `data.py` its card hides itself. The first text source is `docs/drafts/resto-shaman-guide-v2.md` (not committed); the page is the source from now on. Recheck the numbers when a patch changes Shaman.

## Design system (theme.css)
`theme.css` is linked last in every page's `<head>` (macros.html gets it from `template.html`) and is the one place
colours, fonts, frames, buttons and inputs are defined; add no hard-coded colours in components. Bump its `?v=` on
every page when it changes. Bible: `docs/reviews/2026-12-visual-identity.md`; state:
`docs/reviews/2026-12-visual-identity-progress.md`.

## Talent calculator art
`specs.css` (talents.html only) maps `data-spec="<class>-<spec>"` to `assets/art/specs/<class>-<spec>.webp` (680 px
wide, under 100 KB) with its scrim and light colour; titles are in `talentcalc.js` (`TITLES`). A missing file shows
the gradient placeholder. builds.html (compact mode) uses the same trees and loads a calculator's paintings only when it
is near the screen (`tc-lit`).

## Talent order lists (builds.html)
Collapsed list under each build's calculator (`orderBox` in `shaman.js`). Data: `talent-orders.js`, generated by
`python tools/class_guides/orders.py` (re-run after build codes or Wowhead's guides change). Builds without an entry use
the page's own order. Wowhead links carry a tree-layout version; one version can hold several layouts, and the
first one in which the code is a legal build is the right one.

## Shared chrome
- Top bar: CSS from `tools/sync_topbar.py`; markup (nav groups, menu button, shade) is in every page. `nav.js` runs the phone drawer, sets `--topbar-h` and adds `.scrolled` (homepage see-through). Bump its `?v=` when it changes.
- Nav links, the Classes menu and the class tab strip (Overview, specs, PvP gear on every class page) are written by `tools/sync_nav.py` into all pages (`--check` in CI); run `python tools/gen_quickstart.py` after it. Menu and tabs read `tools/quickstart/*.json` and `data/pvp/*.json`. Menu behaviour is in `nav.js`, its CSS in `tools/sync_topbar.py`, the tab CSS at the end of `pages.css`. A new PvP page `guides/<spec>-pvp.html` appears in both automatically.
- Footer: injected by `footer.js` (stone plinth).
- talents.html: the Talented switch lives in the "Rites" popover.
- Spec sigils: `specs.css` (`<i class="sig" data-spec="class-spec">`); `TalentCalc.specOf(class, code)` picks the spec of a share code.
- Content pages: their codex styles are in `pages.css` (linked after `theme.css`, body class `pg-<name>`; `macros.html` keeps its own in `template.html`). Bump `pages.css?v=` on every page and in the template together.
- Class banner on Builds: `renderBanner()`; the class lines are repeated from the homepage crests, keep them in step.


## Navigation (2026-12-19)
Everything in the top bar comes from `tools/sync_nav.py` (Classes menu with Builds / Macros chips and the "All PvP gear" link, More menu, tab strips); the CSS is the topbar block in `tools/sync_topbar.py`; `nav.js` opens both menus. Class order on the site is alphabetical (`CLASS_ORDER` in sync_nav, `build.py` sorts the macro data, `ROSTER` in builds.html, `CLASS_ORDER` in professions.html, `CLASSES` in talentcalc.js, the crests in index.html). `builds.html?class=<Class>` and `macros.html?class=<Class>` open a class. `guides/pvp-gear.html` is generated by `tools/make_pvp_index.py` from `data/pvp/*.json` and `prices.json`.
