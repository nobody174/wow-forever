# Visual identity overhaul: progress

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
