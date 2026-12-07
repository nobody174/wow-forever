# Road to Forever (addon): UX and visual review, "Codex" design bible and plan

Reviewed 2026-12-04. Sources: the 23 screenshots in `addon/art/screenshots/` (removed from the folder on 2026-12-07, still in git history before that date), the addon source at TOC 0.91.0,
`addon/ARCHITECTURE.md`, `addon/HARDENING.md`, and the site identity (`docs/reviews/2026-12-visual-identity.md`,
`theme.css`, `specs.css`). Addon tests at review time: 31068 passed, 0 failed.

Tags used below: **[seen]** = visible in a screenshot, **[code]** = read from source, not confirmed in game.

---

## 0. Read this first

### 0.1 The screenshots are of 0.89.1, the repo is 0.91.0
The Home footer in the shots reads v0.89.1. Since then:

| First-look finding | State in 0.91.0 |
|---|---|
| Mr.BiZ still in the addon (Home card, menu item, Gear page) | **Fixed in 0.91.0.** Tab, card and data are gone. Only leftovers remain (0.3). |
| Bags page: upgrade arrows, slot marks, upgrades panel, wishlist | **Gone.** Only free slots, sort, movable, lock remain. |
| Macros tabs | **Changed in 0.90.0**: General plus one tab per spec. The three macro shots are outdated. |
| Dead countdown | **Still there.** |
| Red buttons for everything | **Still there.** |
| Home is a settings wall | **Still there** (only the first card changed to "Macro Book"). |
| Tweaks tabs look like actions, panel mostly empty | **Still there.** |
| Talents action row cramped | **Still there, and it is a layout bug** (4, W1). |

Also: there are **six** non-Classic themes, not five (Azeroth, Obsidian, Gnomish, Scribe, Frost, Ember). Section 6
gives a verdict on all six.

### 0.2 Screenshot map

| Screenshot | Window | File(s) |
|---|---|---|
| `home.png` | Home, Classic | `UI/Home.lua`, `UI/Settings.lua`, `UI/MainWindow.lua` |
| `home-themes.png` | "Choose a look" gallery | `UI/ThemePicker.lua` |
| `themes-azeroth_reforge.png` | Home, Azeroth Reforged | `UI/Deco.lua`, `Home.placeAzeroth` |
| `themes-obsidian_night.png` | Home, Obsidian Night | `UI/Deco.lua`, `Home.placeObsidian` |
| `themes-gnomish_workshop.png` | Home, Gnomish Workshop | `UI/DecoToy.lua`, `Home.placeGnomish` |
| `themes-scribes_tomb.png` | Home, Scribe's Tome | `UI/DecoBook.lua`, `Home.placeScribe` |
| `themes-frost_void.png` | Home, Frost & Void | `UI/Deco.lua`, `Home.placeFrost` |
| `themes-emeber_iron.png` | Home, Ember & Iron | `UI/Deco.lua`, `Home.placeEmber` |
| `build-talents.png` | Builds & talents | `UI/TalentPanel.lua` |
| `training.png` | Training | `UI/Training.lua` |
| `gear-MrBiz.png` | Gear (removed in 0.91.0) | `archive/mr-biz/` |
| `setup.png` | Setup (class without a setup) | `UI/SetupTab.lua` |
| `macro-universal.png`, `macro-shared.png`, `macro-shadow.png` | Macros (0.89.1 sections) | `UI/MacroBook.lua` |
| `tweaks-quests.png`, `tweaks-vendor_loot.png`, `tweaks-chat_screen.png`, `tweaks-bags.png`, `tweaks-alerts.png`, `tweaks-actionbars.png` | Tweaks pages | `UI/Gameplay.lua` |
| `tweaks-classicons.png` | Tweaks > Class icons | `UI/Gameplay.lua`, `UI/Reminders.lua` |
| `tweaks-waypointarrow_arrow.png` | Waypoint page and the arrow | `UI/Gameplay.lua`, `Nav.lua` |

**No screenshot of** (take these before the phase that touches them):
- Dialogs: Import window, confirm dialog, name prompt, copy box (`UI/ImportFrame.lua`, `UI/Widgets.lua`).
- Menus: minimap button, its tooltip and menu; Macros Options and right-click menus; Loadouts, Recommended, Share menus.
- Tooltips: macro, talent, training spell, quick setting.
- Talent states: learn confirm, a learn run in progress (Stop button), preview with conflicts, another class on the board.
- On-screen HUD: every reminder icon (stance, ammo, repair, pet, aspect, Maelstrom, Clearcasting, imbue, rested, food and
  other buff timers, tracking, group buffs), combat banner, reactive alert, flight timer, map pin.
- Marks on game windows: copy-chat button and window, mail alts button, quest log boxes, reward sell price, bag free
  slots and sort button, action bar tint and cooldown numbers.
- States: fresh character (no trainer visited, no followed build), in combat on every tab, Setup for Hunter or Druid,
  Macros while browsing another class, "update available" line.
- Environment: 50% and 150% size, UI scale 1.0 on 1080p, key bindings page, any non-Home tab under any non-Classic theme.
- All of Home, Macros and Bags again on 0.91.0.

### 0.3 Leftovers found in 0.91.0 [code]
- `Locale.lua` `HOME_FOOTER_TIP` still promises "best in slot gear".
- `Locale.lua` `NAV_DESC.home` still says "Countdown, your next steps and shortcuts."
- `media/upgrade.tga` (bag upgrade marker) is no longer referenced; `addon/art/export_arrow.py` still writes it.
- `Theme.lua` role `bizBack`, `Library.lua` tab key `bis`.
- `Deco.TabPanel` was a "pilot on the Gear tab"; now only the Talents board calls it.
- "BiZNav" survives in `NAV_PIN_TIP` and `/bizway`. The arrow is not Mr.BiZ; the name confuses. Keep `/bizway` as an
  alias (it is in BACKLOG as the owner's call), drop "BiZNav" from player-facing text.

---

## 1. What the addon does, window by window

Grades: how well the window serves a player who is playing right now.

| Window | What it does | Grade | Verdict |
|---|---|---|---|
| **Home** | Macro Book card, 6 game CVar switches, minimap switches, theme button, training summary, next talent point, profession export, countdown, footer | **D** | A settings page wearing a dashboard's name. |
| **Builds & talents** | Talent calculator for all classes, link load/copy, loadouts, recommended builds, share to group, build-in-order stepper, learn the build | **B-** | The best feature in the addon, in a broken layout. |
| **Training** | Trainer spells: now, next level, later, with costs | **B** | Clear and useful. Missing a total and a filter. |
| **Setup** | One-click class setup (Hunter, Druid layouts), undo; save/apply general settings | **D** | For 7 of 9 classes the top half says "There is no setup for this class." A whole nav slot for two buttons. |
| **Macros** | Bundled and imported macro library by class and spec, drag to bars, tidy, options | **B** | Spellbook metaphor works instantly. Wasteful layout. |
| **Tweaks** | 8 sub-pages: quests, vendors, chat, bags, alerts, arrow, class icons, action bars | **C-** | Strong features, buried and badly laid out. |
| **Theme gallery** | 7 looks with preview, keep, revert | **C** | Well built interaction for the wrong problem. |
| **Import window** | Paste a site export | (no shot) | Only for custom strings now that macros are bundled. |
| **Waypoint arrow** | `/way`, corpse arrow, map pin, 8 arrow looks, 3 sizes | **B** | Useful; text unreadable over bright ground; too many looks. |
| **HUD reminders** | ~14 on-screen icons and warnings, banner, alerts, flight timer | (no shots) | Probably the most used part in raids, and the least designed. |
| **Minimap button** | Open, setup, meters, tracking, reload | (no shot) | Sensible. |
| **Game-window add-ons** | Bag count and sort, copy chat, mail alts, quest boxes, reward price, action bar tint | (no shots) | Keep native looking. |

---

## 2. UX review

### 2.1 First run
- Nothing happens. Macros are installed silently (`Bundle.lua`), no welcome line, no window. A new player must notice a
  minimap button.
- Opening Home teaches nothing: no class, no level, no "do this first". Training is empty until a trainer is visited, and
  "Next talent point" only exists after a build has been followed, which Home does not explain or offer.
- **Defaults contradict the promise.** Tweaks says "Everything is off until you tick it", `ARCHITECTURE.md` says the same,
  but several reminders default to shown (stance, tracking, group buffs, ammo, aspect, Maelstrom, Clearcasting, imbue,
  buff timers), and Maelstrom and Clearcasting default to **sound on**. [code]
- **Default HUD positions are the owner's own coordinates** (`Library.lua`): offsets such as y = 428 to 550 from screen
  centre. At UI scale 1.0 the screen is 768 units high, so anything above 384 is clamped to the top edge. Stance, Seal and
  Slice and Dice share one spot. New users likely get icons piled at the top of the screen. [code]
- Default arrow position (y = 369) has the same problem.

### 2.2 Setup
- Class setup depends on Edit Mode layouts with specific names. For strangers it is invisible or inapplicable.
- "Save my general settings / Apply" is genuinely valuable for alts and is hidden under a tab whose headline is a failure
  message.
- Settings are scattered over five places: Home (CVars, minimap, theme), top bar (size, opacity, reload), Tweaks (8
  pages), Macros > Options (slot target, import, remove all), Setup.

### 2.3 Daily use
- The two questions a leveller has ("what do I train?", "where does my point go?") are answered by 12px text that is cut
  mid-word: `Train now: 14 spells, 2g 9s 78c (... Devour...`. [seen] The talent line is a heading with nothing under it in
  five themes. [seen] Cause: `Home.Layout` calls `oldShown(true)`, which re-shows the heading that `Home.Refresh` hid. [code]
- Nothing on Home is clickable except the Macro Book card. Training text does not open Training.
- Size and Opacity sliders, touched twice in a character's life, occupy the most valuable strip of every page. The slider
  code needs 70 lines of workarounds because it rescales the window it lives in.
- "Reload UI" is a permanent top-bar button in the same red as "Learn this build". That is a developer's button.
- Tweaks pages: one column of switches, hint text wrapped at 200px inside a 660px area, more than half the window empty
  [seen], while Alerts and Class icons are **clipped and scroll** (364px viewport, about 150px of unused window below). [seen]
- Class icons is really "on-screen reminders". Nobody looks for gear repair under "Class icons".
- No search, no "what is switched on" overview, no way to place all HUD pieces at once (each has its own lock switch).
- Arrow look is chosen from 8 red buttons with names like "Block", "Plate", "Needle" and no preview; selection is only
  gold text against white text. [seen]

### 2.4 In combat
- The window is **820 x 664** on a 768-high screen at UI scale 1.0: 86% of screen height, strata HIGH, and it does not
  close or fade when a fight starts. Themes grow it up to 1100 x 704; at the 150% slider it cannot fit at all. [code]
- Combat handling is correct (writes refused, buttons greyed, learning stops). The UX is not: a grey button and one red
  line.
- Home keeps an `OnUpdate` running every second to refresh a countdown that ended on 2026-11-04. [code]
- HUD pieces: each draws its own style (flat coloured square border, game fonts), so a player cannot tell "R2F warns me"
  from any other addon, or "missing now" from "running out soon" at a glance.

---

## 3. Visual review

### 3.1 Classic
Flat `(0.07, 0.07, 0.09)` fill, Blizzard dialog border, Blizzard red buttons tinted nowhere, gold game font. It is not
ugly, it is **unstyled**: it looks like a 2006 config panel. Problems:
- `UIPanelButtonTemplate` for tabs, segment pickers, pagination, actions and destructive actions alike. No hierarchy.
- Three selection languages: gold bar in the sidebar, gold underline on Tweaks tabs, gold text on arrow buttons.
- Two toggle languages: green pill switch (Classic) against the site's framed rune checkbox. The pill is exactly what the
  site bible bans.
- No grid: headings start at x = 204, 221, 226 and 306 on different pages, because old 540 x 500 pages are "centred until
  they are reflowed one by one". They never were.
- Dim 10px hint text on near-black is hard to read at small UI scales.

### 3.2 The six themes

| Theme | Quality | Distance from site (0 = same, 10 = another product) | Problems seen |
|---|---|---|---|
| **Azeroth Reforged** | Best of the six. Real frame art, Cinzel + Alegreya Sans already bundled. | **3** | Banner overlaps the top edge; Size/Opacity labels collide with the frame; flat bright yellow buttons; pill switches; theme button hangs outside the page panel; footer inside the dashed box. |
| **Scribe's Tome** | Handsome idea, weak execution. | 6 | 1100 wide; 400px of it is a table of contents; gallery card names are invisible (dark on dark) [seen]; "Book I / Book II" labels are wrong; parchment glare in a night raid. |
| **Ember & Iron** | Competent industrial skin. | 7 | 1010 wide; an empty band across the top where the countdown was; icon tiles with duplicate star and shield icons; mixed case (HOME, Training, Setup). |
| **Frost & Void** | Pretty mockup, poor tool. | 9 | Pills and orbs; a giant ring around "Forever is live"; Quick settings overflow their card [seen]; low contrast dim text; nav labels touch the page. |
| **Obsidian Night** | SaaS dashboard. | 10 | Exactly the look the site just destroyed. "Keep this look" and "Export professions" are near invisible dark text on dark teal [seen]; empty hero card with decorative circles. |
| **Gnomish Workshop** | Toy. | 10 | 920 wide; clashes with the game and the site; footer drawn over the Quick settings card [seen]; a sun mascot with a tip; huge empty blue and yellow cards. |

Common to all six: only **Home** has a real layout (BACKLOG 0b.1); every other tab is the Classic page pasted onto the
theme's plate. They are six wallpapers for one screen, each paid for on every future window.

### 3.3 Icons and art
- Nav icons in themes repeat (star for both Talents and Training, shield for both Gear and Setup).
- The logo is a yellow wind-up-key shape that matches nothing in either palette.
- The talent board's use of the game's talent atlases and tree paintings is the most "real" visual in the addon.
- The site's 27 spec paintings and 27 sigils, the strongest identity asset you own, appear nowhere.

### 3.4 Identity score
Classic **2/10**, Azeroth **6/10**, the rest **1 to 4/10**.

---

## 4. Major weaknesses (ranked)

| # | Weakness | Evidence |
|---|---|---|
| W1 | **Talents page is taller than the window.** Page 630 high starting at y = 54 ends at 684; the window is 664. The action row straddles the bottom border in Classic. Themes hide it by adding 40px. | [seen] [code] |
| W2 | **Home answers no question.** Settings take half of it, useful data is truncated, one block is dead, one is blank. | [seen] |
| W3 | **One button style for everything**, including tabs and delete. | [seen] |
| W4 | **No layout system.** Four page sizes, absolute coordinates, seven Home layout functions, 2053 lines of theme drawing code. | [code] |
| W5 | **Too big and not combat aware.** | [code] |
| W6 | **Themes consume the budget.** Six skins, six Home layouts, about 6.6 MB of art, 13 font files; other tabs unfinished in all of them. | [seen] [code] |
| W7 | **HUD is undesigned and mis-defaulted** (owner's coordinates, defaults on, sound on). | [code] |
| W8 | **Tweaks information architecture**: wrong names, clipping, one thin column. The Tweaks scroll frame is 660 wide on a page placed at x = 215, so its scroll bar should hang outside the 820 window (verify in game). | [seen] [code] |
| W9 | **Addon weighs 39 MB**, of which seven 1024 x 1024 uncompressed arrow sheets are 28 MB. | [code] |
| W10 | **Settings scattered** across five places. | [seen] |
| W11 | Setup tab is a dead end for most classes. | [seen] |
| W12 | "Couldn't read your talents yet" in red above a fully spent board reads as a failure; it needs an automatic retry and a neutral tone. | [seen] |

## 5. Major strengths (do not break these)

1. **Real features with real value**: learn-this-build with verification, build in Wowhead order, trainer list with costs,
   bundled macros by spec, general-settings copy for alts, flight timer, waypoint arrow.
2. **The Macro Book** copies the spellbook: drag to bar, gold check for "on your bars", "?" for not learned. No manual needed.
3. **Safety engineering is excellent**: hooks only, combat refusal, secret-value guards, confirmation before irreversible
   actions, no shared dropdown globals.
4. **A theme token layer already exists** (`Theme.lua`, `Paint*` roles, own font objects) and a test forbids literal text
   colours in UI files. Codex can be built on it.
5. **Asset pipeline exists** (`slices_to_tga.py`, nine-slice and three-slice helpers in `Deco.lua`).
6. **31068 passing tests** that run the real `.toc`.
7. Preview/keep/revert is a good pattern; reuse it for HUD placement.

---

## 6. Theme strategy

### 6.1 Recommendation: Codex (default) and Classic. Cut everything else.

| Theme | Verdict | Reason |
|---|---|---|
| **Codex** (new) | Build, default | The in-game edition of the site. |
| **Classic** | Keep, as fallback | Zero custom art, always works, familiar. It must become a **skin of the same layout**, not a separate design. |
| **Azeroth Reforged** | **Absorb into Codex, then delete** | Reuse its machinery (nine-slice, image buttons, slider art, fonts). Replace its art and layout. Keeping both means two near-identical gold-and-stone themes. |
| **Scribe's Tome** | Cut | Needs its own light palette, 1100px, its own nav. Every new window designed twice for a minority look. The site allows parchment only in short inserts. |
| **Ember & Iron** | Cut | Off identity, own tile nav and work-order Home. |
| **Frost & Void** | Cut | Off identity (pills, glass, orbs), contrast problems, unfinished mockup features. |
| **Obsidian Night** | Cut | The opposite of the site. Unreadable buttons. |
| **Gnomish Workshop** | Cut | Off identity, largest layout deviation, overlap bugs. |

If you want to keep one for fun: keep none. Nostalgia lives in git. Tag the last commit with all themes
(`archive/themes`) and move code, art and sources to `archive/themes/`, the way Mr.BiZ was parked.

What cutting buys: about 6.6 MB of art, 11 font files, `DecoBook.lua`, `DecoToy.lua`, most of `Deco.lua`, six `place*`
functions in `Home.lua`, the gallery (`ThemePicker.lua`) and its thumbnails.

### 6.2 The one architecture rule
**A skin changes textures, fonts and colours. It never changes positions, sizes or which widgets exist.** One layout, two
skins. Any request for a per-skin layout is refused. A look switcher is then a two-option segment in Settings; delete the
gallery.

### 6.3 Migration
`Library.lua` has been writing `settings.theme = "classic"` into every saved file, so a deliberate Classic choice cannot
be told apart from the default.
- Add `settings.themeRev` (additive key). If it is missing: set `theme = "codex"`, set `themeRev = 2`, print one line:
  "Road to Forever has a new look. Prefer the old one? Settings > Look > Classic."
- Any unknown or removed key (`azeroth`, `obsidian`, `forge`, `arcane`, `scribe`, `gnomish`) becomes `codex`.
- Add a test with a frozen old `R2FDB` for both cases (this also starts BACKLOG 5b.6).

---

## 7. Window by window redesign

### 7.1 Shell
- **680 x 560**, down from 820 x 664. Sidebar becomes a **top tab strip**: it frees 150px of width.
- Five tabs: **Home, Talents, Training, Macros, Tweaks**, plus a **cog** (Settings) and close at the right.
- Title bar 34px: sigil of the current spec, title in Cinzel, drag area. **Remove** Size, Opacity and Reload UI (to Settings).
- One content rectangle for every page: 656 x 480, 12px margin, 8px grid. Delete `PAGE_W/H`, per-page `PAGE` sizes and
  `SetPageSize`.
- At open, clamp the effective scale so the window never exceeds 85% of `UIParent` height. Set clamped-to-screen.
- Combat: setting "Close the window when a fight starts" (**on** by default). Hiding our own non-secure frame in combat
  is allowed. Optional "reopen afterwards". If kept open: drop background alpha to 0.6 and show a thin blood-red band
  "In combat: changes are paused" in one fixed place under the tabs, on every page.
- Migrate the saved window position by clearing it once (the size changes).

### 7.2 Home
See section 10.

### 7.3 Talents
```
[crests x9, one row]                        [Legacy +5: checkbox]
[ link field.......................][Load][Copy link]
 hint line (12px) / status line (one slot, never two)
┌ Discipline 33 ──┐┌ Holy 18 ───────┐┌ Shadow 0 ──────┐
│ spec art + tree ││ spec art + tree││ spec art + tree│
└─────────────────┘└────────────────┘└────────────────┘
 LEDGER  33 / 18 / 0   51 spent  0 left  level 60    [<] point 51/51 [>]
 [Loadouts ▾] [Recommended ▾] [Share ▾]      [Reset]   [ LEARN THIS BUILD ]
```
- Merge "Save loadout" into the Loadouts menu ("Save current..."). Six buttons become five, in two weight classes.
- **Learn this build** is the only primary button. Reset is danger, small, separated from Learn.
- When Learn is disabled, write the reason next to it, not only in a tooltip.
- Dominant tree gets the relic frame and spec hue; others get hairline frames and 70% art brightness.
- Cells 34px with 42/44 steps stay (they are right); add the bronze slot frame, gold for partial, fel-green rank for maxed.
- Talent read failure: retry on `TRAIT_CONFIG_UPDATED` and after 1 second; show dim "Reading your talents..." and only
  turn red after the retry fails.
- Stepper text on one line.

### 7.4 Training
- Header plate: "14 spells to train now · 2g 9s 78c · you have 3g 12s" with the affordability in fel or blood.
- Single list with columns (icon, name, rank dim, cost right-aligned in coin icons). Two columns are fine but right-align cost.
- Sticky section headers; "Later" collapsed by default.
- Per-row "hide" (talent-only or unwanted spells), saved per character.
- Keep the scroll position across refreshes (today `Refresh` jumps to the top). [code]
- "~" estimates get a tooltip explaining them.

### 7.5 Macros
- Class crests same component and position as Talents.
- Spec sections as **tabs across the top** of the list (General, Discipline, Holy, Shadow) with names, replacing the
  unlabeled icons floating on the right edge.
- 3 columns x 6 rows (18 per page). "Learn later" entries sort last and show the real spell icon desaturated instead of
  a question mark where the client can name it.
- Footer on one line: slots used (as two thin meters) · [Tidy up] [Options] · page arrows.
- Move the "You also have macros for Druid (56)..." paragraph into the class crest tooltips.
- Page turns with the mouse wheel.

### 7.6 Tweaks
- **Left rail of text categories** inside the page (not buttons): Quests, Vendors and mail, Chat and screen, Bags,
  Action bars, Alerts, Reminders (was "Class icons"), Arrow, Game (the six Quick settings from Home).
- Right side: rows of 480px. Checkbox, label, one line of hint at full width. Rows with options get a chevron that
  unfolds sliders under them. Nothing is visible for a feature that is off.
- Rail shows an "on" count per category ("Quests 3").
- "Reset page" becomes a small danger text button in the page header, with a confirm.
- Reminders page: one list, each row = icon preview, checkbox, status ("on screen", "off"), unfold for size and
  threshold. One **"Move reminders"** button replaces every "Lock ... position" switch (7.8).
- Group buffs: a 9-column crest grid with buff icons as toggles, replacing fold-out text lists.
- Hide categories and rows that cannot apply to the class.

### 7.7 Settings (cog), and what happens to Setup
- Sections: **Look** (Codex / Classic, size 70 to 130%, background opacity, close in combat, sounds), **Minimap**,
  **Alts** (save / apply general settings), **Class setup** (shown only when `Setup.ForClass()` exists), **Macros**
  (slot target, import, remove all), **Maintenance** (reload UI, export professions, version, site address).
- The Setup tab disappears. `/r2f setup` keeps working.

### 7.8 On-screen HUD
- One **Codex HUD slot**: 40px icon, 2px frame, state colour: blood = missing now, amber = running out, gold = proc
  ready. Count or time bottom right with outline.
- **HUD edit mode** (`/r2f move`, button in Tweaks > Reminders): every enabled piece shows with its name, drag them, snap
  to an 8px grid, "Done" locks all, "Reset positions" restores defaults. Reuse the Keep / Revert pattern. Edit mode ends
  by itself when combat starts.
- New-install defaults: a centred row below the character (about y = -140), stacked procs above centre. **Never move an
  existing user's saved positions.**
- All reminders **off on new installs** except none; all sounds off. Existing saved values are kept.
- Reminders have no backdrop panels, no ornament, no animation beyond one pulse on appearing.
- Flight timer and combat banner: Cinzel text, 2px outline, thin dark plate behind the flight timer.

### 7.9 Waypoint arrow
- Keep **two** looks: Gilded (default) and Flat. Cut the other six sheets (about 24 MB back).
- Distance 14px bold with outline; place name 12px vellum with outline; a soft 25% dark ellipse behind both.
- Show "right-click to clear" for the first three waypoints, then only in the tooltip.
- Size becomes a 3-step segment with a live preview in Tweaks > Arrow.

### 7.10 The parked Mr.BiZ parts
Already removed. Finish the job (0.3). Add nothing in its place on Home. Do not restore anything from `archive/`.

### 7.11 The countdown
Delete: `Home.LAUNCH_AT`, `CountdownParts`, `UpdateCountdown`, `CountdownText`, the three cards, "Forever launches in",
"Forever is live", the per-second `OnUpdate`, `HOME_COUNTDOWN_*` strings and their tests. A countdown that ended has no
second job. Replace it with nothing; the character plate (section 10) takes the space.

### 7.12 Minimap button, menus, game-window pieces
- Minimap: keep the standard ring (collector addons depend on it); replace only the logo with a bronze sigil. Optional
  small gold dot when training or talent points are waiting. Tooltip lists the same two "next" lines as Home.
- Menus: keep `MenuUtil`. Do not skin it.
- Pieces on Blizzard windows (bag count, sort, copy chat, mail, quest boxes, reward price, action bar tint): **stay
  Blizzard-looking**. Skinning them breaks the illusion in other people's UI and raises taint risk.

---

## 8. Codex design bible

### 8.1 Concept
Stone holds the book, the book holds the page. In game: a **small bound field journal**. Rich at the edges, quiet in the
middle. If an ornament competes with an icon or a number, remove the ornament.

### 8.2 Palette (from `theme.css`, as Lua 0 to 1)

| Token | Hex | Lua | Use |
|---|---|---|---|
| abyss | #07080B | .027 .031 .043 | outer shadow, scrims |
| stone900 | #0F0E0D | .059 .055 .051 | inputs, recesses |
| stone800 | #181614 | .094 .086 .078 | window body |
| stone700 | #23201C | .137 .125 .110 | panels |
| stone600 | #302B25 | .188 .169 .145 | hover, raised |
| leather800 | #2A1A12 | .165 .102 .071 | title bar, tab strip |
| leather600 | #4A2C1C | .290 .173 .110 | header bands |
| bronze700 | #5C4527 | .361 .271 .153 | hairlines |
| bronze500 | #8C6A3C | .549 .416 .235 | frames |
| gold400 | #C9A45C | .788 .643 .361 | accent |
| gold300 | #E8C77A | .910 .780 .478 | headings, hover |
| goldQuest | #FFD100 | 1 .820 0 | window title only |
| slotEdge | #524A3F | .322 .290 .247 | empty slots |
| vellum | #E9DFC7 | .914 .875 .780 | body text |
| vellumDim | #A89C83 | .659 .612 .514 | secondary |
| inkFaint | #8A806D | .541 .502 .427 | disabled |
| rubric | #B5653B | .710 .396 .231 | small section labels |
| arcane | #7FB2FF | .498 .698 1 | focus, links |
| fel | #7CDB5A | .486 .859 .353 | success, maxed |
| warn | #E8A33D | .910 .639 .239 | running out |
| blood | #C2413A | .761 .255 .227 | missing, danger text |
| primary | #6B4E2A to #3E2C17 | | primary button gradient |
| danger | #6E2620 to #3C130F | | danger button gradient |

Rules: item quality and class colours are the game's and are never re-tinted. `goldQuest` appears once per screen. All
values live in `Theme.lua` as roles; UI files name roles only.

### 8.3 Fonts

| Role | Face | Size | Notes |
|---|---|---|---|
| Window title | **Cinzel SemiBold** | 17 | bundle a static instance; the variable file renders its default weight |
| Section heading | **Marcellus SC Regular** (new, OFL) | 14 | gold300 |
| Rubric label | Marcellus SC | 12 | rubric |
| Body | **Alegreya Sans Regular** | 13 | vellum |
| Emphasis, buttons | **Alegreya Sans Bold** (new) | 13 | buttons use Marcellus SC 13 if width allows |
| Hint | Alegreya Sans | 12 | vellumDim; **12 is the floor** |
| HUD numbers | Alegreya Sans Bold | 14 to 24 | always outlined |

Ship four files plus OFL texts; delete the other eleven. Do not bundle Cinzel Decorative (unreadable small, one use).
Keep the existing fallback: a refused file puts the game font back. Player names and other free text from the game use
game fonts (the bundled faces do not cover every script). New font and texture files need a full client restart, so say
so in the testing note.

### 8.4 Frame tiers (three, never four)
1. **Hairline**: 1px bronze700. Rows, dividers.
2. **Panel**: nine-slice, 8px corners with a small corner ornament, 1px bronze plus inner gold line at low alpha.
3. **Relic**: nine-slice, 16px corners, double line, centre top gem. **One per screen**: the window frame is a panel, the
   relic goes to the one focus object (dominant tree, "next step" card).

Square corners. No rounded rectangles, no pills. 1px lines use `PixelUtil` when present.

### 8.5 Textures
Format: TGA, uncompressed, power-of-two on both sides, 32-bit with alpha (24-bit for opaque art; verify in game).
Source PNGs in `addon/art/sources/codex/`, converted by `slices_to_tga.py`.

| File | Size | Content |
|---|---|---|
| `codex_stone` | 256 x 256 | tiling stone noise, very low contrast |
| `codex_leather` | 256 x 64 | tiling title and tab band |
| `codex_frame_panel` | 64 x 64 | nine-slice source |
| `codex_frame_relic` | 128 x 128 | nine-slice source |
| `codex_btn_{primary,secondary,danger}` | 128 x 32 | three-slice, 16px caps |
| `codex_btn_{...}_hover` | 128 x 32 | pressed = 1px offset plus darken, disabled = desaturate: no extra files |
| `codex_tab_{on,off}` | 128 x 32 | book-edge tab |
| `codex_check_{off,on}` | 32 x 32 | framed square, gold rune tick |
| `codex_input` | 128 x 32 | recessed plate, three-slice |
| `codex_slot` | 64 x 64 | icon frame, tinted for states |
| `codex_glow` | 64 x 64 | additive ring |
| `codex_divider` | 256 x 16 | filigree with centre diamond |
| `codex_slider_{track,knob}` | 128 x 16, 32 x 32 | |
| `codex_sigils` | 512 x 256 | 8 x 4 atlas of 64px white sigils, rasterised from `specs.css`, tinted in game |
| `art/<class>-<spec>` | 256 x 512 | the site's 27 paintings (680 x 1020 source), cropped, edges faded to stone |
| `codex_logo64`, `codex_logo128` | 64, 128 | bronze sigil |

Size budget: whole addon **under 15 MB** unpacked. The 27 paintings at 256 x 512 are roughly 10 MB (24-bit); cutting the
six themes and six arrow sheets frees about 30 MB. Load only the shown class's art (set the texture on demand).

### 8.6 Buttons: four visibly different things

| Type | Look | Use | Never |
|---|---|---|---|
| **Primary** | bronze gradient fill, 1px gold400 border, gold300 label, 26 high | the one main action: Learn this build, Keep, Import, Train list | two on one screen |
| **Secondary** | transparent stone, bronze500 border, vellum label, 22 high | everything else | |
| **Danger** | oxblood gradient, bronze border, vellum label | Reset, Remove all, Delete | next to Primary without 16px gap |
| **Tab** | **not a button**: text on the leather band; active = raised stone tab joined to the page, gold300 text, small diamond under it; inactive = vellumDim, recessed | navigation, sub-sections | red, filled, boxed |

Also: **segment** (2 to 4 choices: joined secondary buttons, chosen one filled primary-dark with a gold underline) and
**icon button** (24 or 32px slot frame). Classic skin maps primary and danger to the stock red button, secondary to a
tinted-grey stock button, and tabs to plain text with the gold bar.

Implement our own `UI.Button(parent, kind, text)`; stop tinting `UIPanelButtonTemplate`.

### 8.7 Toggles, inputs, sliders
- Toggle: 18px framed square with gold rune tick; whole row clickable; disabled = 45% alpha **plus reason in the row**.
  Classic skin keeps the green switch.
- Input: recessed plate, bronze700 border; focus = arcane border; placeholder inkFaint. 22 high.
- Slider: thin recessed track, bronze diamond knob, value at the right of the label. No tick marks.

### 8.8 Tooltips
Use `GameTooltip` exactly as the game draws it. The site imitates the game's tooltip; in game you have the real one. Do
not reskin it: it is shared with every addon. Rules: title white, body gold, red for "why you can't", green for hints,
at most 6 lines, every disabled control explains itself.

### 8.9 Icons
Spell and item icons: game icons, cropped 0.07 to 0.93, inside `codex_slot`. Our own symbols: only the spec sigils and
the logo, one line weight. No duplicate symbol for two destinations. No emoji-like art.

### 8.10 States

| State | Treatment |
|---|---|
| Hover | light, not movement: border to gold300, fill one stone step up, additive glow at 25% |
| Pressed | content 1px down, darker |
| Selected | filled and marked (never text colour alone) |
| Disabled | desaturated, inkFaint |
| Focus | arcane border |
| Locked talent | desaturated, 50% |
| Available / partial / maxed | faint gold / gold frame with rank plaque / fel rank text |

### 8.11 Animation
Our own `AnimationGroup`s only (not `UIFrameFadeIn`). Window open 150ms fade; page change 120ms fade; spec art crossfade
350ms; point added: 250ms ring pulse; HUD reminder: one 400ms pulse on appearing, then still. No loops, no particles, no
animation in combat apart from the HUD pulse. A "Reduce motion" setting disables all of it.

### 8.12 Sound (opt-in)
One "Interface sounds" checkbox, **off** on new installs: page turn on tab change, tick on talent point, chime on maxed
talent. Use `SOUNDKIT` ids first; custom .ogg only if nothing fits. Warning sounds are per reminder, each off on new
installs. Never more than one sound per second.

### 8.13 Scale and readability
- Design at UI scale 1.0; check 0.64 and 150% window size.
- Window slider 70 to 130%, applied on release, lives in Settings (so it no longer moves under the cursor when the
  setting row is not rescaled; keep the release-to-apply logic).
- Opacity changes the background only; floor 0.7.
- Text over art needs a scrim of at least 60%. Nothing under 12px. Never colour as the only signal.
- Class colours as text only on dark stone; Priest white and Rogue yellow are accents, not body text.

---

## 9. Classes and specs

| Where | Influence | Not |
|---|---|---|
| Title bar | your spec sigil, tinted with spec hue | animated emblems |
| Tab underline, character plate edge, scroll thumb | class colour (`RAID_CLASS_COLORS`) | frame metal per class (nine texture sets: no) |
| Talent trees | spec painting behind each tree, spec hue rim on the dominant one | full-window art behind other pages |
| Home character plate | dominant spec painting, faded, 60% scrim | |
| Macros section tabs | spec sigil beside the name | |
| HUD | **nothing**. Warning colours must mean the same for every class | class-tinted warnings |
| Particles, per-class textures, quotes | **no** | |

Dominant spec = the tree with most points on your real talents (Home) or on the board (Talents); zero points = class
sigil, neutral stone. Hues come from `specs.css`; generate them into Lua with `build.py` so site and addon cannot drift.
Browsing another class on the board recolours the board only, never the shell.

---

## 10. Home redesign: "The Traveller's Page"

At a glance: **what should I do now?**

```
┌ [sigil] Road to Forever ───────────────────────────── [cog][x] ┐
│ Home   Talents   Training   Macros   Tweaks                     │
├─────────────────────────────────────────────────────────────────┤
│ ┌ CHARACTER PLATE (spec art, 96 high) ────────────────────────┐ │
│ │ [crest]  Priest · Discipline 33/18/0 · Level 20             │ │
│ │          XP meter ▓▓▓▓▓▓░░░░  rested                        │ │
│ └─────────────────────────────────────────────────────────────┘ │
│ ┌ TRAIN NOW (relic) ──────────────┐ ┌ NEXT TALENT ────────────┐ │
│ │ 14 spells            2g 9s 78c  │ │ [icon 40]               │ │
│ │ [i][i][i][i][i][i][i][i] +6     │ │ Improved Renew (2/3)    │ │
│ │ Next at level 22: [i][i][i][i]  │ │ at level 21             │ │
│ │ [ Open training ]               │ │ [ Open build ]          │ │
│ └─────────────────────────────────┘ └─────────────────────────┘ │
│ ┌ SHORTCUTS ──────────────────────────────────────────────────┐ │
│ │ [Macros: 24 on bars] [Waypoint: none] [Reminders: 4 on]     │ │
│ └─────────────────────────────────────────────────────────────┘ │
│ v0.92.0                                    update available line │
└─────────────────────────────────────────────────────────────────┘
```

Rules:
- No settings on Home. No sliders. No launch text. No profession export.
- Icons carry the information; each has its tooltip; no truncated sentences anywhere.
- The relic frame goes to whichever needs action: training if affordable spells wait, otherwise talent points, otherwise none.
- Empty states are instructions with a button:
  - no trainer data: "Visit your class trainer once and this fills in."
  - no followed build: "Pick a build to see your next point." [Recommended builds]
  - unspent points: "2 talent points waiting" in warn.
  - level 60, all trained: "Nothing waiting. Go play."
- Whole cards are clickable.
- First ever login: open Home once, with a three-line welcome in the plate and one chat line. Never again.

---

## 11. Order of redesign

| Order | What | Why |
|---|---|---|
| **First** | **Clear the ground**: fix W1, countdown, blank heading, leftovers, scroll bar; cut five themes and six arrow sheets | Every later step gets cheaper. Ship it by itself. |
| **Second** | **Codex foundation and shell**: tokens, fonts, textures, button/tab/toggle/input widgets, 680 x 560 with top tabs, migration from Azeroth and Classic | Changes every window at once. |
| **Third** | **Home and Settings** | The worst window, seen most. |
| **Fourth** | **Talents** with spec art and sigils | Biggest identity win. |
| **Fifth** | **Tweaks and the HUD** (edit mode, sane defaults, arrow) | What players live with in raids. |

Then Training, Macros, dialogs, motion and sound, release.

---

## 12. Claude Code handoff

Run **one phase per session**. The master prompt below is complete: paste it unchanged every time; it picks the next
unfinished phase from the progress file. After each phase, test in game, send new screenshots into
`addon/art/screenshots/`, then start the next session.

### 12.1 Master prompt

```
Read CLAUDE.md, addon/ARCHITECTURE.md, addon/HARDENING.md and the whole of
docs/reviews/2026-12-addon-visual.md. That review is the design bible for the addon
overhaul of Road to Forever (addon/RoadToForever/). Also read
docs/reviews/2026-12-addon-visual-progress.md if it exists, and look at the newest
screenshots in addon/art/screenshots/.

Pick the phase: the lowest numbered phase in section 12.2 of the review that the
progress file does not mark as done. If the progress file does not exist, create it and
start with phase 1. Do that phase only. If the previous phase is marked "waiting for
in-game test" and I have not told you the result in this session, ask me for it first.

Rules:
- Hooks only; never write into game-owned tables or frame fields; never skin
  GameTooltip, MenuUtil menus or Blizzard windows; no game-state writes in combat;
  keep the secret-value guards.
- Never hand-edit generated files (MacroData.lua, TalentData.lua, TrainingData.lua,
  Images.lua, macros.html). Change the source or generator, then run the build.
- All player-facing text in Locale.lua. All colours and fonts through Theme.lua roles;
  no literal colours in UI/*.lua.
- Two skins only, Codex and Classic. A skin changes textures, fonts and colours,
  never layout or which widgets exist.
- Saved data: additive keys only; a changed meaning needs a migration and a test.
  Never move a player's saved HUD positions.
- No Blizzard art shipped in the addon (referencing the game's own textures at run
  time is fine). Bundled fonts must be OFL, with their license file. Textures: TGA,
  power-of-two, sources under addon/art/sources/codex/.
- All code and comments in English. No personal data, character names or local paths
  in the repo.
- Do not bring anything back from archive/.

Before coding: list the files you will touch and your plan in 5 to 10 bullets, and name
anything in the review that you found to be wrong after reading the code.

Work: update and add tests for everything you change; do not delete a test unless the
feature it covers is removed in this phase. Run python build.py, then
python addon/tests/run_tests.py, python addon/tests/check_release_tree.py and
python addon/tests/run_luacheck.py (if luacheck cannot run locally, say so; CI runs it).
Everything must be green before committing.

After coding: add the phase's in-game checks to addon/dev/TESTING.md (open tests only),
saying when a full client restart is needed; update addon/RoadToForever/CHANGELOG.md
under Unreleased, the root CHANGELOG.md, BACKLOG.md and news.json; write the phase
result (done, deviations, open points, screenshots wanted) to
docs/reviews/2026-12-addon-visual-progress.md and mark it "waiting for in-game test".
Commit in logical steps and push to main. Do not tag a release or change the TOC
version unless I ask. Finish with a short summary and the list of screenshots you need.
```

### 12.2 Phases

| # | Phase | Scope | Done when |
|---|---|---|---|
| 1 | **Repair** | W1 Talents overflow; Tweaks scroll bar and clipping; empty "Next talent point" heading; countdown removal (7.11); leftovers (0.3); talent read retry (7.3). No restyle. | Nothing overflows in Classic; no launch text anywhere; tests green. |
| 2 | **Theme and weight cut** | Tag `archive/themes`; move the five cut themes (Scribe, Ember, Frost, Obsidian, Gnomish), their fonts, art, sources and layouts to `archive/themes/`; keep Azeroth as the temporary base; replace the gallery with a two-way choice; cut six arrow sheets (keep Gilded and Flat), map saved looks to Gilded. | Two looks; addon under 12 MB; saved removed keys load safely, with a test. |
| 3 | **Codex foundation** | 8.2 to 8.7, 8.9, 8.10: tokens, four fonts, textures and their generator, `UI.Button` kinds, tab, segment, checkbox, input, slider, three frame tiers; `azeroth` becomes `codex`; migration (6.3). Existing layouts, new widgets. | No stock red button in Codex; tabs, primary, secondary and danger are clearly different; Classic still complete. |
| 4 | **Shell** | 7.1: 680 x 560, top tabs, cog, one content rectangle, reflow all pages onto it, scale clamp, close-in-combat. | Every page fits at UI scale 1.0; no per-skin layout code left. |
| 5 | **Home and Settings** | Section 10 and 7.7; Setup folded into Settings; Quick settings to Tweaks > Game; first-login welcome; minimap tooltip lines. | No settings on Home; no truncated text; all empty states have a sentence and a button. |
| 6 | **Talents and class identity** | 7.3, section 9: spec art pipeline, sigil atlas, hues generated by `build.py`, ledger, button regroup. | The dominant tree visibly changes with the points; all 27 specs have art and sigil; size budget met. |
| 7 | **Tweaks** | 7.6, 7.9: category rail, full-width rows, unfolding options, group buff grid, arrow preview. | No page clips; each feature is found under a plain name. |
| 8 | **HUD** | 7.8: one slot style, edit mode, new-install defaults (positions, everything off, sounds off), banner, flight timer, arrow text. | A fresh profile has no stacked or off-screen pieces; one button moves everything; existing positions untouched (test). |
| 9 | **Training, Macros, dialogs** | 7.4, 7.5; Import, confirm, prompt and copy windows in Codex. | Every window of ours uses Codex widgets. |
| 10 | **Polish and release prep** | 8.11, 8.12, 7.12 logo and minimap, readability pass at 0.64 / 1.0 / 150%, README and addon page text, final screenshots. | Progress file lists nothing open; owner confirms in game. |

### 12.3 Needs in-game verification (do not assume)
- 24-bit TGA and the 256 x 512 art load cleanly on client 16001.
- A static Cinzel instance and Marcellus SC load; fallback works when a file is refused.
- `PixelUtil` and texture gradients on this client.
- Tweaks scroll bar position (W8) and default HUD clamping at UI scale 1.0 (2.1).
- Closing the window on `PLAYER_REGEN_DISABLED` raises no taint or blocked-action message.
