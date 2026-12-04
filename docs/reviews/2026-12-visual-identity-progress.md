# Visual identity overhaul: progress

## Final summary (2026-12-04: phases 1 to 5 shipped)

### What shipped
| Phase | Result |
|---|---|
| 1 Foundation | `theme.css` tokens, stone background, three frame tiers, buttons, inputs, type; navy and flat yellow gone |
| 2 Talent calculator | painted trees per spec (27), dominant spec lights the page, points ledger, game-style tooltips, one tree at a time on phones |
| 3 Homepage | four journey paintings, title and two actions, portals, tool shelf, class crests, news, external links |
| Between | the same trees on the Builds page |
| 4 Shared chrome | leather nav and phone drawer, plinth footer, horn and gem sound buttons, Rites popover, empty states, bronze buttons, 27 spec sigils |
| Added task | five more addons, grouped; map addon linked from Library Books |
| 5 Content pages | below |

### Phase 5
1. Builds: class banner (the class's three spec paintings, crest, line), spec tabs as ribbons, cheat sheets on parchment, stat order as numbered rune chips.
2. Library Books: drop-cap zone letters, books that close when ticked, gilded reward rail with icons.
3. Macros: slate scroll inscriptions, wax-seal Copy, spell icons on the macro chips (`build.py` adds them: 430 of 487 macros; the rest name no spell we have an icon for).
4. Professions: ledger rules, leather header bands, slot names as rubrics in the margin (above the list under 900px), coin glyphs for gold, silver and copper. AHledger credit unchanged.
5. Addons: our addon as one large relic card with an engraved version plaque; equal third-party cards; stone download ledge.
6. Auction House framed as The Broker's Ledger. Hunter Hub: class banner, three spec portals, sections in a 3 + 2 grid that fills both rows.
7. A different line icon for each site under Fellow travellers.
8. Drop caps on the page intros, 40ms fade-up, body text at 16px (credits, tags and table details stay smaller), chosen class chips framed and glowing, dust over the homepage painting (off with reduced motion, paused when hidden or scrolled away).

All new styles are in `pages.css`. Small JS changes: the class banner (`builds.html`), reward icons (`library-books.html`), the dust (`index.html`). `tools/check_links.py` now accepts `builds.html?class=<Class>#<spec>/...`, checked against the class guides.

### Tested
Playwright "iPhone X" (375px, WebKit) and 1440px Chrome, all ten pages: no horizontal scrolling, phone menu works everywhere. Probed: library tick and reload, macro export selection, professions class filter and row opening, Builds banners, a Hunter portal landing on its spec, dust pausing, sound buttons (stand-in player). Rehearsal 288 checks, addon tests, link and top bar checks pass after every step. Not tested on a real iPhone.

### What is left
| Item | Note |
|---|---|
| "Your character" chip in the nav (7.7) | a feature more than a skin; not built |
| Builds: filter rows and search in one row (Part 6) | not in the phase 5 steps |
| Motion from 7.15: spec-switch flash, point-spent tick, title "ink in" | not built |
| Talent calculator extras (Part 10): "Bound Builds" grimoire, sepia Legacy mode, swipe between trees | not built |
| Section divider ornaments, per-spec favicons, sigils on phone spec tabs | not built |
| Art | no class or addon artwork exists: banners use the spec paintings, the relic card is type only; library reward icons are generic game icons, not the exact rewards |
| Professions class dots | kept: they show which classes want the enchant; the coin glyphs replaced the g/s/c letters |
| Custom cursor, new sounds | left out on the owner's instruction |
| `WH.Gatherer.addData` script error on talents and builds | older than this phase; calculators work |

## Builds page tree art (done 2026-12-04, between phases 3 and 4)
- Compact calculators reuse the Phase 2 trees: painting, title, scrim, frames, dominant-spec lighting; three side by side, one with tabs at 700px and under. Tree width follows the card (46px slots between 701 and 979px).
- Spec tabs restyled as bronze book-edge tabs (spec colour as a thin top line); the same component serves talents.html on phones.
- Paintings load lazily (`tc-lit`): checked that only the first calculator's art is requested, one image on a phone.
- Probed at both widths: "+5 points", removing a point, "Reset to build", "Open in Talent Calc" link, "Save build". Share links and storage keys unchanged. Rehearsal 288 checks, addon tests, link and top bar checks pass. Not tested on a real iPhone.
- Deviations: no page glow on builds (many calculators on one page); the build bar stays above the trees.
- Also: new `og.jpg`; old hero images and the alternate forest source removed.

## Phase 4: Shared chrome (done and approved 2026-12-04)

### Phone menu
| Closed | Open |
|---|---|
| ![Phone top bar, menu closed](2026-12-phase4/phone-nav-closed.webp) | ![Phone menu open](2026-12-phase4/phone-nav-open.webp) |

### What changed
1. Phones (700px and below): wordmark, then the menu button (on the homepage also the two sound buttons). New `nav.js` opens a leather drawer with the six links in two groups; closes on X, outside tap, Esc and link tap; locks scrolling; moves focus in and back.
2. Desktop: leather band, bronze edge, small-caps links, diamond under the active page, gold underline on hover, gem on the talent calculator. See-through over the homepage painting until you scroll.
3. Unmute is a bronze horn, the pink square a pink gem in a bronze frame. Same sounds and behaviour.
4. Footer: stone plinth, wordmark, small-caps links, a glowing rune for "new".
5. talents.html: the Talented perk switch sits in a "Rites" popover beside Talents / Legacy; the button shows "+5" when on.
6. Empty states: "Choose your calling" with nine crests on Builds; a ledger with three example searches on the Auction House.
7. "Open in Talent Calc" and the guide links are bronze buttons.
8. 27 spec sigils (our own line drawings, in `specs.css`) in tree headings, build cards and saved builds.

### Tested
Playwright: "iPhone X" profile (375px, WebKit engine) and 1440px Chrome, all ten pages: no horizontal scrolling, drawer open / X / Esc / outside tap / link tap, menu rows at least 44px. Sound buttons checked against a stand-in YouTube player. Rites, empty states and sigils probed on both sizes. Rehearsal 288 checks, addon tests, link and top bar checks pass. Not tested on a real iPhone.

### Deviations from the bible and open points
| Item | Note |
|---|---|
| "Your character" nav chip (7.7) | not in the phase 4 steps; not built |
| Spec sigils on the phone spec tabs | not added: the tabs are already tight at 375px |
| talents.html script error | `WH.Gatherer.addData` is undefined when Wowhead's data script loads; the calculator works. Noted before this phase's testing ended; in the backlog |

## Phase 3: Homepage (done 2026-12-04)

### What changed
- `index.html` rebuilt: four new paintings (12 webp, 14 to 188 KB, srcset), owner's right-half layout, then portals, shelf, crest row, news, external links. Side panels, Google favicons and the unused ribbon style removed. Sound buttons and their script unchanged. Topbar unchanged.
- `tools/rehearse.js`: home checks now test that the title and buttons stay in the right half (or above the art), four portals, nine crests, sound buttons present.

### Tested
All four paintings at 1440px and in a 390px phone frame; sections below the fold at both; rehearsal 288 checks, link and top bar checks pass. Not tested on a real iPhone.

### Deviations from Part 9
| Item | Bible | Done | Why |
|---|---|---|---|
| Layout | centred title, lower third | right half; above the art on phones | owner override |
| Status plaque | "The realm is open" with a green rune | "Server status · Normal Alliance EU", gold rune, linking out | the page does not know whether the realm is up |
| Countdown | | kept; shows "WoW Forever is live!" after launch | existing feature |
| Crest links | each class's hub | Hunter Hub for hunter, talent calculator for the rest | no other hubs yet |
| Crest layout | ring or arc | one row | owner asked for a row |
| Traveller's Notes | carousel | one note card | only one note |
| Particles, nav over the art, plinth footer | | not done | phases 4 and 5 |

## Phase 2: Talent calculator (done 2026-12-04)

### Owner decisions (override the bible)
- Tall per-tree art sits inside each tree frame; no full-page art. The dominant spec is light only (page glow and vignette, brighter frame).
- The Unmute button and pink square on the homepage are in-jokes: never remove them; restyle in phase 4 (bronze horn icon; pink gem in a bronze frame).
- All nine class buttons on one row (done now, not phase 4). The homepage art is not to be touched (a dusk version is coming).

### What changed
- `specs.css` and `assets/art/specs/` (27 webp, 24 to 95 KB, 1.5 MB in all; only the shown class's three load).
- `talentcalc.js`: tree titles, `data-spec` per tree, `opts.world` sets `body[data-class][data-spec]`, ledger under the trees, phone spec tabs, "Saved builds" button in the phone ledger. Share code, links and storage keys unchanged.
- `talentcalc.css`: framed trees (340 x 609, 52px slots), slot states, sticky ledger with 51-point rail, game tooltip.
- `theme.css`: tooltip tokens; one-row class strip (talents, builds, macros), crests only under 760px.

### Tested
1440px and 390px (phone frame) screenshots; scripted probe of dominant switching, tooltip, phone tabs, reset and the saved-builds button; rehearsal 294 checks, addon tests, link and top bar checks pass. Not tested on a real iPhone.

### Deviations from the bible
| Item | Bible | Done | Why |
|---|---|---|---|
| Spec art | one wide 2560 x 1440 background per spec, mobile crop | tall art per tree, one 680px file | owner decision |
| Scrim | at least 60% | per image, 28% to 74% | the dark paintings need less; Rogue and Warlock art would vanish at 60% |
| Tooltip radius | 3px (7.11), 2px max elsewhere | 3px | copies the game |
| Slot size | 44px | 52px (46px under 360px) | fills the taller frame |
| Locked slot | 50% opacity | grey and darkened, opaque | art would show through the icon |
| Spec sigils | in tree head and tabs | not yet | phase 4 sigil set |
| Sounds, "Bound Builds" grimoire, sepia Legacy mode, swipe, particles | Part 10 | not done | not in the phase table scope; phase 5 or later |
| builds.html calculator | | new slot states and tooltip, no art or ledger | builds is phase 5 |
| Class strip on phones | | crests without names | nine on one row at 390px |

## Phase 1: Foundation (done 2026-12-04)

### What changed
- New `theme.css` (tokens 7.2, stone background with noise and vignette 7.3, frame tiers 7.4, buttons 7.9, inputs 7.10, type faces and colours 7.13, hover, focus and motion base 7.14 to 7.15), linked last on every page.
- `assets/ui/`: `stone-noise.svg`, `frame-panel.svg`, `frame-relic.svg`, all about 1 KB or less. Our own drawings.
- Old page tokens removed; navy and flat-yellow values replaced by tokens; pills and large radii squared to 2px; fonts swapped; theme colour and manifest updated.
- Top bar recoloured through `tools/sync_topbar.py`. The relic frame is used once, on our own addon card.
- `?v=` bumped on the talent and legacy calculator files; `shaman.css`, `shaman.js` bumped.
- Fixes found while testing: unspent talent counters had become invisible; library book names for skipped books and the book checkboxes failed the accessibility audit.
- `tools/rehearse.js`: the contrast check reads the page colour from `<html>`, since `body` is now see-through.

### Tested
Every page at 1440px and in a 390px phone frame, served by `python -m http.server`. Rehearsal: all 294 checks pass. Addon tests, link check and top bar check pass.

### Deviations from the bible
| Item | Bible | Done | Why |
|---|---|---|---|
| H2/H3 font | Marcellus SC (also in Part 12 list) | Marcellus SC replaces the old Marcellus | follows 7.13 |
| Body font | Alegreya Sans or IBM Plex Sans | Alegreya Sans 16px base | owner approved |
| Text sizes | full type scale | faces, colours and line height; most page sizes kept | no layout changes in this phase |
| Selected class buttons | | still filled with the class colour (Priest white, Rogue yellow) | class identity, not the site's yellow; revisit with the crest strip (phase 2) |
| Toggles | book-edge tabs | active segment is bronze with gold text; tab shape not redrawn | would change layout; phase 4 |
| Drop caps, page load fade-up, custom cursor | 7.13 to 7.15 | not done | belong with the page re-skins (phase 5) |
| Secondary and danger buttons | classes | defined in `theme.css`; existing page buttons keep their own classes | adopt per page in later phases |
| Footer "new" dot | no pills | still round | it is a dot, not a pill; footer is phase 4 |

### Left
Phase 2 talent calculator, 3 homepage (including the emoji sound button), 4 shared chrome (leather nav, footer, class picker, sigils), 5 content pages.
