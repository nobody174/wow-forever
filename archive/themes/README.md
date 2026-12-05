# Five window looks and six waypoint arrows (parked 2026-12-04)

Cut in phase 2 of the addon visual overhaul (`docs/reviews/2026-12-addon-visual.md`, sections 6 and 7.9): Obsidian Night,
Ember & Iron, Frost & Void, Scribe's Tome and Gnomish Workshop, the "Choose a look" gallery, and the arrow looks Stone arrow,
Gold dart, Block, Needle, Plate and Stone slab. Nothing here is built, tested, linked or shipped in the addon zip.

| Folder | What |
|---|---|
| `addon/RoadToForever/UI/` | the book look (`DecoBook.lua`), the toy look (`DecoToy.lua`), the gallery (`ThemePicker.lua`) |
| `addon/RoadToForever/media/` | each look's textures, the gallery's, the six arrow sprite sheets |
| `addon/RoadToForever/media/fonts/` | their ten bundled fonts with the OFL licence files |
| `addon/art/` | the Blender models of the cut arrows; `sources/` holds the PNG slices and the two cut arrow pictures |

## Azeroth Reforged (parked in phase 3)
Replaced by the Codex look. Its textures (`addon/RoadToForever/media/azeroth/`) and PNG slices (`addon/art/sources/azeroth/`)
moved here. A saved `azeroth` look now loads as Codex. The variable Cinzel font it used is kept as a source in
`addon/art/sources/codex/fonts/` (the addon ships a static SemiBold cut from it).

## Bringing it back
The git tag `archive/themes` is the last commit where everything was wired in and its tests passed. The drawing code that
lived inside shared files (`Theme.lua`, `UI/Deco.lua`, `UI/Home.lua`, `UI/MainWindow.lua`, `UI/Settings.lua`, `Nav.lua`,
`Locale.lua`, the tests) is not copied here: `git diff archive/themes <the commit that parked it>` shows it.

Saved settings: a player's saved cut look is now loaded as Codex, and a saved cut arrow as Gilded; the old value
is overwritten.
