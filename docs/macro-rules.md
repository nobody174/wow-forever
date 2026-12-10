# Macro rules and data.py structure

The project's macro decisions. Generic WoW macro syntax lives in the WoW library (02-macros). Moved out of CLAUDE.md 2026-10-16.

## Macro style rules (strict)
- **No modifier keys (owner, 2026-12-10).** One macro per spell: no Shift/Ctrl/Alt choices. Only exceptions: Warrior stance swapping and Druid form swapping (`KEEP` in `tools/nomod.py`). Write new macros without `[mod]`. Older macros that still have modifiers are split at build time by `macro_merge._unmod` (with `tools/nomod.py`): one macro per key state, a Shift-for-mouseover becomes one mouseover-first macro, and a split that repeats a macro the class already has is left out. New macros get the old `short` id plus S/C/A. Macro icons for spells no guide lists live in `tools/macro-icons.json` (icon names from Wowhead Forever's tooltips).
- Short, one-liners whenever possible. No bloated conditions.
- DPS, Priest only (needs target-of-target): `/cast [@targettarget, harm, exists][harm] SPELL`
- DPS, every other class (Shaman/Paladin/Warlock/Hunter/Warrior/Rogue — no TT needed):
  `/cast [harm] SPELL`
- Mouseover-harm with target fallback (interrupts/CC you want to land on
  whatever's under your mouse without changing your actual target — e.g.
  Hammer of Justice): `/cast [@mouseover, harm, exists][harm] SPELL`
  (helper: `dpsMO()`, added 2026-10-02). Applied per-macro on request, not a
  blanket replacement for `dpsHarm()` — ask before converting another one.
- Heal/utility, with self fallback: `/cast [@mouseover, help, exists][help][@player] SPELL`
  — added 2026-10-02: with no mouseover and no friendly target, this used to do
  nothing; now it heals you instead. (First real in-game play session caught this.)
- Friend-or-foe spells (e.g. Dispel Magic), with self fallback:
  `/cast [@mouseover, exists][exists][@player] SPELL`
  — same self-fallback added, accepted deliberately even though it means a
  spell that removes a FRIENDLY buff on self-cast (Dispel Magic, Remove Curse)
  could strip your own buff if you have no target. User's call: consistency
  with heal()/buff() beats the edge case.
- Buffs: `/cast [@mouseover, help, exists][help][@player] SPELL`
- Spam-safe channels (Warlock): `/cast [@targettarget, harm, exists, nochanneling][harm, nochanneling] SPELL`
  — chan() keeps TT; only the dps() helper was split by class, chan()/stance() were not.
- Warlock (owner's tested macros, 2026-10-13): mouseover enemy, then your own enemy target, then your friendly
  target's enemy target, never a corpse: `/cast [@mouseover, harm, nodead][harm, nodead][@targettarget, harm, nodead] SPELL`
  (constants `WL_MO`, `WL_TGT` in data.py). Used by Corruption, Bane of Agony (the Forever name; Curse of Agony in
  Classic) and Pet attack mouseover. Shadow Bolt uses `WL_TGT` (no mouseover). These replace the plain `[harm]` rule
  for these Warlock spells only; the pet attack has no #showtooltip, icon `Ability_GhoulFrenzy` (Blizzard's own
  pet-bar Attack icon, `PET_ATTACK_TEXTURE`).
- Focus: `/cast [@focus, harm, exists][harm] SPELL`
- Wand (must stay exactly two lines, never use !Shoot):
  ```
  /cast [@targettarget, harm, exists, nochanneling:Shoot] Shoot
  /cast [harm, nochanneling:Shoot] Shoot
  ```
- Melee: `/startattack [@targettarget, harm, exists][harm]`
- Hunter Auto Shot is the one exception that uses `!Auto Shot`.
- No ranks in spell names (highest rank casts automatically).
- All code and comments in English.

## Structure in data.py
Each class ends up as "General" (all specs) plus one section per spec, in talent tree order. `CLASSES` is written by hand
(it may still say "Shared", "Tank", "DPS", "Healer"); `macro_merge.py`, called at the bottom of data.py, renames and sorts
those and adds the community macros from `<CLASS>_PAGE_MACROS` that don't repeat one of ours. A page macro tuple is
(spec tab, group, name, short line, why, warning, code, source keys, spell icons, short): the last one is the addon id,
so never change it. A new spec-only macro in a wider section goes into `MOVE` in macro_merge.py.
Melee strikes use the melee() helper (`/startattack [harm]` + `/cast [harm]`);
stance(..., attack=True) adds the same /startattack line. Never add /startattack
to fears or other breakable CC (Intimidating Shout, Repentance). Macro types:
Damage / offensive, Mouseover healing / utility, Cleanse / dispel, Wand / auto-attack,
Buffs, Panic / defensive, Targeting helpers, Class QoL, Focus, Misc / UI.
The universal Smart target, Assist mouseover, Clear dead target and Focus group were removed 2026-11-21 (unused); class macros with `foc()` stay. Misc / UI lives only in the UNIVERSAL block (camera/UI console commands, target
marking, gear-swap macros — not spell-specific, so not part of any class section).
Classes: Priest, Shaman, Paladin, Warlock, Hunter, Warrior, Rogue, Mage, Druid (added 2026-10-14).
Druid: spec sections Shared / Balance / Feral (Bear + Cat) / Restoration. Forever macros stop after the first GCD
action, so a form swap and its ability are ONE /cast with conditions: bear() / bear_self() use `[noform:1] Bear Form; ...`,
cat() / cat_self() use `[noform:3] Cat Form; ...` (3 = Cat's place on the form bar after Bear and Aquatic; 2 until Aquatic
Form is learned, level 16). Forever has no runes (those are Season of Discovery): Starsurge, Sunfire, Starfall, Lacerate are Forever's own spells (all macros confirmed good by the owner 2026-12-08; no "Test in beta" labels); spells that exist only as Season of Discovery leftovers (Skull Bash, Survival Instincts, Lifebloom, Nourish) have no macro.
Use helpers: dps() (Priest only — target-of-target-aware), dpsHarm() (every other
class — plain [harm] targeting, no TT), heal(), util(), buff(), chan(), foc(),
plain(), me(), stance(), melee(), bear(), bear_self(), cat(), cat_self(). Every helper prepends #showtooltip; hand-written
multi-line /cast or /castsequence macros must add #showtooltip as their own
first line. Pure utility commands (/console, /targetmarker, /target, /focus,
/petattack, /use item) do not get #showtooltip.
