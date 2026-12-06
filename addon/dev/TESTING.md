# Road to Forever: open tests

Reply with the number: `5.25 done`, `5.38 needs more testing`, `5.41 not working: <what you saw>`. Numbers never change (gaps are fine). A checklist page with boxes and comment fields is built from this file: `python tools/testing_html.py`, then open `addon/dev/TESTING.html`.
**Only open tasks live here.** A confirmed test moves to `COMPLETED_TESTING.md`.
Checked against release 0.84.2 on 2026-11-09 (labels updated). Round of 2026-11-22 processed.

**Setup:** newest release zip in AddOns, `/console scriptErrors 1`. Taint check: `/console taintLog 1`, play, `/reload`, search `Logs\taint.log` for `RoadToForever`.

## To test
No new or removed files in 5.124 to 5.128 and 5.135 to 5.140: `/reload` is enough after copying. **5.141 needs a full client restart** (textures changed on disk).

- **5.124 Home (unreleased):** open Home in Codex and Classic. The plate shows class, spec points, level and experience. "Train now" shows spells with icons and a cost (hover an icon); "Next talent point" shows your followed build's next talent, or a button to pick one. The gold frame sits on training when you can pay for something, else on talents when points are free. Cards and the three bottom buttons open the right page.

- **5.125 Settings behind the cog:** look, size (70 to 130%), opacity (70 to 100%), combat boxes, minimap boxes, "New macros go to", Import, Remove all macros (asks first; cancel is fine), Reload UI, Export professions. Alts Save / Apply on the right; on a Hunter or Druid the class setup block below them, on other classes nothing there. The tab strip has five tabs; `/r2f settings` opens this page.

- **5.126 Tweaks > Game:** the six quick settings are there, each one changes the game and shows the true state; there is no Reset button on this page. In a fight (window kept open) they are greyed.

- **5.127 Welcome (only possible on a fresh install):** with the game closed, move `RoadToForever.lua` out of `WTF\Account\<name>\SavedVariables` to a safe place, log in: Home opens once with a welcome and one chat line; after `/reload` it does not come back. Put the file back afterwards. Skip this one if you prefer; the automated test covers it.

- **5.128 Tooltip and Talents:** the minimap button's tooltip shows a "Train now" line and your next talent point when there are any. On Talents, the "reached at level" line is easy to read (11 does not look like II).

- **5.135 Tweaks rail (unreleased):** Tweaks opens with a list of plain text categories on the left (Quests, Vendors and mail, Chat and screen, Bags, Action bars, Alerts, Reminders, Arrow, then Game apart). The chosen one has a bar and brighter text; the number on the right is how many things are on in it (none when 0). Click through all of them: each page fits, nothing is cut off, in Codex and in Classic.

- **5.136 Rows and options:** a row is a switch, its plain name and one grey line at full width. On Alerts, tick "ability ready alert": a small chevron (+) appears on its row; it unfolds the text size and outline; unticking hides both. After `/reload` the chevron is as you left it.

- **5.137 Reset page:** a small red button in the page header asks "Turn everything on this page off again?" before it does anything; Cancel changes nothing. The Game page has none.

- **5.138 Reminders:** one list with every reminder for your class, each with its name, "on screen" or "off", and a chevron only while it is on. Unfolded: Lock, size, and (Hunter) the "warn when under" slider. "Missing group buffs": a grid with a class crest per column and the buffs as icons; clicking an icon dims or lights it. Crests and icons draw (no green or black squares).

- **5.139 Arrow:** size and look buttons with a preview that changes when you click; the preview matches the arrow you get from `/way`.

- **5.140 Scroll bar:** a page that fits shows no scroll bar or stray icons (the odd small icons seen on the phase 5 screenshots); one that does not fit (Reminders with several unfolded) scrolls with the wheel.

- **5.141 Smaller textures (unreleased):** after a full client restart: Talents in Codex show all three paintings for your class and for another class (no green or black squares, no wrong colours); the waypoint arrow looks sharp in both looks (`/way` somewhere, Tweaks > Arrow, Gilded and Flat, all three sizes); the Home plate and the title bar show their symbols; the buttons and frames of the window look as before.

- **5.107 Clearcasting warning (unreleased, 2026-12-02, needs the Elemental Focus talent):** when Clearcasting procs, a "CLEARCASTING!" icon with one raid warning sound should appear, in and out of combat, and vanish once the proc is used up. In combat the buff is hidden, so it is guessed from a shock's mana cost (Earth Shock; not Lightning Bolt, Maelstrom Weapon cuts that by 20% per stack): if it fails, `/r2f debug clearcasting` in a fight with the proc up and send all lines (include the shock cost line). Tweaks/Reminders tab or `/r2f clearcasting lock` unlocks it for moving.

- **5.108 New macro tabs and level 60 builds (0.90.0):** log in after updating and check the chat line about updated macros. Macros tab: your class shows General plus one tab per spec, with icons; drag a few new macros to a bar and cast them, starting with ones that use a cooldown and then a spell (Inner Focus, Nature's Swiftness, Presence of Mind). Macros you had already made should still work. Talents > Recommended: the list fits on screen, names start with the spec, and picking one fills the board.

## Cannot be tested yet (needs higher level / talents / release)
4.13 group picks (needs an owner publish) · 13.9 Druid Starsurge / Sunfire / Starfall / Lacerate macros · 13.11 Dire Bear Form at 40 · 14.1 Hunter Strider Kick · 14.2 Paladin Twist of Light seal swap · 14.4 Shaman Elemental Mastery
