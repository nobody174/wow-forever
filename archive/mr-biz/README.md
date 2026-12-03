# Mr.BiZ (parked 2026-12-03)

The best-in-slot system, taken out of the site and the addon because our item data is not good enough and other addons
do this better. Nothing here is built, tested, linked or shipped in the addon zip.

| Folder | What |
|---|---|
| `site/` | `bis.html` and the generated `bis-data.json` |
| `bis/` | the data pipeline (sources, scrapers, `build_bis.py`, notes) |
| `addon/RoadToForever/` | the addon files: Gear tab, item data, upgrade arrows and score, character-window panel and marks, wishlist tracker, source recorder |
| `addon/BiZMe/` | the personal-upgrades research and plans |

## Bringing it back
The git tag `archive/mr-biz` is the last commit where everything was wired in and its tests passed. Easiest:
`git diff archive/mr-biz <the commit that parked it>` shows every hook that was removed (TOC, tabs, Home card, slash
commands, locale strings, settings defaults, tests, nav links, `build.py`). Players' wishlists and recorder notes were
left in their SavedVariables, so they reappear with the code.

`tools/wclbox_pull.py` stayed in `tools/`: the auction house search is built from the same download.
