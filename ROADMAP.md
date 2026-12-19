# Roadmap

Future/unscoped ideas — the "someday" bucket — plus locked design decisions and
their history. Not active work; see [BACKLOG.md](BACKLOG.md) for what's actually
being worked on next.

## Someday ideas

- Arena/PvP-specific macro set (arena1-3 tokens, stopcasting) if that ever becomes
  something we actually want covered. Deferred: the site is general-purpose / PvE-leaning; revisit only if PvP macro requests come in.
- **Mr.BiZ comes back** (parked 2026-12-03: our item data was not good enough and other addons do this better): only with a much better data source. Code and research: `archive/mr-biz/`.
- Group picks: shared list everyone can write to (needs a backend; today only the owner publishes, Saved builds are per browser).
- Addons page: grow the list as we adopt more addons.

## Locked design decisions

- **Top bar:** since 2026-12-19 a "Classes" menu (nine hubs in alphabetical order, each with Builds and Macros chips, its specs and PvP gear, and an "All PvP gear" link) and a "More" menu (News, Library Books) sit in the bar; the phone drawer lists the same links flat. No Hunter Hub link of its own. Class order on the site is alphabetical (the addon keeps its older order). Links and menus come from `tools/sync_nav.py`, the style from `tools/sync_topbar.py`, the behaviour from `nav.js`.

- **Countdown target:** `2026-11-04T23:00:00Z`, fixed — confirmed correct as UTC,
  not a bug when it displays as Nov 5 in timezones ahead of UTC.
- **Site title:** "Road to Forever" (renamed from "Venom & Trollmann's Road to Forever" on 2026-09-30).
- **Macro style rules** (targeting conventions, `#showtooltip` placement,
  255-char limit) are locked in `CLAUDE.md` — treat any deviation as a bug, not
  a style choice, unless explicitly revisited.
- **Hero image pipeline:** local ComfyUI (SDXL base, no LoRAs) generation +
  Pillow finalization is the established asset pipeline for this project — reuse
  it for future site art rather than switching tools mid-project.
