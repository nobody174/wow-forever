# Road to Forever

A companion addon for **WoW Forever** (Classic+). It works together with the free
[Road to Forever website](https://nobody174.github.io/wow-forever/): copy your macros and
talent builds from the site into the game, and send your talents and professions back to the
site.

Made by nobody174. All Rights Reserved (see `LICENSE`).

## What it does

Open it with `/r2f` (or the minimap button). It has these pages:

- **Home**: your character (class, spec, level, experience), what to train now, your next talent point and
  shortcuts to the other pages. Everything you can change sits behind the cog at the top of the window (Settings, see
  Looks below).
- **Settings** (the cog): the look, window size and opacity, interface sounds (off on a new install) and Reduce motion, what happens in a fight, the minimap button, which macro slots to use, and the class setup
  and general settings for your alts.
- **Builds & talents**: a talent calculator for every class. Click freely without spending
  anything, pick any class by its icon (try your friend's Warrior while you play a Priest),
  save the build, share it with teammates who also have the addon, start from our
  recommended Tank / DPS / Healer builds, and, only on your own class after a trainer reset,
  learn it one point at a time. A confirmation comes first, and it never learns in combat.
- **Training**: every spell your class trainer teaches, up to level 60, in one list: icon, name and rank, the level
  it needs and its cost, with a plate at the top for what you can train now against the money you have. "Later" is
  folded until you open it. It is filled from a list that ships with the addon, so it works before your first trainer
  visit (prices marked ~ are estimates until you visit the trainer). Hover for the game's own spell tooltip. A spell you do not
  want can be hidden (the small x); it then leaves Home and the minimap line too, and "Show hidden" brings it back.
- **BiZMe!** (needs the ForeverMyBIS addon): for your character and spec, the easiest upgrade per slot right now,
  from ForeverMyBIS's lists: an item in your bags, a quest on your route, a dungeon, or a cheap auction house item
  (under a gold cap and a share of the gold you carry, both sliders). Each row shows how to get it, FMB's best for the
  slot, and a Pin button for the waypoint arrow. Raid and reputation gear are left out. `/r2f bizme`.
- **Macros**: every macro on the site, built into the addon: the class buttons on top, a tab per section (Universal,
  General, your specs), 18 macros a page, and a footer with the slot meters and the page arrows (the mouse wheel turns
  pages too). Drag
  one to your bars to create the real game macro. New addon versions update the macros the
  addon made, but never one you edited yourself. The Options button holds which slots new
  macros use, Import (for a custom pick from the site) and Remove all.
- **Tweaks**: small optional helpers, grouped by a list of categories (Quests, Vendors and mail,
  Chat and screen, Bags, Action bars, Alerts, Reminders, Arrow, Game), all **off until you tick them**:
  auto-repair, sell grey items, quest auto-accept and turn-in, fast looting, free bag slots,
  movable bags, a copy-chat box, a flight timer (counts down known flights; ships with times for many routes and learns the rest), an "ability ready" alert, and on-screen icons and reminders
  (Warrior stance, Hunter ammo, pet, Hunter aspect, gear repair, rested XP, missing tracking, missing group
  buffs, Walk on Air, Seal and Slice and Dice timers, food, a combat banner; the Reminders page has one **Move
  reminders** button, also `/r2f move`), and on the
  action bars a red veil when a spell is out of range or you lack the mana, rage or energy,
  and big cooldown numbers.

### Looks

Two looks for the window: Codex (the default: dark stone, leather and bronze) and Classic (the game's own style), chosen on the settings page behind the cog at the top of
the window, together with the window's size and opacity, Reload UI, and what happens in a fight (by default the window
closes when combat starts; it can open again afterwards, or stay open with a note that changes are paused). The waypoint arrow has two looks too: Gilded and Flat (Tweaks > Waypoint arrow).

It also keeps spell ranks right in the macros it makes: on WoW Forever a plain spell name can
resolve to a rank you haven't learned, so the addon writes in the highest rank you know.

## Install

Unzip into the `Interface/AddOns/` folder of your WoW Forever installation so you get
`Interface/AddOns/RoadToForever/RoadToForever.toc`, then restart the game (or `/reload`).
The addon is for WoW Forever only (the game folder is `_forever_`; English client). It loads no other addons and contacts no servers:
everything moves between the site and the game by copy and paste.

It sends nothing about you to anyone.

## Getting started

1. On the site, tick macros in **Export macros** and copy the import string. In game, type
   `/r2f import` and paste it.
2. For talents: open the **Builds & talents** tab and click a build together (or paste a link
   from the site's calculator and press **Load**). **Loadouts > Save current**, **Share** it, or **Learn
   this build** (your own class, after a trainer reset).
3. `/r2f copybuild` copies your current talents as a link for the site.
4. Open each profession window once, then `/r2f profs` copies your recipes for the site's
   Professions page.

## Commands

| Command | What it does |
| --- | --- |
| `/r2f` | open or close the window (`/r2f open` only opens it) |
| `/bizway <x> <y> [label]`, `/r2f way`, `/r2f clear` | point the arrow at a spot; clear it (`/bizway size large` resizes) |
| `/r2f macros`, `/r2f talents` (`/r2ft`), `/r2f gameplay`, `/r2f settings` | open that tab (`gameplay` = Tweaks, `settings` = the settings page behind the cog) |
| `/r2f import` | paste a macro import string from the site |
| `/r2f copybuild` | your talents as a link for the site |
| `/r2f profs` | your professions for the site |
| `/r2f copychat [window]` | a box with chat text you can select and copy |
| `/r2f stance`, `/r2f ammo`, `/r2f repair`, `/r2f pet`, `/r2f aspect`, `/r2f rested` | show or hide that icon (add `lock` to lock it, except rested) |
| `/r2f reminders` | the reminders settings |
| `/r2f move` | drag every on-screen reminder into place (Done, Revert, Reset positions) |
| `/r2f minimap` | show or hide the minimap button |
| `/r2f debug` | troubleshooting tools; paste what they print into a report |
| `/r2f help` | this list in game |

## What it changes in your game

Most of the addon creates its own frames and reads game data. It writes to the game only in
these ways, each one something a player would do by hand:

- **Setup**: Setup Hunter / Setup Druid for this character (and Undo last setup), and Save / Apply my general settings
  for all characters (see below).
- **Macros** you drag out of the book are created as real game macros.
- **Tweaks > Game** and some other Tweaks change game settings (camera zoom, guild names,
  PvP titles, the 24-hour clock, weather) the same way the game's own options do.
- It can move the bag windows (Tweaks > Bags) and filter the red error text in the middle of
  the screen (Tweaks > Chat & screen).
- **Setup Hunter / Setup Druid** (the settings page behind the cog, the minimap menu until it has run, or `/r2f setup <class>`, only when you press it and confirm) is
  the one feature that changes a lot at once: it can switch action bars on, turn on auto loot, put our macros,
  your spells and the Hearthstone on empty action buttons, **set key bindings for that character** (it turns on
  Character Specific Key Bindings first), set raid frame options and switch to an Edit Mode layout you named
  for it. A button that already holds something is left alone, it never runs in combat, and **Undo last setup**
  on the settings page puts the buttons back (kept per character). It lists every step before it asks.
- **General settings** (settings page, Alts: Save my general settings / Apply my general settings) store and re-apply
  your own chat window and game options between characters, the same way you would set them by hand.

Anything that writes waits until you are out of combat. Learning talents is the one action
that can't be undone, so it always asks first.

## Problems and feedback

If something goes wrong, `/r2f debug` lists troubleshooting tools; paste what they print into
your report. `/r2f copychat` is handy for copying Lua errors out of chat.

- Report a bug or send an idea: [Discord](https://discord.gg/Yh2sTMZksq) or
  [GitHub issues](https://github.com/nobody174/wow-forever/issues)
- Website: https://nobody174.github.io/wow-forever/

## Credits

Many macros are community macros from [ForeverDB](https://foreverdb.net/),
[60.tools](https://www.60.tools/) and [foreverwow](https://foreverwow.com/).

BiZMe! reads [ForeverMyBIS](https://www.curseforge.com/wow/addons/forevermybis-fmb) by Emerge
([forevermybis.com](https://forevermybis.com), MIT) from your installed copy; FMB compiles its sources from AllTheThings,
Efficient Games, Drop Tables, the Warcraft Wiki and wowsims. Auction house prices: [AHledger](https://ahledger.com).

The Codex look uses three free font families bundled with the addon under the SIL Open Font License (licence files in
`media/fonts`): Cinzel, Marcellus SC and Alegreya Sans. Its textures are drawn by our own script (`addon/art/make_codex.py`).
