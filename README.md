# Road to Forever

Companion site and in-game addon for **World of Warcraft: Forever** (Classic+): builds, talent calculator,
professions, macros and addon list. Site: https://nobody174.github.io/wow-forever/ . The addon lives in `addon/RoadToForever/`.

Developer notes are in `CLAUDE.md`, `addon/ADDON_PLAN.md`, `BACKLOG.md`, `ROADMAP.md` and `CHANGELOG.md`.

## Where things live

| Folder | What it holds |
|---|---|
| root | The site's main pages (`index`, `builds`, `talents`, `professions`, `auction-house`, `macros`, `addons`, `news`, `library-books`), their shared CSS and JS, the JSON data they read, `404.html`, and the build entry points `build.py` / `data.py` (GitHub Pages serves the root, so these stay put). |
| `guides/` | Class hubs and spec quick starts (`<class>.html`, `<class>-<spec>.html`), generated from `tools/quickstart/*.json`, plus the hand-written Hunter hub and Restoration Shaman guide. Each page carries `<base href="../">`, so its links resolve from the site root. Old root links are forwarded here by `404.html`. |
| `assets/` | Site images: icons, link-preview image, hero art, spec art, frame SVGs. |
| `tools/` | Site build and check scripts (`gen_quickstart.py`, `sync_topbar.py`, `check_links.py`, price and data pulls); `tools/quickstart/` holds the guide data. |
| `addon/RoadToForever/` | The in-game addon, exactly as it ships. |
| `addon/` (rest) | Addon developer files: `ARCHITECTURE.md`, `ADDON_PLAN.md`, `HARDENING.md`, `tests/`, `tools/`, `art/` sources, `dev/` (in-game test lists). |
| `docs/` | Maintainer notes per area (see the table in `CLAUDE.md`); `docs/plans/` for feature plans and handoffs, `docs/reviews/` for design reviews. |
| `archive/` | Parked work (Mr.BiZ). Not served as a feature, not extended. |

## Data and credits

We build on other people's open work and say so:

* **Blizzard Entertainment** owns World of Warcraft, its game data and art. Item, recipe and faction tables are read from the game client.
  This project is not affiliated with or endorsed by Blizzard.
* **CMaNGOS** (classic-db, GNU GPL v2) and the **VMaNGOS** contributors: Classic drop, vendor and quest data, the base of most
  community loot databases.
* **AtlasLoot Continued** (Okrah, Lag and contributors, GNU GPL v2): the community's Forever dungeon loot lists, read from the addon's data file.
* **ForeverDB**, **ForeverChanges**, **Wowhead Forever**, **WCLBox**: Wowhead's tooltips are shown on the site, ForeverChanges is the source of the
  enchant lists, and item names on the Auction House page come from **新手盒子·魔兽世界无限数据库 (WCLBox)**. Prices come from **AHledger**
  (link shown wherever they appear).

The best-in-slot system (Mr.BiZ) was parked on 2026-12-03 and lives in `archive/mr-biz/`.

Data we redistribute that comes from GPL sources keeps that licence note.

Fonts bundled with the addon (`addon/RoadToForever/media/fonts`, SIL Open Font License 1.1, licence files next to them): **Cinzel**
(The Cinzel Project Authors), **Marcellus SC** (Astigmatic) and **Alegreya Sans** (The Alegreya Sans Project Authors), used by the addon's Codex look.
