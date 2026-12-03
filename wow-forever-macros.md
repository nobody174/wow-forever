# WoW Forever Macro Cheatsheet (nobody174 style)

Copy/paste macros for Priest, Shaman, Paladin, Warlock, Hunter and Warrior. Each class has a **Shared** section (every spec uses it) plus spec-only extras.

## Patterns

**Damage (Priest — target-of-target aware)**
```
#showtooltip SPELL
/cast [@targettarget, harm, exists][harm] SPELL
```

**Damage (every other class)**
```
#showtooltip SPELL
/cast [harm] SPELL
```

**Mouseover heal / utility (adds self fallback)**
```
#showtooltip SPELL
/cast [@mouseover, help, exists][help][@player] SPELL
```

**Friend-or-foe, e.g. Dispel Magic (adds self fallback)**
```
#showtooltip SPELL
/cast [@mouseover, exists][exists][@player] SPELL
```

**Buffs (adds self fallback)**
```
#showtooltip SPELL
/cast [@mouseover, help, exists][help][@player] SPELL
```

**Spam-safe channel**
```
#showtooltip SPELL
/cast [@targettarget, harm, exists, nochanneling][harm, nochanneling] SPELL
```

**Wand**
```
#showtooltip Shoot
/cast [@targettarget, harm, exists, nochanneling:Shoot] Shoot
/cast [harm, nochanneling:Shoot] Shoot
```

## Notes

- Spells without a rank cast your highest rank automatically.
- Buff, heal/utility and friend-or-foe macros all add `[@player]` as a last fallback, so they hit you instead of doing nothing with no target. Delete it if you want the strict targeting-only style.
- Item macros (`/use ...`) need the item name edited to the rank you carry.
- WoW Forever changes some classes/systems; if a spell name is renamed or missing in beta, swap the name and keep the pattern.
- Macro limit is 255 characters; every macro here fits.

## Universal (all classes)

### Targeting helpers

**Grab TT (take the mob off your friend)** (`GrabTT`)
```
/target [@targettarget, harm, exists]
```

**Skull mark mouseover / target** (`SkullMark`) — 8 = skull, 7 = cross, 5 = moon, 6 = square. Uses the full /targetmarker name, not the /tm shorthand — the ThreatMaster addon claims /tm for itself, which silently breaks this macro if you use the short form.
```
/targetmarker [@mouseover, exists][] 8
```

### Misc / UI

**Zoom out more** (`Zoom`) — Raises the max camera zoom-out distance beyond the default cap.
```
/console cameraDistanceMaxZoomFactor 4
```

**Hide guild names** (`HideGuild`) — Removes guild tags from nameplates and unit frames.
```
/console UnitNamePlayerGuild 0
```

**Hide PvP titles** (`HidePvP`) — Removes PvP rank titles from nameplates and unit frames.
```
/console UnitNamePlayerPVPTitle 0
```

**Deeprun Rat Catcher's Flute** (`RatFlute`) — Targets a Deeprun Tram rat, marks it with a star, then plays the flute (you need the item). Change the 1 to 3 for a diamond or 8 for a skull.
```
#showtooltip Rat Catcher's Flute
/target Deeprun Rat
/targetmarker 1
/cast Rat Catcher's Flute
```

**Weapon swap: 1H+offhand ↔ 2H** (`WeaponSwap`) — Swap the item names for your own gear. Toggles between 1H+offhand and 2H each press — slot 16 = main hand, 17 = off hand/shield.
```
/equipslot 16 Durgen's Crescent Axe
/equipslot 17 Veteran Shield
/equipslot 16 Ironforge Greathammer
```

## Priest

### Priest — General (all specs)

#### Damage / offensive

**Shadow Word: Pain** (`SWP`)
```
#showtooltip Shadow Word: Pain
/cast [@targettarget, harm, exists][harm] Shadow Word: Pain
```

**Mind Blast** (`MBlast`)
```
#showtooltip Mind Blast
/cast [@targettarget, harm, exists][harm] Mind Blast
```

**Smite** (`Smite`)
```
#showtooltip Smite
/cast [@targettarget, harm, exists][harm] Smite
```

**Holy Fire** (`HFire`)
```
#showtooltip Holy Fire
/cast [@targettarget, harm, exists][harm] Holy Fire
```

**Mana Burn** (`ManaBurn`)
```
#showtooltip Mana Burn
/cast [@targettarget, harm, exists][harm] Mana Burn
```

**Holy Fire / Smite** (`HolyFireSmite`) — Big hit; Shift for Smite.
```
#showtooltip [mod:shift] Smite; Holy Fire
/cast [mod:shift] Smite; Holy Fire
```

**Pain opener, then wand** (`PaiOpeTheWan`) — Two presses and you're wanding.
```
#showtooltip Shadow Word: Pain
/castsequence reset=target/combat Shadow Word: Pain, !Shoot
```

#### Mouseover healing / utility

**Flash Heal** (`FHeal`)
```
#showtooltip Flash Heal
/cast [@mouseover, help, exists][help][@player] Flash Heal
```

**Heal** (`Heal`)
```
#showtooltip Heal
/cast [@mouseover, help, exists][help][@player] Heal
```

**Greater Heal** (`GHeal`)
```
#showtooltip Greater Heal
/cast [@mouseover, help, exists][help][@player] Greater Heal
```

**Lesser Heal** (`LHeal`)
```
#showtooltip Lesser Heal
/cast [@mouseover, help, exists][help][@player] Lesser Heal
```

**Renew** (`Renew`)
```
#showtooltip Renew
/cast [@mouseover, help, exists][help][@player] Renew
```

**Power Word: Shield** (`PWS`)
```
#showtooltip Power Word: Shield
/cast [@mouseover, help, exists][help][@player] Power Word: Shield
```

**Resurrection** (`Rez`)
```
#showtooltip Resurrection
/cast [@mouseover, help, exists][help][@player] Resurrection
```

#### Cleanse / dispel

**Dispel Magic (friend or foe)** (`Dispel`)
```
#showtooltip Dispel Magic
/cast [@mouseover, exists][exists][@player] Dispel Magic
```

**Cure Disease** (`CureDisease`)
```
#showtooltip Cure Disease
/cast [@mouseover, help, exists][help][@player] Cure Disease
```

**Abolish Disease** (`AbolishDis`)
```
#showtooltip Abolish Disease
/cast [@mouseover, help, exists][help][@player] Abolish Disease
```

**Abolish / Cure Disease** (`AboliCureDisea`) — Abolish; Shift to cure now.
```
#showtooltip Abolish Disease
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Cure Disease; [@mouseover,help,nodead][help,nodead][@player] Abolish Disease
```

#### Wand / auto-attack

**Wand (spam-safe)** (`Wand`)
```
#showtooltip Shoot
/cast [@targettarget, harm, exists, nochanneling:Shoot] Shoot
/cast [harm, nochanneling:Shoot] Shoot
```

#### Buffs

**Power Word: Fortitude** (`PWFort`)
```
#showtooltip Power Word: Fortitude
/cast [@mouseover, help, exists][help][@player] Power Word: Fortitude
```

**Prayer of Fortitude** (`PoFort`)
```
#showtooltip Prayer of Fortitude
/cast [@mouseover, help, exists][help][@player] Prayer of Fortitude
```

**Shadow Protection** (`ShadowProt`)
```
#showtooltip Shadow Protection
/cast [@mouseover, help, exists][help][@player] Shadow Protection
```

**Levitate** (`Levitate`)
```
#showtooltip Levitate
/cast [@mouseover, help, exists][help][@player] Levitate
```

**Fear Ward** (`FearWard`) — Racial/availability may differ in Forever.
```
#showtooltip Fear Ward
/cast [@mouseover, help, exists][help][@player] Fear Ward
```

**Fortitude, Spirit, Shadow Protection** (`ForSpiShaPro`) — Three buffs, one key.
```
#showtooltip
/cast [mod:shift,@mouseover,help,nodead][mod:shift,@player] Divine Spirit; [mod:ctrl,@mouseover,help,nodead][mod:ctrl,@player] Shadow Protection; [@mouseover,help,nodead][help,nodead][@player] Power Word: Fortitude
```

**Fear Ward: mouseover or tank** (`FeaWarMouTan`) — Ward who matters.
```
#showtooltip Fear Ward
/cast [@mouseover,help,nodead][@focus,help,nodead][help,nodead][@player] Fear Ward
```

**Self-buff sequence** (`SelfBuffSequen`) — Three presses to rebuff.
```
#showtooltip
/castsequence [@player] reset=15 Inner Fire, Power Word: Fortitude, Divine Spirit
```

#### Panic / defensive

**Shield self** (`PWS me`)
```
#showtooltip Power Word: Shield
/cast [@player] Power Word: Shield
```

#### Class QoL

**Psychic Scream or Fade** (`PsychScreaFade`) — Fear; Shift to drop threat.
```
#showtooltip [mod:shift] Fade; Psychic Scream
/stopcasting
/cast [mod:shift] Fade; Psychic Scream
```

**Shackle Undead: focus or mouseover** (`ShaUndFocMou`) — Hold an undead add.
```
#showtooltip Shackle Undead
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Shackle Undead
```

**Mind Control / Shackle** (`MindContrShack`) — Control; Shift to shackle.
```
#showtooltip [mod:shift] Shackle Undead; Mind Control
/cast [mod:shift,@mouseover,harm,nodead][mod:shift,harm,nodead] Shackle Undead; [@mouseover,harm,nodead][harm,nodead] Mind Control
```

**Mana Burn: mouseover** (`ManaBurnMouseo`) — Drain a healer you hover.
```
#showtooltip Mana Burn
/cast [@mouseover,harm,nodead][] Mana Burn
```

**Levitate off your mount** (`LevitaOffMount`) — Dismount and float; Shift to drop. Needs a Light Feather.
```
#showtooltip Levitate
/dismount
/cancelaura [mod:shift] Levitate
/cast [nomod] Levitate
```

#### Focus

**Shackle Undead on focus** (`Shackle F`)
```
#showtooltip Shackle Undead
/cast [@focus, harm, exists][harm] Shackle Undead
```

**Mind Control on focus** (`MindCtrl F`)
```
#showtooltip Mind Control
/cast [@focus, harm, exists][harm] Mind Control
```

### Priest — Discipline

#### Damage / offensive

**Power Infusion: mouseover** (`PoweInfuMous`) — Buff who you hover; Alt for yourself. Power Infusion is a talent.
```
#showtooltip Power Infusion
/cast [mod:alt,@player][@mouseover,help,nodead][help,nodead][@player] Power Infusion
```

#### Mouseover healing / utility

**Power Infusion** (`PowerInf`)
```
#showtooltip Power Infusion
/cast [@mouseover, help, exists][help][@player] Power Infusion
```

**Penance (friend or foe)** (`Penance`) — New in Forever. Heals a friendly mouseover/target, damages an enemy one.
```
#showtooltip Penance
/cast [@mouseover, exists][exists][@player] Penance
```

**Power Word: Shield with aim options** (`PoWoShAiOp`) — Shield your mouseover, target or yourself.
```
#showtooltip Power Word: Shield
/cast [mod:alt,@player][mod:shift,@targettarget,help,nodead][@mouseover,help,nodead][help,nodead][@player] Power Word: Shield
```

**Penance: friend or enemy** (`PenaFrieEnem`) — Heal or hurt with one key.
```
#showtooltip Penance
/stopmacro [channeling:Penance]
/cast [mod:shift,harm,nodead][@mouseover,help,nodead][help,nodead][@player] Penance
```

#### Buffs

**Divine Spirit** (`DivSpirit`)
```
#showtooltip Divine Spirit
/cast [@mouseover, help, exists][help][@player] Divine Spirit
```

### Priest — Holy

#### Mouseover healing / utility

**Inner Focus + Greater Heal** (`IF+GHeal`) — While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Greater Heal
/cast Inner Focus
/cast [@mouseover, help, exists][help][@player] Greater Heal
```

**Prayer of Mending** (`PoM`) — New in Forever. Heals, then jumps to another group member when they take damage.
```
#showtooltip Prayer of Mending
/cast [@mouseover, help, exists][help][@player] Prayer of Mending
```

**Heal / Flash Heal: mouseover** (`HeaFlaHeaMou`) — Steady heal; Shift for the fast one.
```
#showtooltip
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Flash Heal; [@mouseover,help,nodead][help,nodead][@player] Heal
```

**Prayer of Healing: mouseover's party** (`PraHeaMouPar`) — Heal the group you hover.
```
#showtooltip Prayer of Healing
/cast [@mouseover,help,nodead][help,nodead][@player] Prayer of Healing
```

**Binding Heal: mouseover** (`BindiHealMouse`) — Heals them and you.
```
#showtooltip Binding Heal
/cast [@mouseover,help,nodead][help,nodead] Binding Heal
```

### Priest — Shadow

#### Damage / offensive

**Mind Flay (spam-safe)** (`MFlay`) — Won't clip an active channel.
```
#showtooltip Mind Flay
/cast [@targettarget, harm, exists, nochanneling][harm, nochanneling] Mind Flay
```

**Vampiric Embrace** (`VampEmb`)
```
#showtooltip Vampiric Embrace
/cast [@targettarget, harm, exists][harm] Vampiric Embrace
```

**Silence (interrupt)** (`Silence`) — Clears your current cast first so the interrupt fires instantly.
```
#showtooltip Silence
/stopcasting
/cast [@targettarget, harm, exists][harm] Silence
```

**Devouring Plague** (`DevPlague`) — Racial priest spell.
```
#showtooltip Devouring Plague
/cast [@targettarget, harm, exists][harm] Devouring Plague
```

**Mind Blast / Mind Flay** (`MinBlaMinFla`) — Blast; Shift to channel.
```
#showtooltip [mod:shift] Mind Flay; Mind Blast
/cast [mod:shift,nochanneling:Mind Flay] Mind Flay; [nomod] Mind Blast
```

**Pain / Devouring Plague: mouseover** (`PaiDevPlaMou`) — Spread your dots.
```
#showtooltip Shadow Word: Pain
/cast [mod:shift,@mouseover,harm,nodead][mod:shift,harm,nodead] Devouring Plague; [@mouseover,harm,nodead][harm,nodead] Shadow Word: Pain
```

**Shadow Word: Death: mouseover** (`ShaWorDeaMou`) — Finish what you hover. It hurts you if the target survives.
```
#showtooltip Shadow Word: Death
/cast [@mouseover,harm,nodead][] Shadow Word: Death
```

#### Buffs

**Shadowform (no cancel)** (`Shadowform`) — Won't drop you out of form if pressed again.
```
#showtooltip Shadowform
/cast [noform] Shadowform
```

#### Class QoL

**Shadowform toggle** (`ShadowToggle`) — On; Shift to leave.
```
#showtooltip Shadowform
/cancelaura [mod:shift] Shadowform
/cast [nomod,noform:1] Shadowform
```

**Leave Shadowform to Flash Heal** (`LeaShaFlaHea`) — Emergency heal from form.
```
#showtooltip Flash Heal
/cancelaura Shadowform
/cast [@mouseover,help,nodead][help,nodead][@player] Flash Heal
```

**Instant Silence** (`InstantSilence`) — Cuts your cast to silence. Silence is a talent.
```
#showtooltip Silence
/stopcasting
/cast [mod:shift,@mouseover,harm,nodead][harm,nodead] Silence
```

#### Focus

**Silence focus** (`Silence F`) — Clears your current cast first so the interrupt fires instantly.
```
#showtooltip Silence
/stopcasting
/cast [@focus, harm, exists][harm] Silence
```

## Warlock

### Warlock — General (all specs)

#### Damage / offensive

**Shadow Bolt (target / target's target)** (`ShadowBolt`) — Casts on your target if it is a living enemy; if your target is friendly (a tank, say), on what that target is attacking. No mouseover.
```
#showtooltip Shadow Bolt
/cast [harm, nodead][@targettarget, harm, nodead] Shadow Bolt
```

**Corruption mouseover** (`Corruption`) — Mouseover enemy first, then your enemy target, then your friendly target's enemy target. Nothing happens (no error) if none of them is a living enemy.
```
#showtooltip Corruption
/cast [@mouseover, harm, nodead][harm, nodead][@targettarget, harm, nodead] Corruption
```

**Bane of Agony mouseover** (`BaneAgony`) — Same targeting as Corruption mouseover. Called Bane of Agony in Forever (Curse of Agony in Classic).
```
#showtooltip Bane of Agony
/cast [@mouseover, harm, nodead][harm, nodead][@targettarget, harm, nodead] Bane of Agony
```

**Drain Life (spam-safe)** (`DrainLife`)
```
#showtooltip Drain Life
/cast [@targettarget, harm, exists, nochanneling][harm, nochanneling] Drain Life
```

**Drain Soul (spam-safe)** (`DrainSoul`)
```
#showtooltip Drain Soul
/cast [@targettarget, harm, exists, nochanneling][harm, nochanneling] Drain Soul
```

**Drain Mana (spam-safe)** (`DrainMana`)
```
#showtooltip Drain Mana
/cast [@targettarget, harm, exists, nochanneling][harm, nochanneling] Drain Mana
```

**Curse selector** (`CurseSelector`) — Elements, with other curses on modifiers.
```
#showtooltip
/cast [mod:shift,@mouseover,harm,nodead][mod:shift] Curse of Weakness; [mod:ctrl,@mouseover,harm,nodead][mod:ctrl] Curse of Recklessness; [mod:alt] Curse of Tongues; [@mouseover,harm,nodead][] Curse of the Elements
```

**PvP curse selector** (`PvPCurseSelect`) — Tongues first.
```
#showtooltip
/cast [mod:shift,@mouseover,harm,nodead][mod:shift] Curse of Exhaustion; [mod:ctrl,@mouseover,harm,nodead][mod:ctrl] Curse of Weakness; [mod:alt] Curse of the Elements; [@mouseover,harm,nodead][] Curse of Tongues
```

**Rain of Fire at your cursor** (`RainFireAtCurs`) — Instant placement.
```
#showtooltip Rain of Fire
/cast [@cursor] Rain of Fire
```

**Hellfire toggle** (`HellfireToggle`) — Press to start, press to stop.
```
#showtooltip Hellfire
/stopcasting [channeling:Hellfire]
/stopmacro [channeling:Hellfire]
/cast Hellfire
```

**Levelling dot chain** (`LevellDotChain`) — Pet, dots, then wand.
```
#showtooltip
/petattack [harm,nodead]
/castsequence reset=target Immolate, Bane of Agony, Corruption, !Shoot
```

#### Mouseover healing / utility

**Unending Breath** (`UnendBreath`)
```
#showtooltip Unending Breath
/cast [@mouseover, help, exists][help][@player] Unending Breath
```

**Detect Invisibility** (`DetectInv`)
```
#showtooltip Detect Invisibility
/cast [@mouseover, help, exists][help][@player] Detect Invisibility
```

**Soulstone mouseover** (`Soulstone`) — Swap item name to your soulstone rank.
```
/use [@mouseover, help, exists][help] Major Soulstone
```

#### Cleanse / dispel

**Devour Magic (Felhunter)** (`DevourMagic`)
```
#showtooltip Devour Magic
/cast [@mouseover, help, exists][help][@player] Devour Magic
```

#### Wand / auto-attack

**Wand (spam-safe)** (`Wand`)
```
#showtooltip Shoot
/cast [@targettarget, harm, exists, nochanneling:Shoot] Shoot
/cast [harm, nochanneling:Shoot] Shoot
```

#### Class QoL

**Pet attack TT / target** (`PetAtk`)
```
/petattack [@targettarget, harm, exists][harm]
```

**Pet attack mouseover** (`PetAtkMO`) — Mouseover enemy first, then your enemy target, then your friendly target's enemy target. No #showtooltip: /petattack is not a spell, so it would show a red ?. Pick the icon yourself in the macro window: the claw icon from the pet bar's Attack button (Ability_GhoulFrenzy).
```
/petattack [@mouseover, harm, nodead][harm, nodead][@targettarget, harm, nodead]
```

**Pet attack, follow, passive** (`PetAttFolPas`) — One key for pet commands.
```
/petattack [nomod,@mouseover,harm,nodead][nomod]
/petfollow [mod:shift]
/petpassive [mod:shift]
/petdefensive [mod:ctrl]
```

**Demon attack with its ability** (`DemAttItsAbi`) — Sends the pet and uses the right skill.
```
#showtooltip
/petattack
/cast [pet:Voidwalker] Torment; [pet:Succubus/Incubus] Lash of Pain; [pet:Imp] Firebolt
```

**Health Funnel or Consume Shadows** (`HeaFunConSha`) — Heals the demon the right way.
```
#showtooltip
/cast [nocombat,pet:Voidwalker] Consume Shadows; Health Funnel
```

**Demon summoner** (`DemonSummoner`) — Pick a demon with modifiers.
```
#showtooltip
/cast [mod:shift] Summon Imp; [mod:ctrl] Summon Succubus; [mod:alt] Summon Felhunter; Summon Voidwalker
```

**Fear: focus or mouseover** (`FearFocusMouse`) — Fear without losing your target.
```
#showtooltip Fear
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Fear
```

**Banish: focus or mouseover** (`BaniFocuMous`) — Lock a demon or elemental.
```
#showtooltip Banish
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Banish
```

**Death Coil and Howl** (`DeathCoilHowl`) — Instant control, cutting your cast.
```
#showtooltip
/stopcasting
/cast [mod:ctrl] Howl of Terror; [mod:shift,@mouseover,harm,nodead][] Death Coil
```

**Spell Lock: focus or mouseover** (`SpeLocFocMou`) — Felhunter interrupt. Needs a Felhunter out.
```
#showtooltip Spell Lock
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Spell Lock
```

**Seduction: focus or mouseover** (`SeduFocuMous`) — Succubus control. Needs a Succubus out.
```
#showtooltip Seduction
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Seduction
```

**Healthstone, any rank** (`HealthAnyRank`) — Uses your best one.
```
#showtooltip
/use Major Healthstone
/use Greater Healthstone
/use Healthstone
/use Lesser Healthstone
/use Minor Healthstone
/cast [mod:shift] Drain Life
```

**Soulstone a friend** (`SoulstFriend`) — Any rank, on your mouseover.
```
#showtooltip
/use [@mouseover,help,nodead][] Major Soulstone
/use [@mouseover,help,nodead][] Greater Soulstone
/use [@mouseover,help,nodead][] Soulstone
/use [@mouseover,help,nodead][] Lesser Soulstone
/use [@mouseover,help,nodead][] Minor Soulstone
```

**Stone creator** (`StoneCreator`) — Pick a stone with modifiers.
```
#showtooltip
/cast [mod:shift] Create Soulstone; [mod:ctrl] Create Spellstone; [mod:alt] Create Firestone; Create Healthstone
```

**Ritual of Summoning with a call** (`RituaSummoCall`) — Tells the party to click.
```
#showtooltip Ritual of Summoning
/party Summoning %t, please click the portal
/cast Ritual of Summoning
```

**Breath and invisibility sight** (`BreaInviSigh`) — Buff what you hover.
```
#showtooltip
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help][mod:shift,@player] Detect Invisibility; [@mouseover,help,nodead][help][@player] Unending Breath
```

#### Focus

**Fear focus** (`Fear F`)
```
#showtooltip Fear
/cast [@focus, harm, exists][harm] Fear
```

**Banish focus** (`Banish F`)
```
#showtooltip Banish
/cast [@focus, harm, exists][harm] Banish
```

**Seduction focus** (`Seduce F`)
```
#showtooltip Seduction
/cast [@focus, harm, exists][harm] Seduction
```

**Spell Lock focus** (`SpellLock F`)
```
#showtooltip Spell Lock
/cast [@focus, harm, exists][harm] Spell Lock
```

**Enslave Demon focus** (`Enslave F`)
```
#showtooltip Enslave Demon
/cast [@focus, harm, exists][harm] Enslave Demon
```

**Bane of Havoc focus** (`BoHavoc F`) — New in Forever. Put it on a second mob (focus), then nuke your target: part of your damage is copied onto the focus.
```
#showtooltip Bane of Havoc
/cast [@focus, harm, exists][harm] Bane of Havoc
```

### Warlock — Affliction

#### Damage / offensive

**Wrack (spam-safe)** (`Wrack`) — New in Forever. Channeled drain that makes the target take more Shadow DoT damage.
```
#showtooltip Wrack
/cast [@targettarget, harm, exists, nochanneling][harm, nochanneling] Wrack
```

**Amplify Curse + Bane of Agony** (`AmpCurse`) — While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Bane of Agony
/cast Amplify Curse
/cast [harm] Bane of Agony
```

**DoT sequence (press to roll dots)** (`DoTSeq`)
```
#showtooltip Corruption
/castsequence [harm] reset=target Corruption, Bane of Agony, Siphon Life, Immolate
```

**Dot spreader** (`DotSpreader`) — Corruption, with Agony and Siphon Life on modifiers. Siphon Life is a talent.
```
#showtooltip
/cast [mod:shift,@mouseover,harm,nodead][mod:shift] Bane of Agony; [mod:ctrl,@mouseover,harm,nodead][mod:ctrl] Siphon Life; [@mouseover,harm,nodead][] Corruption
```

**Full dot chain into Wrack** (`FuDoChInWr`) — Your opener in order. Resets on a new target.
```
#showtooltip
/petattack [harm,nodead]
/castsequence reset=target Corruption, Bane of Agony, Siphon Life, Wrack
```

**Channel selector** (`ChanneSelect`) — Drain Life, with modifiers for the rest.
```
#showtooltip
/cast [mod:alt] Life Tap; [nochanneling,mod:ctrl] Wrack; [nochanneling,mod:shift] Drain Soul; [nochanneling] Drain Life
```

**Drain Soul: mouseover** (`DrainSoulMouse`) — Shard what you hover.
```
#showtooltip Drain Soul
/cast [nochanneling,@mouseover,harm,nodead][nochanneling] Drain Soul
```

### Warlock — Demonology

#### Class QoL

**Fel Domination + Felhunter** (`FelDom+FH`) — While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Summon Felhunter
/cast Fel Domination
/cast Summon Felhunter
```

**Fel Domination + Voidwalker** (`FelDom+VW`) — While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Summon Voidwalker
/cast Fel Domination
/cast Summon Voidwalker
```

**Fel Domination summoner** (`FelDominSummo`) — Fast resummon; pick with modifiers. If Fel Domination is on cooldown the macro may stop there; keep a plain summon key too.
```
#showtooltip
/cast Fel Domination
/cast [mod:shift] Summon Imp; [mod:ctrl] Summon Succubus; [mod:alt] Summon Felhunter; Summon Voidwalker
```

**Sacrifice and re-summon** (`SacrifReSummon`) — Sacrifice, then pick the next demon. Check which demon you are sacrificing first.
```
#showtooltip Demonic Sacrifice
/cast Demonic Sacrifice
/cast [mod:shift] Summon Imp; [mod:ctrl] Summon Voidwalker; [mod:alt] Summon Succubus; Summon Felhunter
```

### Warlock — Destruction

#### Damage / offensive

**Immolate > Conflagrate** (`Immo>Conflag`)
```
#showtooltip Immolate
/castsequence [harm] reset=target/10 Immolate, Conflagrate
```

**Nuke selector** (`NukeSelector`) — Shadow Bolt, with the Fire nukes on modifiers.
```
#showtooltip
/cast [mod:shift] Incinerate; [mod:ctrl] Conflagrate; [mod:alt] Shadowburn; Shadow Bolt
```

**Immolate, then Incinerates** (`ImmolThenIncin`) — The filler loop on one key. Resets on a new target; reapply Immolate if it falls off.
```
#showtooltip
/petattack [harm,nodead]
/castsequence reset=target Immolate, Incinerate, Incinerate, Incinerate, Incinerate, Incinerate
```

**Shadowburn right now** (`ShadowRightNow`) — Cuts your cast to finish.
```
#showtooltip Shadowburn
/stopcasting
/cast Shadowburn
```

**Bane of Havoc: focus or mouseover** (`BanHavFocMou`) — Mark the second target.
```
#showtooltip Bane of Havoc
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Bane of Havoc
```

## Mage

### Mage — General (all specs)

#### Damage / offensive

**Arcane Missiles (spam-safe)** (`ArcMissiles`)
```
#showtooltip Arcane Missiles
/cast [@targettarget, harm, exists, nochanneling][harm, nochanneling] Arcane Missiles
```

**Frost Nova** (`FrostNova`) — Clears your current cast first so the root fires instantly.
```
#showtooltip Frost Nova
/stopcasting
/cast [harm] Frost Nova
```

**Counterspell (interrupt)** (`CSpell`) — Clears your current cast first so the interrupt fires instantly.
```
#showtooltip Counterspell
/stopcasting
/cast [harm] Counterspell
```

**Polymorph + Diamond mark** (`Poly+Mark`) — Marks the sheep target with a diamond so the group knows not to break it. Uses the full /targetmarker name, not /tm — the ThreatMaster addon claims /tm for itself, which silently breaks this macro if you use the short form.
```
#showtooltip Polymorph
/targetmarker [harm] 3
/cast [harm] Polymorph
```

**Blizzard at your cursor** (`BlizzaAtCursor`) — Instant placement.
```
#showtooltip Blizzard
/cast [@cursor] Blizzard
```

**Flamestrike at your cursor** (`FlamesAtCursor`) — Instant placement.
```
#showtooltip Flamestrike
/cast [@cursor] Flamestrike
```

#### Cleanse / dispel

**Remove Lesser Curse (friend or foe)** (`RemCurse@`)
```
#showtooltip Remove Lesser Curse
/cast [@mouseover, exists][exists][@player] Remove Lesser Curse
```

#### Buffs

**Arcane Intellect** (`ArcInt`)
```
#showtooltip Arcane Intellect
/cast [@mouseover, help, exists][help][@player] Arcane Intellect
```

**Dampen Magic** (`DampenMagic`)
```
#showtooltip Dampen Magic
/cast [@mouseover, help, exists][help][@player] Dampen Magic
```

**Amplify Magic** (`AmpMagic`)
```
#showtooltip Amplify Magic
/cast [@mouseover, help, exists][help][@player] Amplify Magic
```

**Intellect or Brilliance** (`IntellBrilli`) — Single; Shift for the group. Brilliance needs a reagent.
```
#showtooltip
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Arcane Brilliance; [@mouseover,help,nodead][help,nodead][@player] Arcane Intellect
```

**Slow Fall with a cancel key** (`SloFalCanKey`) — Dismount and fall softly. Needs a Light Feather.
```
#showtooltip Slow Fall
/dismount [nomod:shift]
/cancelaura [mod:shift] Slow Fall
/cast [nomod:shift,@player] Slow Fall
```

#### Panic / defensive

**Blink while casting** (`BlinWhilCast`) — Instant escape.
```
#showtooltip Blink
/stopcasting
/cast Blink
```

**Shields and wards** (`ShieldsWards`) — Mana Shield, with Barrier and Wards on modifiers. Ice Barrier is a talent.
```
#showtooltip
/stopcasting
/cast [mod:shift] Ice Barrier; [mod:ctrl] Frost Ward; [mod:alt] Fire Ward; Mana Shield
```

#### Class QoL

**Polymorph: focus, mouseover or target** (`PolFocMouTar`) — Sheep without losing your target.
```
#showtooltip Polymorph
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Polymorph
```

**Polymorph, Shift sets focus** (`PolShiSetFoc`) — Mark your sheep target and keep it.
```
#showtooltip Polymorph
/focus [mod:shift,@mouseover,harm,nodead][mod:shift]
/cast [@focus,harm,nodead][] Polymorph
```

**Counterspell: focus or mouseover** (`CounFocuMous`) — Interrupts even mid-cast.
```
#showtooltip Counterspell
/stopcasting
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Counterspell
```

**Evocation with a stop key** (`EvocatStopKey`) — Spam-safe; Shift cancels.
```
#showtooltip Evocation
/stopcasting [mod:shift]
/stopmacro [mod:shift]
/cast [nochanneling:Evocation] Evocation
```

**Use any mana gem** (`UseAnyManaGem`) — Uses the best gem you carry.
```
#showtooltip
/use Mana Ruby
/use Mana Citrine
/use Mana Jade
/use Mana Agate
```

**Wand that stays on** (`WandThatStays`) — Safe to spam.
```
#showtooltip Shoot
/cast !Shoot
```

**Water, food or gem** (`WaterFoodGem`) — One conjure key.
```
#showtooltip
/cast [mod:shift] Conjure Food; [mod:ctrl] Conjure Mana Agate; Conjure Water
```

**Alliance teleports** (`AllianTelepo`) — Four cities, one key.
```
#showtooltip
/cast [mod:shift] Teleport: Ironforge; [mod:ctrl] Teleport: Darnassus; [mod:alt] Teleport: Dalaran; Teleport: Stormwind
```

**Horde teleports** (`HordeTeleports`) — Four cities, one key.
```
#showtooltip
/cast [mod:shift] Teleport: Undercity; [mod:ctrl] Teleport: Thunder Bluff; [mod:alt] Teleport: Dalaran; Teleport: Orgrimmar
```

#### Focus

**Counterspell focus** (`CSpell F`) — Clears your current cast first so the interrupt fires instantly.
```
#showtooltip Counterspell
/stopcasting
/cast [@focus, harm, exists][harm] Counterspell
```

**Polymorph focus** (`Poly F`)
```
#showtooltip Polymorph
/cast [@focus, harm, exists][harm] Polymorph
```

### Mage — Arcane

#### Damage / offensive

**Arcane Power + Arcane Missiles** (`APower+AMiss`) — While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Arcane Missiles
/cast Arcane Power
/cast [harm] Arcane Missiles
```

**Presence of Mind + Frostbolt** (`PoM+Frost`) — Instant-cast next spell. While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Frostbolt
/cast Presence of Mind
/cast [harm] Frostbolt
```

**Presence of Mind + Pyroblast** (`PoM+Pyro`) — The classic burst combo for Arcane/Fire hybrids: instant Pyroblast. While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Pyroblast
/cast Presence of Mind
/cast [harm] Pyroblast
```

**Arcane Blast key** (`ArcaneBlastKey`) — Blast, with Missiles and Frostbolt on modifiers.
```
#showtooltip Arcane Blast
/cast [mod:shift,nochanneling:Arcane Missiles] Arcane Missiles; [mod:ctrl,nochanneling:Arcane Missiles] Frostbolt; [nochanneling:Arcane Missiles] Arcane Blast
```

**Three Blasts, then Missiles** (`ThrBlaTheMis`) — The mana-friendly loop in one key. Resets on a new target or after 10 seconds.
```
#showtooltip Arcane Blast
/castsequence [nochanneling:Arcane Missiles] reset=10/target Arcane Blast, Arcane Blast, Arcane Blast, Arcane Missiles
```

**Presence of Mind instant cast** (`PreMinInsCas`) — Instant big spell; pick it with a modifier. If the first cooldown is not ready the macro may stop there; keep your normal spells bound too.
```
#showtooltip Presence of Mind
/stopcasting
/cast Presence of Mind
/cast [mod:shift] Pyroblast; [mod:ctrl] Polymorph; [mod:alt] Frostbolt; Arcane Blast
```

**Arcane Power burst** (`ArcaPoweBurs`) — Trinkets, Arcane Power, then Blast. If the first cooldown is not ready the macro may stop there; keep your normal spells bound too.
```
#showtooltip Arcane Blast
/use 13
/use 14
/cast Arcane Power
/cast [nochanneling:Arcane Missiles] Arcane Blast
```

### Mage — Fire

#### Damage / offensive

**Fireball with Pyroblast and Fire Blast** (`FirPyrFirBla`) — All three main fire casts.
```
#showtooltip Fireball
/cast [mod:shift] Pyroblast; [mod:ctrl] Fire Blast; Fireball
```

**Fireball / Frostfire Bolt** (`FirebFrostBolt`) — Both main bolts.
```
#showtooltip Fireball
/cast [mod:shift] Frostfire Bolt; Fireball
```

**Pyroblast opener** (`PyroblOpener`) — Pyroblast out of combat, Fireball in.
```
#showtooltip [nocombat] Pyroblast; Fireball
/cast [nocombat] Pyroblast; Fireball
```

**Instant Fire Blast** (`InstaFireBlast`) — Cuts your cast to fire it.
```
#showtooltip Fire Blast
/stopcasting
/cast Fire Blast
```

**Combustion burst** (`CombusBurst`) — Trinkets and Combustion. If the first cooldown is not ready the macro may stop there; keep your normal spells bound too.
```
#showtooltip Combustion
/use 13
/use 14
/cast Combustion
/cast [mod:shift] Scorch; Fireball
```

**Instant Blast Wave** (`InstaBlastWave`) — Cuts your cast to knock them back.
```
#showtooltip Blast Wave
/stopcasting
/cast Blast Wave
```

### Mage — Frost

#### Damage / offensive

**Ice Lance, Fire Blast, Cone of Cold** (`IcLaFiBlCoCo`) — Instants that interrupt your cast.
```
#showtooltip Ice Lance
/stopcasting
/cast [mod:shift] Fire Blast; [mod:ctrl] Cone of Cold; Ice Lance
```

#### Panic / defensive

**Ice Block (press again to cancel)** (`IceBlock`) — First press casts Ice Block, second press cancels it early.
```
#showtooltip Ice Block
/cancelaura Ice Block
/cast Ice Block
```

**Ice Block toggle, Cold Snap on Shift** (`IcBlToCoSnSh`) — Block, cancel, reset.
```
#showtooltip [mod:shift] Cold Snap; Ice Block
/stopcasting
/cancelaura Ice Block
/cast [mod:shift] Cold Snap; Ice Block
```

#### Class QoL

**Frost Nova, then Ice Lance** (`FrNoThIcLa`) — Root and shatter.
```
#showtooltip Frost Nova
/stopcasting
/castsequence reset=6/target Frost Nova, Ice Lance
```

## Rogue

### Rogue — General (all specs)

#### Damage / offensive

**Sinister Strike** (`SinStrike`)
```
#showtooltip Sinister Strike
/startattack [harm]
/cast [harm] Sinister Strike
```

**Backstab** (`Backstab`)
```
#showtooltip Backstab
/startattack [harm]
/cast [harm] Backstab
```

**Eviscerate** (`Evisc`)
```
#showtooltip Eviscerate
/startattack [harm]
/cast [harm] Eviscerate
```

**Gouge (mouseover)** (`Gouge@`)
```
#showtooltip Gouge
/cast [@mouseover, harm, nodead][harm, nodead] Gouge
```

**Kidney Shot** (`KidneyShot`)
```
#showtooltip Kidney Shot
/startattack [harm]
/cast [harm] Kidney Shot
```

**Rupture** (`Rupture`)
```
#showtooltip Rupture
/startattack [harm]
/cast [harm] Rupture
```

**Garrote** (`Garrote`) — Requires stealth.
```
#showtooltip Garrote
/startattack [harm]
/cast [harm] Garrote
```

**Ambush** (`Ambush`) — Requires stealth.
```
#showtooltip Ambush
/startattack [harm]
/cast [harm] Ambush
```

**Cheap Shot** (`CheapShot`) — Requires stealth. Classic stunlock opener.
```
#showtooltip Cheap Shot
/startattack [harm]
/cast [harm] Cheap Shot
```

**Kick (mouseover)** (`Kick@`) — Clears your current cast first so the interrupt fires instantly.
```
#showtooltip Kick
/stopcasting
/cast [@mouseover, harm, nodead][harm, nodead] Kick
```

**Finisher selector** (`FinishSelect`) — Eviscerate, with Rupture and Expose Armor on modifiers.
```
#showtooltip [mod:shift] Rupture; [mod:ctrl] Expose Armor; Eviscerate
/startattack
/cast [mod:shift] Rupture; [mod:ctrl] Expose Armor; Eviscerate
```

**Slice and Dice, Venom with Shift** (`SliDicVenShi`) — Both upkeep buffs. Venom is a talent.
```
#showtooltip [mod:shift] Venom; Slice and Dice
/cast [mod:shift] Venom; Slice and Dice
```

**Stealth opener by modifier** (`SteaOpenModi`) — Ambush or Cheap Shot out of Stealth, Sinister Strike otherwise. Ambush needs a dagger.
```
#showtooltip
/cast [stealth,mod:shift] Cheap Shot; [stealth,mod:ctrl] Garrote; [stealth] Ambush; Sinister Strike
/startattack [nostealth]
```

**Stealth or Vanish by combat** (`SteaVaniComb`) — One stealth key.
```
#showtooltip [nocombat] Stealth; Vanish
/stopattack [combat]
/cast [nocombat] !Stealth; Vanish
```

#### Wand / auto-attack

**Ranged weapon (Bow/Gun/Crossbow/Thrown)** (`Ranged`) — One button for whatever ranged weapon you have equipped.
```
#showtooltip
/cast [equipped:Bows] Shoot Bow; [equipped:Guns] Shoot Gun; [equipped:Crossbows] Shoot Crossbow; [equipped:Thrown] Throw
```

#### Panic / defensive

**Blind (mouseover)** (`Blind@`)
```
#showtooltip Blind
/cast [@mouseover, harm, nodead][harm, nodead] Blind
```

**Evasion, Sprint, Vanish** (`EvasSpriVani`) — Three panic buttons, one key.
```
#showtooltip
/stopattack [mod:ctrl]
/cast [mod:shift] Sprint; [mod:ctrl] Vanish; Evasion
```

**Feint: mouseover or target** (`FeinMousTarg`) — Drop threat on the enemy you hover.
```
#showtooltip Feint
/cast [@mouseover,harm,nodead][] Feint
```

#### Class QoL

**Stealth (no cancel)** (`Stealth`) — Won't drop you out of stealth if pressed again.
```
#showtooltip Stealth
/cast [nostealth] Stealth
```

**Pick Pocket (mouseover)** (`PickPkt@`)
```
#showtooltip Pick Pocket
/cast [@mouseover, harm, nodead][harm, nodead] Pick Pocket
```

**Sap** (`Sap`) — Pick Pocket is its own button (mouseover): a macro that tries Pick Pocket first stops there when it can't be used, so they are not combined.
```
#showtooltip Sap
/cast [harm] Sap
```

**Apply poison (left = main, right = off hand)** (`Poison`) — Change the poison name to the rank you have (e.g. Instant Poison II). The last line confirms the "replace enchant" popup.
```
#showtooltip Instant Poison
/use Instant Poison
/use [button:1] 16; [button:2] 17
/click StaticPopup1Button1
```

**Distract** (`Distract`)
```
#showtooltip Distract
/cast [@cursor] Distract
```

**Grenade at cursor** (`Grenade`) — Swap the item name for the grenade you carry.
```
#showtooltip Iron Grenade
/use [@cursor] Iron Grenade
```

**Sharpening stone (left = main, right = off hand)** (`Stone`) — Swap the item name for the stone you carry. The last line confirms the "replace enchant" popup.
```
#showtooltip Rough Sharpening Stone
/use Rough Sharpening Stone
/use [button:1] 16; [button:2] 17
/click StaticPopup1Button1
```

**Sap: mouseover or focus, Stealth first** (`SaMoFoStFi`) — Press, then press again to Sap.
```
#showtooltip Sap
/cast [nostealth] !Stealth; [@mouseover,harm,nodead][@focus,harm,nodead][] Sap
```

**Blind your target or focus** (`BlinTargFocu`) — Stops your attack so Blind holds.
```
#showtooltip Blind
/stopattack [nomod]
/cast [mod:shift,@focus,harm,nodead][nomod] Blind
```

**Stun by situation** (`StunSituation`) — Cheap Shot in Stealth, Kidney Shot out; Shift for mouseover.
```
#showtooltip [stealth] Cheap Shot; Kidney Shot
/cast [stealth,mod:shift,@mouseover,harm,nodead] Cheap Shot; [stealth] Cheap Shot; [mod:shift,@mouseover,harm,nodead] Kidney Shot; Kidney Shot
```

**Gouge, then Backstab** (`GougeThenBacks`) — Gouge, step behind, stab.
```
#showtooltip
/castsequence reset=target/5 Gouge, Backstab
```

**One-key poisons** (`OneKeyPoisons`) — Instant, Shift Deadly; Alt for off hand. Needs the poisons in your bags. The last line confirms replacing an old poison.
```
#showtooltip
/use [mod:shift] Deadly Poison; Instant Poison
/use [mod:alt] 17; 16
/click StaticPopup1Button1
```

**PvP poisons** (`PvPPoisons`) — Crippling, Wound or Mind-numbing. Alt applies to the off hand.
```
#showtooltip
/use [mod:shift] Wound Poison; [mod:ctrl] Mind-numbing Poison; Crippling Poison
/use [mod:alt] 17; 16
/click StaticPopup1Button1
```

**Dagger swap for openers** (`DaggeSwapOpene`) — Equip daggers, then Ambush or Backstab. Replace the item names with yours.
```
#showtooltip [mod:shift] Backstab; Ambush
/equipslot 16 Dagger Name
/equipslot 17 Off-Hand Name
/cast [mod:shift] Backstab; Ambush
/startattack [nostealth]
```

#### Focus

**Kick focus** (`Kick F`) — Clears your current cast first so the interrupt fires instantly.
```
#showtooltip Kick
/stopcasting
/cast [@focus, harm, exists][harm] Kick
```

**Kidney Shot focus** (`KidneyShot F`)
```
#showtooltip Kidney Shot
/cast [@focus, harm, exists][harm] Kidney Shot
```

**Blind focus** (`Blind F`)
```
#showtooltip Blind
/cast [@focus, harm, exists][harm] Blind
```

### Rogue — Assassination

#### Damage / offensive

**Mutilate** (`Mutilate`)
```
#showtooltip Mutilate
/startattack [harm]
/cast [harm] Mutilate
```

**Cold Blood + Ambush** (`ColdBlood+Amb`) — Requires stealth. While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Ambush
/cast Cold Blood
/cast [harm] Ambush
```

**Cold Blood plus a finisher** (`ColBloPluFin`) — Guaranteed crit; Shift for Mutilate. If the first cooldown is not ready the macro may stop there; keep the second ability bound too.
```
#showtooltip [mod:shift] Mutilate; Eviscerate
/cast Cold Blood
/cast [mod:shift] Mutilate; Eviscerate
```

**Mutilate, then Slice and Dice** (`MutTheSliDic`) — Two presses start a long fight.
```
#showtooltip Mutilate
/startattack
/castsequence reset=8/target Mutilate, Slice and Dice
```

### Rogue — Combat

#### Damage / offensive

**Sinister Strike / Backstab** (`SiniStriBack`) — Builder; Shift to Backstab.
```
#showtooltip [mod:shift] Backstab; Sinister Strike
/startattack
/cast [mod:shift] Backstab; Sinister Strike
```

**Blade Flurry toggle** (`BladFlurTogg`) — On; Shift to cancel.
```
#showtooltip Blade Flurry
/cancelaura [mod:shift] Blade Flurry
/startattack [nomod]
/cast [nomod] Blade Flurry
```

**Adrenaline Rush, then Blade Flurry** (`AdRuThBlFl`) — Burst with trinkets. Uses both trinkets on the first press.
```
#showtooltip Adrenaline Rush
/use 13
/use 14
/castsequence reset=20 Adrenaline Rush, Blade Flurry
```

### Rogue — Subtlety

#### Damage / offensive

**Hemorrhage** (`Hemo`)
```
#showtooltip Hemorrhage
/startattack [harm]
/cast [harm] Hemorrhage
```

**Premeditation, then open** (`PremedThenOpen`) — Combo points before the first hit. If Premeditation is on cooldown the macro may stop there; keep your opener bound too.
```
#showtooltip
/cast [stealth] Premeditation
/cast [stealth] Ambush; Sinister Strike
```

## Druid

### Druid — General (all specs)

#### Damage / offensive

**Wrath** (`Wrath`) — Level 1. Caster form (leave Bear / Cat Form first).
```
#showtooltip Wrath
/cast [harm] Wrath
```

**Moonfire** (`Moonfire`) — Level 4. Works in caster form (and Moonkin).
```
#showtooltip Moonfire
/cast [harm] Moonfire
```

**Faerie Fire** (`FaerieFire`) — Level 18. Caster form.
```
#showtooltip Faerie Fire
/cast [harm] Faerie Fire
```

**Entangling Roots (mouseover)** (`Roots@`) — Level 8.
```
#showtooltip Entangling Roots
/cast [@mouseover, harm, exists][harm] Entangling Roots
```

**Hibernate (mouseover)** (`Hibernate@`) — Level 18. Beasts and Dragonkin.
```
#showtooltip Hibernate
/cast [@mouseover, harm, exists][harm] Hibernate
```

**Soothe Animal (mouseover)** (`Soothe@`) — Level 22. Takes the enrage off an animal.
```
#showtooltip Soothe Animal
/cast [@mouseover, harm, exists][harm] Soothe Animal
```

#### Mouseover healing / utility

**Heal from any form (Healing Touch, Shift = Regrowth)** (`HealForm`) — Test in beta: Leaves Bear / Cat Form first (every press, even if the heal fails). Without a friendly target it heals you.
```
#showtooltip Healing Touch
/cancelform
/cast [mod:shift, @mouseover, help, nodead][mod:shift, help, nodead][mod:shift, @player] Regrowth; [@mouseover, help, nodead][help, nodead][@player] Healing Touch
```

**Rebirth in combat, Revive outside it** (`Rebirth@`) — Revive is level 12, Rebirth level 20 (needs a seed). Rebirth out of combat uses its long cooldown. Leave Bear / Cat Form first.
```
#showtooltip [combat] Rebirth; Revive
/cast [@mouseover, help, dead, combat][help, dead, combat] Rebirth
/cast [@mouseover, help, dead, nocombat][help, dead, nocombat] Revive
```

**Innervate (mouseover)** (`Innervate@`) — Test in beta: Level 40. Leaves your form first, even when Innervate is on cooldown: keep it off your tanking bar.
```
#showtooltip Innervate
/cancelform
/cast [@mouseover, help, nodead][help, nodead][@player] Innervate
```

**Mark of the Wild / Thorns** (`MarkWildThorns`) — Buff what you hover.
```
#showtooltip [mod:shift] Thorns; Mark of the Wild
/cancelform
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Thorns; [@mouseover,help,nodead][help,nodead][@player] Mark of the Wild
```

**Remove Curse / Abolish Poison** (`RemCurAboPoi`) — Cleansing, self on Ctrl or Alt.
```
#showtooltip Remove Curse
/cancelform
/cast [mod:ctrl,@player] Remove Curse; [mod:alt,@player] Abolish Poison; [mod:shift,@mouseover,help,nodead][mod:shift,@player] Abolish Poison; [@mouseover,help,nodead][@player] Remove Curse
```

**Faerie Fire: mouseover** (`FaeriFireMouse`) — Armor debuff anywhere.
```
#showtooltip Faerie Fire
/cancelform [form:2/4]
/cast [mod:shift,@mouseover,harm,nodead][harm] Faerie Fire
```

#### Cleanse / dispel

**Remove Curse (mouseover)** (`RemCurse@`) — Level 24.
```
#showtooltip Remove Curse
/cast [@mouseover, help, exists][help][@player] Remove Curse
```

**Cure Poison (mouseover)** (`CurePoison@`) — Level 14. Abolish Poison (26) replaces it.
```
#showtooltip Cure Poison
/cast [@mouseover, help, exists][help][@player] Cure Poison
```

**Abolish Poison (mouseover)** (`Abolish@`) — Level 26.
```
#showtooltip Abolish Poison
/cast [@mouseover, help, exists][help][@player] Abolish Poison
```

**Cleanse (Abolish Poison, Shift = Remove Curse)** (`Cleanse`) — One button for both. Poison by default, curse with Shift.
```
#showtooltip Abolish Poison
/cast [mod:shift, @mouseover, help, nodead][mod:shift, help, nodead][mod:shift, @player] Remove Curse; [@mouseover, help, nodead][help, nodead][@player] Abolish Poison
```

#### Buffs

**Mark of the Wild** (`MotW`)
```
#showtooltip Mark of the Wild
/cast [@mouseover, help, exists][help][@player] Mark of the Wild
```

**Thorns** (`Thorns`) — Level 6.
```
#showtooltip Thorns
/cast [@mouseover, help, exists][help][@player] Thorns
```

**Gift of the Wild** (`GotW`) — Level 50. Needs a reagent.
```
#showtooltip Gift of the Wild
/cast [@mouseover, help, exists][help][@player] Gift of the Wild
```

#### Panic / defensive

**Barkskin (Shift = Nature's Grasp)** (`Bark/Grasp`) — Test in beta: Barkskin is level 44, Nature's Grasp level 10. Another Forever guide says neither one drops your form.
```
#showtooltip [mod:shift] Nature's Grasp; Barkskin
/cast [mod:shift] Nature's Grasp; Barkskin
```

#### Class QoL

**Cat Form (Shift = Bear Form)** (`CatBear`) — Dismounts, then shifts. Pressing it again in that form leaves the form. From level 40 write Dire Bear Form.
```
#showtooltip [mod:shift] Bear Form; Cat Form
/dismount
/cast [mod:shift] Bear Form; Cat Form
```

**Travel / Aquatic / Cat Form** (`Travel`) — Aquatic Form level 16, Cat Form 20, Travel Form 30. Until you have Travel Form, delete that part.
```
#showtooltip
/dismount
/cast [swimming] Aquatic Form; [outdoors] Travel Form; Cat Form
```

**Leave form and dismount** (`NoForm`) — Stops a cast, drops any form and gets off your mount.
```
/stopcasting
/cancelform
/dismount
```

**Teleport: Moonglade** (`Moonglade`) — Level 10.
```
#showtooltip Teleport: Moonglade
/cast Teleport: Moonglade
```

**Break roots into Cat Form** (`BrRoInCaFo`) — Shift out and back.
```
#showtooltip Cat Form
/cancelform
/cast Cat Form
```

**Bash: focus or mouseover** (`BashFocusMouse`) — Stun without switching.
```
#showtooltip Bash
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Bash
```

**Hibernate with focus** (`HibernateFocus`) — Shift marks, then sleeps. Beasts and Dragonkin only.
```
#showtooltip Hibernate
/focus [mod:shift,@mouseover,harm,nodead][mod:shift]
/cast [@focus,harm,nodead][] Hibernate
```

#### Focus

**Entangling Roots focus** (`Roots F`)
```
#showtooltip Entangling Roots
/cast [@focus, harm, exists][harm] Entangling Roots
```

**Hibernate focus** (`Hibernate F`)
```
#showtooltip Hibernate
/cast [@focus, harm, exists][harm] Hibernate
```

### Druid — Balance

#### Damage / offensive

**Starfire** (`Starfire`) — Level 20.
```
#showtooltip Starfire
/cast [harm] Starfire
```

**Insect Swarm** (`InsectSwarm`) — Level 30.
```
#showtooltip Insect Swarm
/cast [harm] Insect Swarm
```

**Hurricane at cursor** (`Hurricane`) — Level 40. Channelled: keep still.
```
#showtooltip Hurricane
/cast [@cursor] Hurricane
```

**Starfire (back into Moonkin, Ctrl = Wrath)** (`StarMoon`) — Test in beta: Needs the Moonkin Form talent. In caster form it shifts you into Moonkin Form first; then Starfire, or Wrath while Ctrl is held. Leave out the first part if you don't have the talent.
```
#showtooltip Starfire
/cast [noform] Moonkin Form; [mod:ctrl] Wrath; Starfire
```

**Starsurge** (`Starsurge`) — Test in beta: Forever's own Starsurge (3 sec cast, long range, Arcane damage), not a rune: learn it from your class trainer or talents.
```
#showtooltip Starsurge
/cast [harm] Starsurge
```

**Sunfire** (`Sunfire`) — Test in beta: Forever's own Sunfire (1.5 sec cast, Fire damage), not a rune: learn it from your class trainer or talents.
```
#showtooltip Sunfire
/cast [harm] Sunfire
```

**Starfall** (`Starfall`) — Test in beta: Forever's own Starfall (2 sec cast), not a rune: check that your class trainer or talents give it to you.
```
#showtooltip Starfall
/cast Starfall
```

**Starfire / Wrath** (`StarfireWrath`) — Both nukes on one key.
```
#showtooltip [mod:shift] Wrath; Starfire
/cast [mod:shift] Wrath; Starfire
```

**Eclipse cycle** (`EclipseCycle`) — One Wrath, two Starfire. A missed Wrath gives no charges: reset by waiting or press Wrath by hand.
```
#showtooltip Starfire
/castsequence reset=target/12 Wrath, Starfire, Starfire
```

**Moonfire, then Insect Swarm** (`MooTheInsSwa`) — Two presses, both dots.
```
#showtooltip Moonfire
/castsequence reset=target Moonfire, Insect Swarm
```

**Moonfire: mouseover** (`MoonfiMouseo`) — Spread dots.
```
#showtooltip Moonfire
/cast [@mouseover,harm,nodead][] Moonfire
```

**Insect Swarm: mouseover** (`InseSwarMous`) — Spread dots.
```
#showtooltip Insect Swarm
/cast [@mouseover,harm,nodead][] Insect Swarm
```

**Hurricane that won't cut itself off** (`HuThWoCuItOf`) — Spam-safe channel.
```
#showtooltip Hurricane
/stopmacro [channeling]
/cast Hurricane
```

### Druid — Feral

#### Damage / offensive

**Maul** (`Maul`) — Test in beta: Level 10. Shifts into Bear Form first, then queues Maul on your next hit. The 1 is Bear Form's place on the form bar. From level 40 write Dire Bear Form in every Bear macro.
```
#showtooltip Maul
/startattack [harm]
/cast [noform:1] Bear Form; [harm] Maul
```

**Swipe** (`Swipe`) — Test in beta: Bear AoE. Shifts into Bear Form first.
```
#showtooltip Swipe
/cast [noform:1] Bear Form; Swipe
```

**Lacerate** (`Lacerate`) — Test in beta: Bear bleed that stacks. A trainer spell in Forever, not a rune (Rank 2 is level 50).
```
#showtooltip Lacerate
/startattack [harm]
/cast [noform:1] Bear Form; [harm] Lacerate
```

**Demoralizing Roar** (`DemoRoar`) — Test in beta: Level 10. Shifts into Bear Form first.
```
#showtooltip Demoralizing Roar
/cast [noform:1] Bear Form; Demoralizing Roar
```

**Bash** (`Bash`) — Test in beta: Level 14. Stun, and interrupts a cast. Shifts into Bear Form first.
```
#showtooltip Bash
/startattack [harm]
/cast [noform:1] Bear Form; [harm] Bash
```

**Claw** (`Claw`) — Test in beta: Level 20. Shifts into Cat Form first. 3 = Cat Form's place on the form bar (Bear, Aquatic, Cat): if you haven't learned Aquatic Form (16), change 3 to 2.
```
#showtooltip Claw
/startattack [harm]
/cast [noform:3] Cat Form; [harm] Claw
```

**Shred** (`Shred`) — Test in beta: Level 22. Behind the target. Shifts into Cat Form first (3, or 2 without Aquatic Form).
```
#showtooltip Shred
/startattack [harm]
/cast [noform:3] Cat Form; [harm] Shred
```

**Rake** (`Rake`) — Test in beta: Level 24. Shifts into Cat Form first (3, or 2 without Aquatic Form).
```
#showtooltip Rake
/startattack [harm]
/cast [noform:3] Cat Form; [harm] Rake
```

**Rip** (`Rip`) — Test in beta: Level 20, combo points. Shifts into Cat Form first (3, or 2 without Aquatic Form).
```
#showtooltip Rip
/startattack [harm]
/cast [noform:3] Cat Form; [harm] Rip
```

**Ferocious Bite** (`FeroBite`) — Test in beta: Level 32, combo points. Shifts into Cat Form first (3, or 2 without Aquatic Form).
```
#showtooltip Ferocious Bite
/startattack [harm]
/cast [noform:3] Cat Form; [harm] Ferocious Bite
```

**Ravage (from stealth)** (`Ravage`) — Test in beta: Level 32. Needs Prowl, behind the target.
```
#showtooltip Ravage
/startattack [harm]
/cast [noform:3] Cat Form; [harm] Ravage
```

**Pounce (from stealth)** (`Pounce`) — Test in beta: Level 36. Needs Prowl, stuns.
```
#showtooltip Pounce
/startattack [harm]
/cast [noform:3] Cat Form; [harm] Pounce
```

**Tiger's Fury** (`TigersFury`) — Test in beta: Shifts into Cat Form first (3, or 2 without Aquatic Form).
```
#showtooltip Tiger's Fury
/cast [noform:3] Cat Form; Tiger's Fury
```

**Dash** (`Dash`) — Test in beta: Level 26. Shifts into Cat Form first (3, or 2 without Aquatic Form).
```
#showtooltip Dash
/cast [noform:3] Cat Form; Dash
```

**Ravage opener, Shred after** (`RavOpeShrAft`) — One positional key.
```
#showtooltip [stealth] Ravage; Shred
/startattack [nostealth]
/cast [stealth] Ravage; Shred
```

**Prowl opener: Ravage or Pounce** (`ProOpeRavPou`) — Shift to stun.
```
#showtooltip
/cast [stealth,mod:shift] Pounce; [stealth] Ravage; Claw
```

**Ferocious Bite / Rip** (`FerociBiteRip`) — Both finishers.
```
#showtooltip [mod:shift] Rip; Ferocious Bite
/cast [mod:shift] Rip; Ferocious Bite
```

**Bear Form, then Maul or Swipe** (`BeFoThMaSw`) — Shift into bear, then dump rage.
```
#showtooltip
/startattack [form:1,harm,nodead]
/cast [form:1,mod:shift] Swipe; [form:1] Maul; Bear Form
```

**Swipe / Demoralizing Roar** (`SwipeDemorRoar`) — AoE threat and mitigation.
```
#showtooltip [mod:shift] Demoralizing Roar; Swipe
/startattack
/cast [mod:shift] Demoralizing Roar; Swipe
```

**Primal Bite with auto attack** (`PriBitAutAtt`) — Main threat button. Primal Bite is a talent.
```
#showtooltip Primal Bite
/startattack
/cast Primal Bite
```

**Lacerate: mouseover** (`LaceraMouseo`) — Stack bleeds on others.
```
#showtooltip Lacerate
/startattack
/cast [@mouseover,harm,nodead][] Lacerate
```

**Growl: mouseover** (`GrowlMouseover`) — Taunt what you hover.
```
#showtooltip Growl
/cast [@mouseover,harm,nodead][] Growl
```

**Feral Charge and swing** (`FeraCharSwin`) — Close and hit. Feral Charge is a talent.
```
#showtooltip Feral Charge
/cast Feral Charge
/startattack
```

#### Panic / defensive

**Frenzied Regeneration** (`FrenzyRegen`) — Test in beta: Level 36. Turns rage into health.
```
#showtooltip Frenzied Regeneration
/cast [noform:1] Bear Form; Frenzied Regeneration
```

**Enrage** (`Enrage`) — Test in beta: Level 12. Gives rage; lowers your armor while it lasts.
```
#showtooltip Enrage
/cast [noform:1] Bear Form; Enrage
```

**Enrage into Frenzied Regeneration** (`EnrIntFreReg`) — Rage and healing together. Enrage lowers your armor. If Enrage is on cooldown the macro may stop there.
```
#showtooltip Frenzied Regeneration
/cast [form:1] Enrage
/cast Frenzied Regeneration
```

**Barkskin and friends** (`BarkskFriend`) — Defensives by modifier.
```
#showtooltip [mod:shift] Frenzied Regeneration; [mod:ctrl] Nature's Grasp; Barkskin
/cast [mod:shift,form:1] Enrage
/cast [mod:shift,form:1] Frenzied Regeneration; [mod:ctrl] Nature's Grasp; [nomod] Barkskin
```

#### Targeting helpers

**Growl (mouseover)** (`Growl@`) — Test in beta: Level 10. Taunts what is under your mouse, else your target. Shifts into Bear Form first.
```
#showtooltip Growl
/cast [noform:1] Bear Form; [@mouseover, harm, nodead][harm, nodead] Growl
```

**Challenging Roar** (`ChallRoar`) — Test in beta: Level 28. Taunts everything around you; long cooldown.
```
#showtooltip Challenging Roar
/cast [noform:1] Bear Form; Challenging Roar
```

#### Class QoL

**Bear Form (no accidental unshift)** (`BearForm`) — Test in beta: Does nothing if you are already a bear. From level 40 write Dire Bear Form.
```
#showtooltip Bear Form
/cast [noform:1] Bear Form
```

**Cat Form + Prowl** (`CatProwl`) — Test in beta: Press once for Cat Form, again for Prowl. Pressing it while stealthed doesn't break stealth. 3 = Cat Form's place on the form bar (Bear, Aquatic, Cat): without Aquatic Form change 3 to 2.
```
#showtooltip Prowl
/cast [noform:3] Cat Form; [nostealth] Prowl
```

#### Focus

**Bash focus** (`Bash F`) — Test in beta: Shifts into Bear Form first.
```
#showtooltip Bash
/cast [noform:1] Bear Form; [@focus, harm, exists][harm] Bash
```

### Druid — Restoration

#### Mouseover healing / utility

**Healing Touch** (`HTouch`)
```
#showtooltip Healing Touch
/cast [@mouseover, help, exists][help][@player] Healing Touch
```

**Regrowth** (`Regrowth`) — Level 12.
```
#showtooltip Regrowth
/cast [@mouseover, help, exists][help][@player] Regrowth
```

**Rejuvenation** (`Rejuv`) — Level 4.
```
#showtooltip Rejuvenation
/cast [@mouseover, help, exists][help][@player] Rejuvenation
```

**Wild Growth** (`WildGrowth`) — Level 50. Heals the target and their party.
```
#showtooltip Wild Growth
/cast [@mouseover, help, exists][help][@player] Wild Growth
```

**Tranquility** (`Tranquility`) — Level 30. Channelled: keep still.
```
#showtooltip Tranquility
/cast Tranquility
```

**Rejuvenation / Regrowth: mouseover** (`RejuRegrMous`) — Both HoTs.
```
#showtooltip
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Regrowth; [@mouseover,help,nodead][help,nodead][@player] Rejuvenation
```

**Instant heals on the move** (`InstaHealsMove`) — Drops form, then heals. Swiftmend and Wild Growth are talents.
```
#showtooltip Rejuvenation
/cancelform
/cast [mod:shift,@mouseover,help,nodead][mod:shift,@player] Swiftmend; [mod:ctrl,@mouseover,help,nodead][mod:ctrl,@player] Wild Growth; [@mouseover,help,nodead][@player] Rejuvenation
```

**Nature's Swiftness into a heal** (`NatSwiIntHea`) — Instant emergency heal. If Nature's Swiftness is on cooldown the macro may stop there; keep your normal heals bound too.
```
#showtooltip Nature's Swiftness
/cancelform
/cast Nature's Swiftness
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Regrowth; [@mouseover,help,nodead][help,nodead][@player] Healing Touch
```

**Rejuvenation, then Swiftmend** (`RejuvThenSwift`) — Two presses, burst heal.
```
#showtooltip
/castsequence [help,nodead][@player] reset=target/6 Rejuvenation, Swiftmend
```

**Tranquility, Shift to cancel** (`TranShifCanc`) — Spam-safe channel.
```
#showtooltip Tranquility
/stopcasting [mod:shift]
/stopmacro [mod:shift]
/cancelform
/cast [nochanneling:Tranquility] Tranquility
```

## Shaman

### Shaman — General (all specs)

#### Damage / offensive

**Earth Shock (interrupt)** (`EShock`) — Clears your current cast first so the interrupt fires instantly.
```
#showtooltip Earth Shock
/stopcasting
/cast [harm] Earth Shock
```

#### Mouseover healing / utility

**Healing Wave** (`HWave`)
```
#showtooltip Healing Wave
/cast [@mouseover, help, exists][help][@player] Healing Wave
```

**Lesser Healing Wave** (`LHWave`)
```
#showtooltip Lesser Healing Wave
/cast [@mouseover, help, exists][help][@player] Lesser Healing Wave
```

**Chain Heal** (`ChainHeal`)
```
#showtooltip Chain Heal
/cast [@mouseover, help, exists][help][@player] Chain Heal
```

**Ancestral Spirit** (`AncSpirit`)
```
#showtooltip Ancestral Spirit
/cast [@mouseover, help, exists][help][@player] Ancestral Spirit
```

#### Cleanse / dispel

**Cure Poison** (`CurePoison`)
```
#showtooltip Cure Poison
/cast [@mouseover, help, exists][help][@player] Cure Poison
```

**Cure Disease** (`CureDisease`)
```
#showtooltip Cure Disease
/cast [@mouseover, help, exists][help][@player] Cure Disease
```

#### Buffs

**Water Walking** (`WaterWalk`)
```
#showtooltip Water Walking
/cast [@mouseover, help, exists][help][@player] Water Walking
```

**Water Breathing** (`WaterBreath`)
```
#showtooltip Water Breathing
/cast [@mouseover, help, exists][help][@player] Water Breathing
```

**Totem sets and recall** (`TotemSetsRecal`) — Drop a whole set; Shift recalls. Set up the Totem Bar first. Sources disagree on which key gets which set.
```
#showtooltip [mod:ctrl] Call of the Ancestors; [mod:alt] Call of the Spirits; [mod:shift] Totemic Recall; Call of the Elements
/cast [mod:ctrl] Call of the Ancestors; [mod:alt] Call of the Spirits; [mod:shift] Totemic Recall; Call of the Elements
```

**Heal friend or bolt enemy** (`HeaFriBolEne`) — One key that reads your target. Alt heals you.
```
#showtooltip
/cast [mod:alt,@player] Healing Wave; [help,nodead] Healing Wave; [harm,nodead] Lightning Bolt; [@player] Healing Wave
```

#### Panic / defensive

**Self Lesser Healing Wave** (`SelfLHWave`)
```
#showtooltip Lesser Healing Wave
/cast [@player] Lesser Healing Wave
```

**Ghost Wolf (no cancel)** (`GhostWolf`)
```
#showtooltip Ghost Wolf
/cast [noform] Ghost Wolf
```

#### Class QoL

**Totems: melee group (press 4x)** (`MeleeTotems`)
```
#showtooltip Strength of Earth Totem
/castsequence reset=combat Strength of Earth Totem, Windfury Totem, Searing Totem, Mana Spring Totem
```

**Totems: caster group (press 4x)** (`CasterTotems`) — Swap Grace of Air for Tranquil Air if you prefer.
```
#showtooltip Stoneskin Totem
/castsequence reset=combat Stoneskin Totem, Grace of Air Totem, Searing Totem, Mana Spring Totem
```

**Interrupt: focus, mouseover, target** (`IntFocMouTar`) — The one every Shaman needs.
```
#showtooltip Earth Shock
/stopcasting
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Earth Shock
```

**Three shocks, one key** (`ThreShocOneKey`) — Earth; Shift Flame; Ctrl Frost.
```
#showtooltip [mod:shift] Flame Shock; [mod:ctrl] Frost Shock; Earth Shock
/cast [mod:shift] Flame Shock; [mod:ctrl] Frost Shock; Earth Shock
```

**Purge: mouseover or focus** (`PurgMousFocu`) — Strip buffs without retargeting.
```
#showtooltip Purge
/cast [@mouseover,harm,nodead][@focus,harm,nodead][] Purge
```

**Defensive totem key** (`DefensTotemKey`) — Grounding; Shift Tremor; Ctrl Earthbind; Alt Stoneclaw.
```
#showtooltip Grounding Totem
/cast [mod:shift] Tremor Totem; [mod:ctrl] Earthbind Totem; [mod:alt] Stoneclaw Totem; Grounding Totem
```

#### Focus

**Earth Shock interrupt on focus** (`EShock F`) — Clears your current cast first so the interrupt fires instantly.
```
#showtooltip Earth Shock
/stopcasting
/cast [@focus, harm, exists][harm] Earth Shock
```

**Purge focus** (`Purge F`)
```
#showtooltip Purge
/cast [@focus, harm, exists][harm] Purge
```

### Shaman — Elemental

#### Damage / offensive

**Flame Shock > Lava Burst** (`Flame>Lava`) — Opener: Flame Shock, then the boosted Lava Burst.
```
#showtooltip Flame Shock
/castsequence [harm] reset=target/12 Flame Shock, Lava Burst
```

**Elemental Mastery + Chain Lightning** (`EleMastery+CL`) — Test in beta: Elemental Mastery was not seen in the Forever beta talent tree. While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Chain Lightning
/cast Elemental Mastery
/cast [harm] Chain Lightning
```

**Elemental Mastery + Lightning Bolt** (`EleMastery+LB`) — Test in beta: Elemental Mastery was not seen in the Forever beta talent tree. While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Lightning Bolt
/cast Elemental Mastery
/cast [harm] Lightning Bolt
```

**Lightning Bolt, Shift Chain** (`LigBolShiCha`) — Both nukes on one key.
```
#showtooltip [mod:shift] Chain Lightning; Lightning Bolt
/cast [mod:shift] Chain Lightning; Lightning Bolt
```

**Opener sequence** (`OpenerSequence`) — Totem, Flame Shock, then Bolt.
```
#showtooltip
/castsequence reset=combat/20 Searing Totem, Flame Shock, Lightning Bolt
```

**Lightning Bolt: assist** (`LightBoltAssis`) — Bolts your target, or your friend's target.
```
#showtooltip Lightning Bolt
/cast [harm,nodead][@targettarget,harm,nodead] Lightning Bolt
```

**Trinkets, racial, Bolt** (`TrinkRaciaBolt`) — Burst on one press. The racial line for the other race errors; delete it.
```
#showtooltip Lightning Bolt
/use 13
/use 14
/cast Berserking
/cast Blood Fury
/cast Lightning Bolt
```

**Nature's Swiftness nuke or heal** (`NatSwiNukHea`) — Instant bolt; Shift Chain; Alt heals you. Needs the Nature's Swiftness talent.
```
#showtooltip Nature's Swiftness
/cast Nature's Swiftness
/cast [mod:alt,@player] Healing Wave; [mod:shift,harm,nodead] Chain Lightning; [harm,nodead] Lightning Bolt
```

#### Buffs

**Fire totems and Fire Nova** (`FirTotFirNov`) — Nova; Shift Searing; Ctrl Magma. Fire Nova needs an active fire totem.
```
#showtooltip Fire Nova
/cast [mod:shift] Searing Totem; [mod:ctrl] Magma Totem; Fire Nova
```

### Shaman — Enhancement

#### Damage / offensive

**Stormstrike** (`Stormstrike`) — Starts auto-attack too. In Forever it boosts only your NEXT Lightning Bolt, Chain Lightning or Earth Shock, so follow up with one.
```
#showtooltip Stormstrike
/startattack [harm]
/cast [harm] Stormstrike
```

**Stormstrike → Earth Shock** (`StorEartShoc`) — Two presses, one key.
```
#showtooltip
/startattack
/castsequence reset=combat/target/12 Stormstrike, Earth Shock
```

**Stormstrike follow-up chooser** (`StorFollUpChoo`) — Earth Shock; Shift Bolt; Ctrl Chain Lightning.
```
#showtooltip [mod:shift] Lightning Bolt; [mod:ctrl] Chain Lightning; Earth Shock
/cast [mod:shift] Lightning Bolt; [mod:ctrl] Chain Lightning; Earth Shock
```

**Flame Shock → Earth Shock** (`FlaShoEarSho`) — Burn first, then shock.
```
#showtooltip
/startattack [harm]
/castsequence reset=combat/target/12 Flame Shock, Earth Shock
```

**Burst opener** (`BurstOpener`) — Trinkets, Rage, racial, Stormstrike. The racial line for the other race errors; delete it. If a press stalls on Rage's global cooldown, press again.
```
#showtooltip Rage of the Farseer
/startattack
/use 13
/use 14
/cast Rage of the Farseer
/cast Berserking
/cast Blood Fury
/cast Stormstrike
```

#### Buffs

**Windfury Weapon + Lightning Shield refresh** (`WF+LSRefresh`) — Press twice to reapply both buffs; resets after 2 sec so it doesn't get stuck mid-sequence.
```
#showtooltip Lightning Shield
/castsequence reset=2 Lightning Shield, Windfury Weapon
```

**Rockbiter Weapon** (`Rockbiter`) — Reapply the weapon buff in one press.
```
#showtooltip Rockbiter Weapon
/cast Rockbiter Weapon
```

**Weapon imbue selector** (`WeapImbuSele`) — One key for all four imbues. Sources are unsure about /use 16. Remove it if the imbue applies without it.
```
#showtooltip [mod:alt] Rockbiter Weapon; [mod:ctrl] Frostbrand Weapon; [mod:shift] Flametongue Weapon; Windfury Weapon
/cast [mod:alt] Rockbiter Weapon; [mod:ctrl] Frostbrand Weapon; [mod:shift] Flametongue Weapon; Windfury Weapon
/use 16
```

**Melee totem sequence** (`MeleToteSequ`) — Strength, Windfury, Mana Spring in order. With Windfury Weapon on your main hand you get no Windfury Totem bonus yourself; keep it only for the group.
```
#showtooltip
/castsequence reset=combat/60 Strength of Earth Totem, Windfury Totem, Mana Spring Totem
```

### Shaman — Restoration

#### Damage / offensive

**Nature's Swiftness heal** (`NaturSwiftHeal`) — Instant big heal; Shift for Chain Heal. If Nature's Swiftness is on cooldown, the heal casts at normal speed.
```
#showtooltip Healing Wave
/cast Nature's Swiftness
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Chain Heal; [@mouseover,help,nodead][help,nodead][@player] Healing Wave
```

#### Mouseover healing / utility

**Riptide** (`Riptide`) — New in Forever. Instant heal + HoT that boosts your next Chain Heal.
```
#showtooltip Riptide
/cast [@mouseover, help, exists][help][@player] Riptide
```

**Riptide → Chain Heal** (`RiptiChainHeal`) — Set up the stronger Chain Heal.
```
#showtooltip
/castsequence [@mouseover,help,nodead][help,nodead] reset=10 Riptide, Chain Heal
```

#### Buffs

**Water totem selector** (`WateToteSele`) — Healing Stream; Shift Mana Spring; Ctrl Mana Tide. Mana Tide Totem is a talent.
```
#showtooltip Healing Stream Totem
/cast [mod:shift] Mana Spring Totem; [mod:ctrl] Mana Tide Totem; Healing Stream Totem
```

**Shield switcher** (`ShieldSwitcher`) — Lightning Shield; Shift Water Shield. Water Shield is a talent.
```
#showtooltip [mod:shift] Water Shield; Lightning Shield
/cast [mod:shift] Water Shield; Lightning Shield
```

#### Class QoL

**Cure Poison / Disease** (`CurePoisoDisea`) — Shift swaps the cure.
```
#showtooltip [mod:shift] Cure Disease; Cure Poison
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Cure Disease; [@mouseover,help,nodead][help,nodead][@player] Cure Poison
```

## Hunter

### Hunter — General (all specs)

#### Damage / offensive

**Hunter's Mark + send pet (opener)** (`HMark+Pet`) — One press marks the target and sends the pet in.
```
#showtooltip Hunter's Mark
/petattack [harm]
/cast [harm] Hunter's Mark
```

**Volley at cursor** (`Volley`) — Forever removed Volley's cooldown, so it's a real AoE button now. Drops at your mouse cursor, no targeting circle.
```
#showtooltip Volley
/cast [@cursor] Volley
```

**Raptor Strike** (`Raptor`) — Queues on your next swing and turns on auto-attack.
```
#showtooltip Raptor Strike
/startattack [harm]
/cast [harm] Raptor Strike
```

**Wing Clip** (`WingClip`) — Wing Clip alone, for when you only want the slow.
```
#showtooltip Wing Clip
/cast [harm] Wing Clip
```

**Raptor Strike + Wing Clip** (`Raptor+Clip`) — Raptor Strike (on your next swing, no global cooldown) and Wing Clip on one button. Split in 0.56.1 because a macro can stop at the first spell it can't cast, put back at the owner's request. If Wing Clip never goes off while Raptor Strike is on cooldown, use the two single buttons.
```
#showtooltip Raptor Strike
/startattack [harm]
/cast [harm] Raptor Strike
/cast [harm] Wing Clip
```

**Serpent Sting** (`Serpent`) — Serpent Sting on your target.
```
#showtooltip Serpent Sting
/cast [harm] Serpent Sting
```

**Mark, Serpent Sting, Arcane Shot** (`MaSeStArSh`) — Opener in three presses.
```
#showtooltip
/targetenemy [noexists][dead][help]
/castsequence reset=target/8 Hunter's Mark, Serpent Sting, Arcane Shot
/petattack
/cast !Auto Shot
```

#### Wand / auto-attack

**Auto Shot (spam-safe)** (`AutoShot`) — Hunter exception: ! stops Auto Shot toggling off. Unlike wand Shoot, it works here.
```
#showtooltip 18
/cast [@targettarget, harm, exists][harm] !Auto Shot
```

#### Buffs

**Aspect: Hawk in combat, Cheetah out** (`AspectHawk`)
```
#showtooltip Aspect of the Hawk
/cast [combat] Aspect of the Hawk; Aspect of the Cheetah
```

**Aspect: Hawk in combat, Pack out** (`HawkPack`) — Pack also speeds up your group, so it suits a party on the move.
```
#showtooltip Aspect of the Hawk
/cast [combat] Aspect of the Hawk; Aspect of the Pack
```

**Aspect of the Monkey** (`AspMonkey`) — Always Monkey (no Hawk / Cheetah swap).
```
#showtooltip Aspect of the Monkey
/cast Aspect of the Monkey
```

**Aspect of the Hawk** (`AspHawk`) — Always Hawk, also out of combat.
```
#showtooltip Aspect of the Hawk
/cast Aspect of the Hawk
```

#### Panic / defensive

**Feign Death (clean)** (`FeignDeath`) — Calls the pet back and stops attacking first, so the pet doesn't keep mobs on you.
```
#showtooltip Feign Death
/petfollow
/stopattack
/cast Feign Death
```

**Deterrence plus Monkey** (`DeterPlusMonke`) — Dodge up both ways. Deterrence is a talent.
```
#showtooltip Deterrence
/cast Deterrence
/cast !Aspect of the Monkey
```

#### Class QoL

**Pet attack mouseover / TT** (`PetAtkMOTT`) — Mouseover first, then your target's target, then your target. No #showtooltip: /petattack is not a spell, so it would show a red ?. Pick the icon yourself in the macro window: the claw icon from the pet bar's Attack button (Ability_GhoulFrenzy).
```
/petattack [@mouseover, harm, exists][@targettarget, harm, exists][harm]
```

**Pet attack / Shift = follow** (`PetAtkShift`) — Press to send the pet (mouseover first); Shift+press calls it back. No #showtooltip: /petattack is not a spell, so it would show a red ?. Pick the icon yourself in the macro window: the claw icon from the pet bar's Attack button (Ability_GhoulFrenzy).
```
/petfollow [mod:shift]
/petattack [nomod:shift, @mouseover, harm, exists][nomod:shift, harm]
```

**Pet follow (come back)** (`PetFollow`) — Calls the pet back to you. No #showtooltip: /petattack is not a spell, so it would show a red ?. Pick the icon yourself in the macro window: the claw icon from the pet bar's Attack button (Ability_GhoulFrenzy).
```
/petfollow
```

**Call / Revive / Mend (one button)** (`PetMend`)
```
#showtooltip Mend Pet
/cast [nopet] Call Pet; [@pet, dead] Revive Pet; Mend Pet
```

**Feed Pet** (`FeedPet`) — Swap food item for your pet's diet.
```
#showtooltip Feed Pet
/cast Feed Pet
/use Tough Jerky
```

**Freezing / Frost Trap** (`FreezFrostTrap`) — Stops your attacks and the pet so the trap holds. Stops attacking and parks the pet.
```
#showtooltip [mod:shift] Frost Trap; Freezing Trap
/stopcasting
/stopattack [nomod]
/petstay [nomod,@pettarget,harm]
/petpassive [nomod,@pettarget,harm]
/cast [mod:shift] Frost Trap; Freezing Trap
```

**Scatter Shot, then Freezing Trap** (`ScShThFrTr`) — Two presses to lock someone down. Scatter Shot is a talent.
```
#showtooltip
/petpassive [@pettarget,harm]
/castsequence reset=6 Scatter Shot, Freezing Trap
```

**Concussive Shot / Wing Clip** (`ConShoWinCli`) — Slow at range; Ctrl in melee.
```
#showtooltip Concussive Shot
/cast [mod:shift,@mouseover,harm,nodead] Concussive Shot; [mod:ctrl] Wing Clip; Concussive Shot
```

**Scare Beast: focus or mouseover** (`ScaBeaFocMou`) — Fear a beast you are not targeting.
```
#showtooltip Scare Beast
/cast [@focus,harm,nodead][@mouseover,harm,nodead][] Scare Beast
```

**Tranquilizing Shot: mouseover** (`TranqShotMouse`) — Strip enrage on what you hover.
```
#showtooltip Tranquilizing Shot
/cast [@mouseover,harm,nodead][] Tranquilizing Shot
```

**Distracting Shot: mouseover** (`DistrShotMouse`) — Pull an enemy off someone.
```
#showtooltip Distracting Shot
/cast [@mouseover,harm,nodead][] Distracting Shot
```

**Flare at your cursor** (`FlareAtCursor`) — Instant placement.
```
#showtooltip Flare
/cast [@cursor] Flare
```

**Aspect swap on modifiers** (`AspecSwapModif`) — Hawk, with Cheetah, Monkey and Pack.
```
#showtooltip
/cancelaura [nomod] Aspect of the Cheetah
/cast [mod:shift] !Aspect of the Cheetah; [mod:ctrl] !Aspect of the Monkey; [mod:alt] !Aspect of the Pack; !Aspect of the Hawk
```

**Feed Pet out of combat** (`FeedPetOutComb`) — Feed with one press. Replace the food name with yours.
```
#showtooltip Feed Pet
/cast [pet,nocombat] Feed Pet
/use [pet,nocombat] Chunk of Boar Meat
```

#### Focus

**Hunter's Mark focus** (`HMark F`)
```
#showtooltip Hunter's Mark
/cast [@focus, harm, exists][harm] Hunter's Mark
```

**Concussive Shot focus** (`ConcShot F`)
```
#showtooltip Concussive Shot
/cast [@focus, harm, exists][harm] Concussive Shot
```

### Hunter — Beast Mastery

#### Damage / offensive

**Bestial Wrath + Rapid Fire burst** (`BW+RapidFire`) — While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Bestial Wrath
/cast Bestial Wrath
/cast Rapid Fire
```

**Intimidation + pet attack** (`Intim+Pet`) — Intimidation only fires on the pet's next hit, so this sends the pet in too.
```
#showtooltip Intimidation
/petattack [harm]
/cast Intimidation
```

**Bestial Wrath burst** (`BestWratBurs`) — Pet in, trinket, Bestial Wrath; Shift adds Rapid Fire. Uses your top trinket on the first press.
```
#showtooltip Bestial Wrath
/petattack
/use 13
/cast [mod:shift] Rapid Fire
/cast Bestial Wrath
```

**Arcane Shot / Summon Hawk** (`ArcShoSumHaw`) — Shot; Shift or Ctrl for the hawk.
```
#showtooltip
/cast [mod:ctrl,@mouseover,harm,nodead] Summon Hawk; [mod:shift] Summon Hawk; Arcane Shot
/cast !Auto Shot
```

#### Class QoL

**One-key pet care** (`OneKeyPetCare`) — Call, heal or revive, whichever applies.
```
#showtooltip
/cast [@pet,dead][mod:shift] Revive Pet; [nopet] Call Pet; Mend Pet
```

**Pet attack / recall** (`PetAttacRecal`) — Send it in; Shift passive and back.
```
/petattack [nomod:shift,harm,nodead]
/petpassive [mod:shift]
/petfollow [mod:shift]
```

**Mend Pet without retargeting** (`MenPetWitRet`) — Heal the pet, keep your target.
```
#showtooltip Mend Pet
/cast [@pet,exists,nodead] Mend Pet
```

### Hunter — Marksmanship

#### Damage / offensive

**Aimed Shot / Multi-Shot** (`AimShoMulSho`) — Big shot; Shift for the AoE one.
```
#showtooltip
/cast [mod:shift] Multi-Shot; [mod:ctrl,@mouseover,harm,nodead] Multi-Shot; Aimed Shot
/cast !Auto Shot
```

**Sniper Shot with Auto Shot** (`SniShoAutSho`) — Sniper Shot, mouseover with Shift. Sniper Shot is a talent.
```
#showtooltip Sniper Shot
/cast [mod:shift,@mouseover,harm,nodead][] Sniper Shot
/cast !Auto Shot
```

**Serpent Sting: mouseover with Shift** (`SerStiMouShi`) — Spread the sting.
```
#showtooltip Serpent Sting
/cast [mod:shift,@mouseover,harm,nodead] Serpent Sting; Serpent Sting
/cast !Auto Shot
```

**Rapid Fire burst** (`RapidFireBurst`) — Both trinkets and Rapid Fire. Remove the /use lines to keep trinkets separate.
```
#showtooltip Rapid Fire
/use 13
/use 14
/cast Rapid Fire
/cast !Auto Shot
```

#### Focus

**Scatter Shot focus** (`ScatterShot F`)
```
#showtooltip Scatter Shot
/cast [@focus, harm, exists][harm] Scatter Shot
```

### Hunter — Survival

#### Damage / offensive

**Raptor Strike** (`SurvRaptor`) — Test in beta: Queues on your next swing and turns on auto-attack.
```
#showtooltip Raptor Strike
/startattack [harm]
/cast [harm] Raptor Strike
```

**Mongoose Bite** (`Mongoose`) — Test in beta: Only usable after you dodge; its own button, since a macro stops at the first spell it can't cast.
```
#showtooltip Mongoose Bite
/cast [harm] Mongoose Bite
```

**Strider Kick** (`StriderKick`) — Test in beta: Survival talent (level 30); its own button for the same reason.
```
#showtooltip Strider Kick
/cast [harm] Strider Kick
```

**Lacerate with melee** (`LacerateMelee`) — Bleed and swing. Lacerate is a talent.
```
#showtooltip Lacerate
/startattack
/cast Lacerate
```

**Melee aspects on one key** (`MeleAspeOneKey`) — Monkey, with Beast, Hawk and Cheetah on modifiers.
```
#showtooltip
/cast [mod:shift] !Aspect of the Beast; [mod:ctrl] !Aspect of the Hawk; [mod:alt] !Aspect of the Cheetah; !Aspect of the Monkey
```

#### Class QoL

**Immolation / Explosive Trap** (`ImmolExploTrap`) — Single target or AoE trap.
```
#showtooltip
/cast [mod:shift] Explosive Trap; Immolation Trap
```

## Paladin

### Paladin — General (all specs)

#### Damage / offensive

**Holy Strike + auto-attack** (`HStrike`) — New baseline strike in Forever (level 6, 12 sec cooldown).
```
#showtooltip Holy Strike
/startattack [harm]
/cast [harm] Holy Strike
```

**Judgement + Holy Strike** (`Judge+HS`) — Test in beta: Judgement first, Holy Strike after, one button. Works if Judgement doesn't use the global cooldown (a macro stops after the first spell that does); if Holy Strike never fires after Judgement, tell me.
```
#showtooltip Judgement
/startattack [harm]
/cast [harm] Judgement
/cast [harm] Holy Strike
```

**Hammer of Justice** (`HoJ`) — Stuns whatever's under your mouse without changing your target; falls back to your target if nothing's under the mouse.
```
#showtooltip Hammer of Justice
/cast [@mouseover, harm, exists][harm] Hammer of Justice
```

#### Mouseover healing / utility

**Holy Light** (`HL`)
```
#showtooltip Holy Light
/cast [@mouseover, help, exists][help][@player] Holy Light
```

**Flash of Light** (`FoL`)
```
#showtooltip Flash of Light
/cast [@mouseover, help, exists][help][@player] Flash of Light
```

**Lay on Hands** (`LoH`)
```
#showtooltip Lay on Hands
/cast [@mouseover, help, exists][help][@player] Lay on Hands
```

**Blessing of Protection** (`BoP`)
```
#showtooltip Blessing of Protection
/cast [@mouseover, help, exists][help][@player] Blessing of Protection
```

**Blessing of Freedom** (`BoF`)
```
#showtooltip Blessing of Freedom
/cast [@mouseover, help, exists][help][@player] Blessing of Freedom
```

**Redemption** (`Rez`)
```
#showtooltip Redemption
/cast [@mouseover, help, exists][help][@player] Redemption
```

#### Cleanse / dispel

**Cleanse** (`Cleanse`)
```
#showtooltip Cleanse
/cast [@mouseover, help, exists][help][@player] Cleanse
```

**Purify** (`Purify`)
```
#showtooltip Purify
/cast [@mouseover, help, exists][help][@player] Purify
```

**Blessing of Protection: mouseover** (`BlesProtMous`) — Save who you hover; Alt for yourself. Shift/Alt keys only work if they are not already bound to something else.
```
#showtooltip Blessing of Protection
/stopcasting
/cast [mod:alt,@player][@mouseover,help,nodead][help,nodead][@player] Blessing of Protection
```

**Blessing of Freedom: self on Alt** (`BleFreSelAlt`) — Break roots and snares. Shift/Alt keys only work if they are not already bound to something else.
```
#showtooltip Blessing of Freedom
/cast [mod:alt,@player][@mouseover,help,nodead][help,nodead][@player] Blessing of Freedom
```

**Lay on Hands: mouseover or yourself** (`LayHanMouYou`) — Full emergency heal. Drains all your mana.
```
#showtooltip Lay on Hands
/cast [mod:alt,@player][@mouseover,help,nodead][help,nodead][@player] Lay on Hands
```

#### Buffs

**Blessing of Might** (`BoM`)
```
#showtooltip Blessing of Might
/cast [@mouseover, help, exists][help][@player] Blessing of Might
```

**Blessing of Wisdom** (`BoW`)
```
#showtooltip Blessing of Wisdom
/cast [@mouseover, help, exists][help][@player] Blessing of Wisdom
```

**Blessing of Salvation** (`Salv`)
```
#showtooltip Blessing of Salvation
/cast [@mouseover, help, exists][help][@player] Blessing of Salvation
```

**Blessing of Light** (`BoL`)
```
#showtooltip Blessing of Light
/cast [@mouseover, help, exists][help][@player] Blessing of Light
```

**Greater Blessing of Might** (`GBoM`)
```
#showtooltip Greater Blessing of Might
/cast [@mouseover, help, exists][help][@player] Greater Blessing of Might
```

**Greater Blessing of Wisdom** (`GBoW`)
```
#showtooltip Greater Blessing of Wisdom
/cast [@mouseover, help, exists][help][@player] Greater Blessing of Wisdom
```

**Blessing of Kings** (`BoK`) — Class spell at level 20 in Forever (was a Protection talent).
```
#showtooltip Blessing of Kings
/cast [@mouseover, help, exists][help][@player] Blessing of Kings
```

**Might / Wisdom / Kings** (`MighWisdKing`) — One key, three blessings.
```
#showtooltip
/cast [mod:shift,@mouseover,help,nodead][mod:shift] Blessing of Wisdom; [mod:ctrl,@mouseover,help,nodead][mod:ctrl] Blessing of Kings; [@mouseover,help,nodead][] Blessing of Might
```

#### Panic / defensive

**Divine Shield (press again to cancel)** (`Bubble`) — First press bubbles, second press cancels it early.
```
#showtooltip Divine Shield
/cancelaura Divine Shield
/cast Divine Shield
```

**Lay on Hands self** (`LoH me`)
```
#showtooltip Lay on Hands
/cast [@player] Lay on Hands
```

**Blessing of Protection self (press again to cancel)** (`BoP me`) — BoP stops you from attacking, so the second press removes it.
```
#showtooltip Blessing of Protection
/cancelaura Blessing of Protection
/cast [@player] Blessing of Protection
```

#### Class QoL

**Divine Intervention** (`DI`)
```
#showtooltip Divine Intervention
/cast [@mouseover, help, exists][help][@player] Divine Intervention
```

**Auras on one button** (`Auras`) — Plain click: Devotion. Shift: Concentration. Ctrl: Retribution.
```
#showtooltip [mod:shift] Concentration Aura; [mod:ctrl] Retribution Aura; Devotion Aura
/cast [mod:shift] Concentration Aura; [mod:ctrl] Retribution Aura; Devotion Aura
```

**Hammer of Justice: mouseover with Shift** (`HamJusMouShi`) — Stun, dismounting first.
```
#showtooltip Hammer of Justice
/dismount
/stopcasting
/cast [mod:shift,@mouseover,harm,nodead][harm,nodead] Hammer of Justice
```

**Repentance: three target choices** (`RepThrTarCho`) — Shift mouseover, Alt target of target. Repentance is a talent; Humanoids only.
```
#showtooltip Repentance
/cast [mod:shift,@mouseover,harm,nodead][mod:alt,@targettarget,harm,nodead][harm,nodead] Repentance
```

**Seal picker for PvP** (`SealPickerPvP`) — Command, with Justice, Light and Wisdom on modifiers.
```
#showtooltip [mod:shift] Seal of Justice; [mod:ctrl] Seal of Light; [mod:alt] Seal of Wisdom; Seal of Command
/cast [mod:shift] Seal of Justice; [mod:ctrl] Seal of Light; [mod:alt] Seal of Wisdom; Seal of Command
```

#### Focus

**Hammer of Justice focus** (`HoJ F`)
```
#showtooltip Hammer of Justice
/cast [@focus, harm, exists][harm] Hammer of Justice
```

**Turn Undead focus** (`TU F`)
```
#showtooltip Turn Undead
/cast [@focus, harm, exists][harm] Turn Undead
```

### Paladin — Holy

#### Mouseover healing / utility

**Holy Shock (friend or foe)** (`HShock`) — Heals a friendly mouseover/target, damages an enemy one.
```
#showtooltip Holy Shock
/cast [@mouseover, exists][exists][@player] Holy Shock
```

**Holy Light / Flash of Light: mouseover** (`HoLiFlLiMo`) — Big heal; Shift for the quick one.
```
#showtooltip
/cast [mod:shift,@mouseover,help,nodead][mod:shift,help,nodead][mod:shift,@player] Flash of Light; [@mouseover,help,nodead][help,nodead][@player] Holy Light
```

**Holy Shock: friend or foe** (`HolShoFriFoe`) — Heals a friend, hurts an enemy.
```
#showtooltip Holy Shock
/cast [mod:alt,@player][@mouseover,exists,nodead][exists,nodead][@player] Holy Shock
```

**Light's Vigil, then Holy Shock** (`LiViThHoSh`) — Place the Vigil; Shift to set it off.
```
#showtooltip [mod:shift] Holy Shock; Light's Vigil
/cast [mod:shift,@mouseover,exists,nodead][mod:shift,exists,nodead] Holy Shock; [@mouseover,help,nodead][help,nodead][@player] Light's Vigil
```

**Divine Favor heal** (`DivinFavorHeal`) — Guaranteed-crit heal; Shift for Flash of Light. If Divine Favor is on cooldown the macro may stop before the heal; keep your normal heal bound too.
```
#showtooltip [mod:shift] Flash of Light; Holy Light
/cast Divine Favor
/cast [mod:shift,@mouseover,help,nodead][mod:shift] Flash of Light; [@mouseover,help,nodead][help,nodead][@player] Holy Light
```

#### Cleanse / dispel

**Cleanse: mouseover** (`CleansMouseo`) — Dispel what you hover; Alt for yourself.
```
#showtooltip Cleanse
/cast [mod:alt,@player][@mouseover,help,nodead][help,nodead][@player] Cleanse
```

### Paladin — Protection

#### Damage / offensive

**Judgement taunt (mouseover)** (`Judge@`) — With Seal of Fury active, Judgement taunts (10 yd). Hover a loose mob to pull it off the healer without changing target.
```
#showtooltip Judgement
/cast [@mouseover, harm, nodead][harm] Judgement
```

**Judgement: mouseover** (`JudgemMouseo`) — Judge or taunt what you hover. With Shift, if Swift Judgement is on cooldown the macro may stop there.
```
#showtooltip Judgement
/cast [mod:shift] Swift Judgement
/cast [@mouseover,harm,nodead][] Judgement
```

**Consecration with auto-attack** (`ConseAutoAttac`) — Ground damage and swing together.
```
#showtooltip Consecration
/startattack
/cast Consecration
```

**Righteous Fury on / off** (`RighteFuryOff`) — Press to apply; Shift to cancel.
```
#showtooltip Righteous Fury
/cast [nomod:shift] Righteous Fury
/stopmacro [nomod:shift]
/cancelaura Righteous Fury
```

**Seal that fits your gear** (`SeaThaFitGea`) — Fury with a shield, Righteousness without.
```
#showtooltip
/cast [equipped:Shields] Seal of Fury; Seal of Righteousness
```

#### Buffs

**Blessing of Sanctuary** (`Sanc`)
```
#showtooltip Blessing of Sanctuary
/cast [@mouseover, help, exists][help][@player] Blessing of Sanctuary
```

#### Panic / defensive

**Templar's Bulwark / Divine Protection** (`TemBulDivPro`) — Big absorb; Shift for Divine Protection.
```
#showtooltip [mod:shift] Divine Protection; Templar's Bulwark
/cast [mod:shift] Divine Protection; Templar's Bulwark
```

#### Focus

**Judgement taunt on focus** (`Judge F`) — With Seal of Fury: taunt your focus (e.g. the add you're watching).
```
#showtooltip Judgement
/cast [@focus, harm, exists][harm] Judgement
```

### Paladin — Retribution

#### Damage / offensive

**Crusader, Judgement, Command opener** (`CruJudComOpe`) — Three presses open the fight.
```
#showtooltip
/castsequence reset=10 Seal of the Crusader, Judgement, Seal of Command
/startattack
```

**Holy Strike / Hammer of Wrath** (`HolStrHamWra`) — Strike; Shift for the finisher.
```
#showtooltip [mod:shift] Hammer of Wrath; Holy Strike
/startattack
/cast [mod:shift] Hammer of Wrath; Holy Strike
```

**Exorcism / Turn Undead** (`ExorcTurnUndea`) — Nuke; Shift to fear. Only works on Undead and Demons.
```
#showtooltip [mod:shift] Turn Undead; Exorcism
/cast [mod:shift,harm,nodead] Turn Undead; [harm,nodead] Exorcism
```

#### Class QoL

**Seal swap: Command <> Righteousness** (`Twist`) — Test in beta: with the Twist of Light talent, switching seals lets your next swing also apply the old seal. Swap between swings.
```
#showtooltip
/castsequence Seal of Command, Seal of Righteousness
```

#### Focus

**Repentance focus** (`Repent F`)
```
#showtooltip Repentance
/cast [@focus, harm, exists][harm] Repentance
```

## Warrior

### Warrior — General (all specs)

#### Damage / offensive

**Victory Rush** (`VR`) — New in Forever (level 20). Free, any stance, heals 10% of your max health. Only after a kill that gives XP (20 sec). Its own button: Forever macros can't fall through to another spell.
```
#showtooltip Victory Rush
/startattack [harm]
/cast [harm] Victory Rush
```

**Heroic Strike / Cleave (Shift)** (`HS/Cleave`) — Click: Heroic Strike. Shift-click: Cleave (level 20).
```
#showtooltip [mod:shift] Cleave; Heroic Strike
/startattack [harm]
/cast [mod:shift, harm] Cleave; [harm] Heroic Strike
```

**Hamstring** (`Ham`)
```
#showtooltip Hamstring
/startattack [harm]
/cast [harm] Hamstring
```

**Slam** (`Slam`) — Level 20 in Forever.
```
#showtooltip Slam
/startattack [harm]
/cast [harm] Slam
```

**Execute** (`Exe`) — Level 24. Target under 20% health; Battle or Berserker Stance.
```
#showtooltip Execute
/startattack [harm]
/cast [harm] Execute
```

**Overpower (to Battle)** (`OP`)
```
#showtooltip Overpower
/startattack [harm]
/cast [nostance:1] Battle Stance; [@targettarget, harm, exists][harm] Overpower
```

**Interrupt (Pummel / Shield Bash)** (`Kick`) — Pummel in Berserker Stance (level 38), Shield Bash in Battle or Defensive (needs a shield). No stance swap: use the stance dance.
```
#showtooltip
/startattack [harm]
/cast [stance:3, harm] Pummel; [harm] Shield Bash
```

#### Wand / auto-attack

**Ranged weapon (Bow/Gun/Crossbow/Thrown)** (`Ranged`) — One button for whatever ranged weapon you have equipped.
```
#showtooltip
/cast [equipped:Thrown] Throw; [equipped:Bows] Shoot Bow; [equipped:Guns] Shoot Gun; [equipped:Crossbows] Shoot Crossbow
```

#### Buffs

**Battle / Demoralizing Shout** (`BattDemoShou`) — Shift swaps the shout.
```
#showtooltip [mod:shift] Demoralizing Shout; Battle Shout
/cast [mod:shift] Demoralizing Shout; Battle Shout
```

**Bloodrage plus Rage Potion** (`BloPluRagPot`) — Instant rage for the opener. The potion line does nothing without a Rage Potion.
```
#showtooltip Bloodrage
/cast Bloodrage
/use Rage Potion
```

#### Panic / defensive

**Disarm (to Defensive)** (`Disarm`)
```
#showtooltip Disarm
/cast [nostance:2] Defensive Stance; [@targettarget, harm, exists][harm] Disarm
```

**Stance cooldown (Retaliation/Shield Wall/Recklessness)** (`StanceCD`) — Uses the big cooldown of the stance you're in.
```
#showtooltip [stance:1] Retaliation; [stance:2] Shield Wall; [stance:3] Recklessness
/cast [stance:1] Retaliation; [stance:2] Shield Wall; [stance:3] Recklessness
```

**Retaliation with 2H (from Defensive)** (`Retal2H`) — Test in beta: Press twice. 1st: equips your 2H (shield goes to bags, keep a free slot) and swaps to Battle Stance. 2nd: Retaliation, then back to Defensive. Does the swap back fire in the same press? If not, use your Stance swap button: a 3rd press won't do it, since Forever macros stop at Retaliation once it's on cooldown. Retaliation hits back with your weapon, so the 2H makes it hit much harder vs packs. Fill in your own 2H name; swap back to 1H + shield yourself.
```
#showtooltip Retaliation
/equip Your Two-Hander Name
/cast [nostance:1] Battle Stance
/cast [stance:1] Retaliation
/cast [stance:1] Defensive Stance
```

#### Class QoL

**Charge / Intercept (one button)** (`Charge`) — Out of combat: Charge. In combat: Intercept (level 30). Tactical Mastery (now trained) keeps up to 10 rage on a stance swap. Plain "Charge" uses the highest rank you know (owner test 2026-10-15, so no rank in the name).
```
#showtooltip Charge
/cast [nocombat, nostance:1] Battle Stance; [nocombat, @targettarget, harm, exists][nocombat, harm] Charge; [nostance:3] Berserker Stance; [@targettarget, harm, exists][harm] Intercept
```

**Charge + Rend (opener)** (`Charge+Rend`) — Charges in (out of combat only) then opens with Rend. Plain "Charge" uses the highest rank you know (owner test 2026-10-15, so no rank in the name).
```
#showtooltip Charge
/startattack [harm]
/cast [nocombat, nostance:1] Battle Stance
/cast [nocombat, harm] Charge
/cast [harm] Rend
```

**Taunt (to Defensive)** (`Taunt`) — Target the friend being hit: TT is the mob.
```
#showtooltip Taunt
/cast [nostance:2] Defensive Stance; [@targettarget, harm, exists][harm] Taunt
```

**Mocking Blow (to Battle)** (`Mock`)
```
#showtooltip Mocking Blow
/startattack [harm]
/cast [nostance:1] Battle Stance; [@targettarget, harm, exists][harm] Mocking Blow
```

**Stance swap (Battle <> Defensive)** (`Stances`) — One button swaps Battle <> Defensive (from Berserker or no stance it goes to Battle). Only two stances on purpose: a three-stance cycle gets stuck in Defensive Stance before level 30, because Berserker Stance isn't learned yet.
```
#showtooltip [stance:1] Defensive Stance; Battle Stance
/cast [stance:1] Defensive Stance; Battle Stance
```

**Stance toggle (Battle <> Defensive, mods for others)** (`StanceTog`) — Click swaps Battle <> Defensive. Ctrl = Berserker (level 30). Alt = Defensive.
```
#showtooltip
/cast [mod:ctrl, nostance:3] Berserker Stance; [mod:alt, nostance:2] Defensive Stance; [stance:1] Defensive Stance; Battle Stance
```

**Off-hand <> shield swap** (`OHSwap`) — Fill in your own shield and off-hand item names.
```
/equipslot [noequipped:Shields] 17 Your Shield
/equipslot [equipped:Shields] 17 Your Offhand
```

**Dismount, swing, Charge** (`DismSwinChar`) — Charge straight off your mount.
```
#showtooltip Charge
/dismount
/startattack
/cast Charge
```

**Stance-aware interrupt** (`StanAwarInte`) — Shield Bash or Pummel, whichever fits. In the wrong stance without a shield it swaps to Berserker Stance first.
```
#showtooltip
/stopcasting
/cast [mod:shift,@mouseover,harm,nodead,equipped:Shields,stance:1/2] Shield Bash; [mod:shift,@mouseover,harm,nodead,stance:3] Pummel; [equipped:Shields,stance:1/2] Shield Bash; [stance:3] Pummel; Berserker Stance
```

**Slow: target, mouseover or nearby** (`SloTarMouNea`) — Hamstring; Ctrl Piercing Howl. Piercing Howl is a talent.
```
#showtooltip Hamstring
/startattack
/cast [mod:ctrl] Piercing Howl; [mod:shift,@mouseover,harm,nodead] Hamstring; Hamstring
```

**Intimidating Shout, attack off** (`IntShoAttOff`) — Fear without breaking it.
```
#showtooltip Intimidating Shout
/stopattack
/cast [mod:shift,@mouseover,harm,nodead] Intimidating Shout; Intimidating Shout
```

**Disarm: target or mouseover** (`DisaTargMous`) — Disarm from any stance. If you are in another stance, the first press swaps and the second casts.
```
#showtooltip Disarm
/cast [nostance:2] Defensive Stance
/cast [mod:shift,@mouseover,harm,nodead] Disarm; Disarm
```

#### Focus

**Interrupt focus (Pummel / Shield Bash)** (`Kick F`) — Interrupts your focus (or your target if you have no focus): Pummel in Berserker Stance, Shield Bash in Battle or Defensive (needs a shield). No stance swap.
```
#showtooltip
/cast [stance:3, @focus, harm, exists][stance:3, harm] Pummel; [@focus, harm, exists][harm] Shield Bash
```

### Warrior — Arms

#### Damage / offensive

**Sweeping Strikes (to Battle)** (`Sweep`) — Arms talent (in our level-30 Arms build). Pair with Cleave.
```
#showtooltip Sweeping Strikes
/cast [nostance:1] Battle Stance; Sweeping Strikes
```

**Mortal Strike** (`MS`) — Arms talent, level 40.
```
#showtooltip Mortal Strike
/startattack [harm]
/cast [harm] Mortal Strike
```

**Mortal Strike / Hamstring** (`MortStriHams`) — Strike; Shift to snare.
```
#showtooltip [mod:shift] Hamstring; Mortal Strike
/startattack
/cast [mod:shift] Hamstring; Mortal Strike
```

**Rend: target or mouseover** (`RendTargeMouse`) — Rend; Shift for the hovered enemy.
```
#showtooltip Rend
/startattack
/cast [mod:shift,@mouseover,harm,nodead] Rend; Rend
```

### Warrior — Fury

#### Damage / offensive

**Bloodthirst** (`BT`) — Fury talent, level 40.
```
#showtooltip Bloodthirst
/startattack [harm]
/cast [harm] Bloodthirst
```

**Whirlwind (to Berserker)** (`WW`) — Level 36.
```
#showtooltip Whirlwind
/cast [nostance:3] Berserker Stance; Whirlwind
```

**Execute: target or mouseover** (`ExecTargMous`) — Execute; Shift for the hovered enemy.
```
#showtooltip Execute
/startattack
/cast [stance:2] Battle Stance
/cast [mod:shift,@mouseover,harm,nodead] Execute; Execute
```

**Death Wish, then Recklessness** (`DeaWisTheRec`) — Burst cooldowns plus trinkets. Fires both trinkets on the first press. Remove those lines to keep them separate.
```
#showtooltip
/castsequence reset=30 Death Wish, Recklessness
/use 13
/use 14
```

**Berserker Rage, stance included** (`BerRagStaInc`) — Fear break from any stance. If you are in another stance, the first press swaps and the second casts.
```
#showtooltip Berserker Rage
/cast [nostance:3] Berserker Stance
/cast Berserker Rage
```

### Warrior — Protection

#### Damage / offensive

**Sunder Armor** (`Sunder`) — Your spam button. Starts auto-attack.
```
#showtooltip Sunder Armor
/startattack [harm]
/cast [harm] Sunder Armor
```

**Revenge** (`Rev`) — Defensive Stance, after a block, dodge or parry: press it whenever it lights up (best threat per rage). Its own button because Forever macros stop at the first spell you know but can't use right now, so "Revenge, else Sunder" never reaches Sunder (tested 2026-10-09).
```
#showtooltip Revenge
/startattack [harm]
/cast [harm] Revenge
```

**Shield Block + Sunder Armor** (`SBlk+Sund`) — Test in beta: Shield Block is off the global cooldown, so it fires with Sunder in one press. Unknown on Forever: whether Sunder still goes out while Shield Block is on cooldown (if not, use plain Sunder between blocks). Needs a shield and Defensive Stance. While the first spell is on cooldown this button does nothing: use the plain spell button then.
```
#showtooltip Shield Block
/startattack [harm]
/cast Shield Block
/cast [harm] Sunder Armor
```

**Shield Block + Revenge** (`SBlk+Rev`) — Test in beta: Shield Block is off the global cooldown, so it fires with Revenge in one press. Forever stops a macro at the first spell you know but can't use right now, so while Shield Block is on cooldown Revenge will not go out from this button: use the plain Revenge button then. Needs a shield and Defensive Stance.
```
#showtooltip Shield Block
/startattack [harm]
/cast Shield Block
/cast [harm] Revenge
```

**Concussion Blow** (`Concuss`) — Talent (in our level-30 tank build).
```
#showtooltip Concussion Blow
/startattack [harm]
/cast [harm] Concussion Blow
```

**Shield Slam** (`SSlam`) — Talent, level 40. Forever: about double the damage.
```
#showtooltip Shield Slam
/startattack [harm]
/cast [harm] Shield Slam
```

**Sunder Armor: mouseover** (`SundArmoMous`) — Tab-less threat on extra mobs.
```
#showtooltip Sunder Armor
/startattack
/cast [@mouseover,harm,nodead][] Sunder Armor
```

**Mocking Blow after a stance swap** (`MoBlAfStSw`) — Backup taunt. If you are in another stance, the first press swaps and the second casts.
```
#showtooltip Mocking Blow
/cast [nostance:1] Battle Stance
/cast [stance:1,@mouseover,harm,nodead][stance:1,harm,nodead] Mocking Blow
```

**Thunder Clap, stance-aware** (`ThuClaStaAwa`) — Clap from any stance but Berserker.
```
#showtooltip Thunder Clap
/startattack
/cast [nostance:3] Thunder Clap; Battle Stance
```

#### Panic / defensive

**Shield Wall, Shift Last Stand** (`ShWaShLaSt`) — Both panic buttons on one key. Needs a shield for Shield Wall.
```
#showtooltip Shield Wall
/cast [mod:shift] Last Stand
/cast [nostance:2] Defensive Stance
/cast Shield Wall
```

**Weapon and shield, Defensive Stance** (`WeaShiDefSta`) — Gear and stance in one press. Replace the two item names with yours.
```
#showtooltip Defensive Stance
/equipslot [noequipped:Shields] 16 One-Hand Name
/equip [noequipped:Shields] Shield Name
/cast [nostance:2] Defensive Stance
```

#### Class QoL

**Charge + Rend (Vanguard, any stance)** (`VCharge`) — With the Vanguard talent (level-30 tank build) Charge works in Defensive Stance, so no stance swap. Out of combat it charges, then press again for Rend (it fails while you are still out of range). Plain "Charge" uses the highest rank you know (owner test 2026-10-15, so no rank in the name).
```
#showtooltip Charge
/startattack [harm]
/cast [nocombat, harm] Charge
/cast [harm] Rend
```

**Taunt (mouseover)** (`Taunt@`) — Defensive Stance. Hover a loose mob to taunt it without changing target.
```
#showtooltip Taunt
/cast [@mouseover, harm, nodead][harm] Taunt
```
