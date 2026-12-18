# Plan: top bar with a Classes dropdown

Status: BUILT on branch `nav-classes-dropdown` (2026-12-19), owner chose A + B, dropdown lists hubs plus specs and PvP gear. Not merged.

## Why
Class pages (9 hubs, 27 spec quick starts, Resto full guide, and now the Enhancement PvP gear page) are not in the top bar.
You reach them only from Home, a class crest, or links inside other pages. The PvP gear page has no entry point of its own at all.
New players on the path "character -> UI" have no direct way to "my class".

## What exists today
- Top bar: Builds, Talent / Legacy Calc, Professions, Auction House, Macros, Addons. Library Books and News only from 1600px.
- Phone: leather drawer with two group headings (Character, Interface), opened by the hamburger (`nav.js`).
- `me-chip`: after you pick a class on Builds or Talents, a crest with your class appears in the bar and opens `guides/<class>.html`.
- Nav markup is copied into 50 pages (49 HTML pages plus `template.html`); `tools/gen_quickstart.py` writes it for the generated guides.
  `tools/sync_topbar.py` syncs only the CSS between the topbar markers, not the markup.

## Locked decisions this touches (ROADMAP.md)
- "Top bar: no More menu and no Hunter Hub link."
- Class pages stay out of the top bar (class quick-starts plan).
A Classes dropdown reverses the second one and is a menu, so it brushes the first. The owner must overturn or amend them explicitly.

## Options
| | A. "Classes" dropdown in the top bar | B. Class tab strip under the banner | C. Links only (Home + crest) |
|---|---|---|---|
| Finds a class from any page | yes | only once on a class page | partly |
| Finds PvP gear / spec pages | via the class hub | yes, directly (Overview, Elemental, Enhancement, Restoration, PvP gear) | no |
| Cost | markup change on 50 pages, new CSS and JS | one shared strip, generated pages and the PvP page | none |
| Conflicts with locked decisions | yes | no | no |

**Recommendation: A and B together, in that order.** A is the one-click way in from anywhere. B answers "where is the PvP gear page" without bloating the bar.
If only one is wanted: B alone needs no overturned decision and fixes the PvP discoverability gap today.

## Design (option A)
- One new top bar item, "Classes", placed between Professions-side items and Macros: `Character | Classes | Interface` in the phone groups too.
- Desktop: a button (not a link) that opens a panel of nine entries in the fixed class order (Priest, Warlock, Mage, Rogue, Druid, Shaman, Hunter, Paladin, Warrior),
  each with its class icon and colour from `nav.js` `COL`. Click or Enter opens, Esc and outside click close, arrow keys move, the panel is a plain list of links (works without the menu JS: the button also links to `index.html#classes`).
- Optional second level later: hover or expand a class to show its specs and PvP gear. Start with hub links only.
- Phone: inside the existing drawer as a collapsible group (accordion), same 44px rows.
- `me-chip` stays and keeps opening your class; the dropdown marks your class with the chip colour.
- Wide enough widths only: below 1250px the bar already stacks and gets tight, so check 701-1250px first.
- Styling follows the design system: bronze, hairline or panel tier, radius 2px, no new hard-coded colours. Top bar CSS lives in `tools/sync_topbar.py` (hard rule 3).

## Design (option B)
- A strip `<nav class="class-tabs">` under the banner on class pages: Hub, one tab per spec, PvP gear (only where the page exists).
- Generated from the quick start JSON (`gen_quickstart.py`); the hand-written Resto guide and the PvP page get it from the same template function or a small shared include.
- PvP gear tab appears only for specs that have `data/pvp/<spec>.json`.

## Steps
1. Owner decision: A+B, B only, or A only (and amend ROADMAP locked decisions).
2. Move the nav markup into one source: extend `tools/sync_topbar.py` (or a new `tools/sync_nav.py`) to rewrite the `<nav id="site-nav">` block on all 50 pages, with `--check` in CI like the CSS. Do this first, with no visible change, so later nav edits are one command.
3. Add the Classes item (markup in the sync tool, CSS in `sync_topbar.py`, behaviour in `nav.js`). Bump the `nav.js?v=` query everywhere.
4. Build the tab strip (B) and wire the PvP page into it.
5. Update `docs/site-pages.md`, ROADMAP locked decisions, CHANGELOG, `news.json`.

## Tests
- `python tools/sync_topbar.py --check`, the new nav `--check`, `tools/check_links.py`, `tools/check_quickstart.py`, `addon/tests/run_tests.py`.
- `tools/phone_check.mjs` on Home, Builds, a class hub, the PvP page: no overflow, tap targets 44px.
- Keyboard: Tab to Classes, Enter opens, arrows, Esc closes, focus returns to the button.
- Widths 375, 700, 701, 900, 1250, 1600, 1920.
- browser-review in design mode (a DESIGN-BRIEF.md exists, so it runs automatically after the change).

## Risks
- 50-page markup rewrite: do it with the sync tool and a diff review, not by hand.
- Dropdown on touch: no hover-only behaviour.
- Bar width between 701 and 1250px: the existing links already tighten at 900px; a ninth item may force the stacked layout earlier.
- Class order and colours must stay one source (`nav.js` `COL`).

## Decision needed
1. Overturn "class pages stay out of the top bar" and "no More menu"? (A needs it, B does not.)
2. Dropdown entries link to hubs only, or hubs plus specs and PvP gear?
3. Should the class crest (`me-chip`) stay once the dropdown exists?
