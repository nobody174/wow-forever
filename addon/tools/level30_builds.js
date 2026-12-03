// Level 30 builds, no longer on builds.html; gen_talent_data.py still reads them for the addon.
const t30 = (rows) => rows.map(([name, rank, icon])=>({name, rank, icon}));
const DATA30 = {
  Priest: [{
    spec: "Shadow", title: "Priest — Level 30 Shadow", code: "02--305022012013", rotation: {"confidence": "high", "note": "Mobalytics' Forever leveling rotation.", "single": [{"name": "Power Word: Shield", "icon": "spell_holy_powerwordshield", "note": "Before the pull (30 sec)."}, {"name": "Mind Blast", "icon": "spell_shadow_unholyfrenzy", "note": "Opener."}, {"name": "Shadow Word: Pain", "icon": "spell_shadow_shadowwordpain", "note": "Keep it up."}, {"name": "Mind Flay", "icon": "spell_shadow_siphonmana", "note": "As the mob closes in (our spam-safe macro)."}, {"name": "Wand", "icon": "inv_wand_01", "note": "Finish from about 20% health."}], "aoeNote": "Psychic Scream if two mobs reach you; Vampiric Embrace heals you while you fight."},
    talents: t30([["Wand Specialization","2/2","inv_wand_01"], ["Shadow Focus","3/5","spell_shadow_burningspirit"], ["Spirit Tap","5/5","spell_shadow_requiem"], ["Improved Shadow Word: Pain","2/2","spell_shadow_shadowwordpain"], ["Shadow Reach","2/2","spell_shadow_chilltouch"], ["Mind Flay","1/1","spell_shadow_siphonmana"], ["Improved Mind Flay","2/2","spell_shadow_soulleech_2"], ["Vampiric Embrace","1/1","spell_shadow_unsummonbuilding"], ["Shadow Weaving","3/3","spell_shadow_blackplague"]]),
  },
    {
    spec: "Holy", title: "Priest — Level 30 Holy (Healer)", code: "003-0321510303", meta: "Our proposal from the live Forever talent trees (no guide has a Forever build for this yet): re-check it after launch.",
    talents: t30([["Twin Disciplines","3","spell_holy_sealofvengeance"], ["Improved Renew","3","spell_holy_renew"], ["Holy Specialization","2","spell_holy_sealofsalvation"], ["Spell Warding","1","spell_holy_spellwarding"], ["Divine Fury","5","spell_holy_sealofwrath"], ["Holy Nova","1","spell_holy_holynova"], ["Inspiration","3","spell_holy_layonhands"], ["Improved Healing","3","spell_holy_heal02"]]),
    rotation: {"confidence": "medium", "note": "Our dungeon-healer proposal: faster heals (Divine Fury), stronger Renew, Inspiration armor on the tank.", "single": [{"name": "Renew", "icon": "spell_holy_renew", "note": "Keep it on the tank."}, {"name": "Power Word: Shield", "icon": "spell_holy_powerwordshield", "note": "Before big hits."}, {"name": "Heal", "icon": "spell_holy_heal", "note": "Main efficient heal."}, {"name": "Flash Heal", "icon": "spell_holy_flashheal", "note": "Only for emergencies: expensive."}], "aoe": [{"name": "Holy Nova", "icon": "spell_holy_holynova", "note": "Small group heal; careful, it can pull."}], "aoeNote": "Power Word: Fortitude on everyone; Dispel Magic and Cure Disease."},
  },
    {
      spec: "Discipline", title: "Priest — Level 30 Discipline (wand and Smite leveler)", code: "52003003003--005", meta: "From Mobalytics' and wowforever.gg's Forever builds (they agree).",
      talents: t30([["Power in Light","5/5","spell_holy_searinglight"], ["Wand Specialization","2/2","inv_wand_01"], ["Holy Precision","3/3","spell_holy_divineillumination"], ["Mental Agility","3/3","ability_hibernation"], ["Meditation","3/3","spell_nature_sleep"], ["Spirit Tap","5/5","spell_shadow_requiem"]]),
      rotation: {"confidence": "medium", "note": "Shield, Smite, wand.", "single": [{"name": "Power Word: Shield", "icon": "spell_holy_powerwordshield", "note": "Before the pull."}, {"name": "Smite", "icon": "spell_holy_holysmite", "note": "Main spell."}, {"name": "Shadow Word: Pain", "icon": "spell_shadow_shadowwordpain", "note": "Long fights."}, {"name": "Wand", "icon": "inv_wand_01", "note": "Finish with the wand."}], "aoeNote": "Mana Burn and Inner Focus come later."},
    },
    {
      spec: "Healer / PvP", title: "Priest — Level 30 Discipline (Healer / PvP, 26 points)", code: "023300231330211-2", meta: "From ForeverChanges. 26 points: turn the Talented perk on (+5 points).",
      talents: t30([["Wand Specialization","2/2","inv_wand_01"], ["Twin Disciplines","3/5","spell_holy_sealofvengeance"], ["Silent Resolve","3/3","spell_nature_manaregentotem"], ["Martyrdom","2/2","spell_nature_tranquility"], ["Mental Agility","3/3","ability_hibernation"], ["Inner Focus","1/1","spell_frost_windwalkon"], ["Improved Power Word: Shield","3/3","spell_holy_powerwordshield"], ["Meditation","3/3","spell_nature_sleep"], ["Improved Mana Burn","2/2","spell_shadow_manaburn"], ["Soul Warding","1/1","spell_holy_pureofheart"], ["Penance","1/1","spell_holy_penance"], ["Twilight Focus","2/3","spell_holy_healingfocus"]]),
      rotation: {"confidence": "medium", "note": "Shield and heal, Penance when it is up.", "single": [{"name": "Power Word: Shield", "icon": "spell_holy_powerwordshield", "note": "Before big hits."}, {"name": "Renew", "icon": "spell_holy_renew", "note": "On the tank."}, {"name": "Heal", "icon": "spell_holy_heal", "note": "Main heal."}, {"name": "Flash Heal", "icon": "spell_holy_flashheal", "note": "Emergencies."}], "aoeNote": "Power Word: Fortitude on everyone."},
    },
  ],
  Warlock: [{
    spec: "Affliction", title: "Warlock — Level 30 Affliction", code: "055200000342", rotation: {"confidence": "medium", "note": "Voidwalker tanks, two DoTs, Nightfall procs for instant Shadow Bolts.", "single": [{"name": "Summon Voidwalker", "icon": "spell_shadow_summonvoidwalker", "note": "Your tank."}, {"name": "Corruption", "icon": "spell_shadow_abominationexplosion", "note": "Near-instant: first."}, {"name": "Bane of Agony", "icon": "spell_shadow_curseofsargeras", "note": "Second DoT."}, {"name": "Shadow Bolt", "icon": "spell_shadow_shadowbolt", "note": "Only on Nightfall procs (instant)."}, {"name": "Drain Life", "icon": "spell_shadow_lifedrain02", "note": "Finish while the DoTs tick (our spam-safe macro)."}], "aoeNote": "Tag extra mobs with Corruption; Life Tap between pulls."},
    talents: t30([["Suppression","5/5","spell_shadow_unsummonbuilding"], ["Improved Corruption","5/5","spell_shadow_abominationexplosion"], ["Grim Reach","2/2","spell_shadow_callofbone"], ["Pandemic","3/3","spell_shadow_unstableaffliction_2"], ["Malevolence","4/5","spell_shadow_focusedpower"], ["Nightfall","2/2","spell_shadow_twilight"]]),
  },
    {
      spec: "Demonology", title: "Warlock — Level 30 Demonology", code: "03-00050032302003", meta: "Reasoned from the guides' picks and our talent data (sources differ): not yet checked in the live game. The sources share 18 points and differ on the last 3; this takes Mobalytics' Suppression.",
      talents: t30([["Suppression","3/5","spell_shadow_unsummonbuilding"], ["Unholy Power","5/5","spell_shadow_shadowworddominate"], ["Fel Vitality","3/3","spell_shadow_demonictactics"], ["Demonic Energies","2/2","spell_shadow_felmending"], ["Improved Sayaad","3/3","ability_warlock_randomizesuccubusincubus"], ["Master Summoner","2/2","spell_shadow_impphaseshift"], ["Demonic Brand","3/3","ability_demonhunter_chaoticimprint_fire"]]),
      rotation: {"confidence": "medium", "note": "The pet does the work; you keep DoTs up and drain.", "single": [{"name": "Summon Voidwalker", "icon": "spell_shadow_summonvoidwalker", "note": "Your tank."}, {"name": "Corruption", "icon": "spell_shadow_abominationexplosion", "note": "Near-instant: first."}, {"name": "Bane of Agony", "icon": "spell_shadow_curseofsargeras", "note": "Second DoT."}, {"name": "Shadow Bolt", "icon": "spell_shadow_shadowbolt", "note": "Filler."}, {"name": "Life Tap", "icon": "spell_shadow_burningspirit", "note": "When mana is low."}], "aoeNote": "Soul Link comes later."},
    },
    {
      spec: "Destruction", title: "Warlock — Level 30 Destruction", code: "--2050305103101", meta: "From Mobalytics' and LepreStore's Forever builds (the 21-point core they share). Mobalytics adds Suppression and Fire and Brimstone with the Talented perk.",
      talents: t30([["Destructive Reach","2/2","spell_shadow_corpseexplode"], ["Bane","5/5","spell_shadow_deathpact"], ["Cataclysm","3/3","spell_fire_windsofwoe"], ["Ruin","5/5","spell_shadow_shadowwordpain"], ["Shadowburn","1/1","spell_shadow_scourgebuild"], ["Agonizing Flames","3/3","spell_fire_soulburn"], ["Conflagrate","1/1","spell_fire_fireball"], ["Bane of Havoc","1/1","ability_warlock_baneofhavoc"]]),
      rotation: {"confidence": "medium", "note": "Voidwalker tanks, Shadow Bolt and Conflagrate do the damage.", "single": [{"name": "Summon Voidwalker", "icon": "spell_shadow_summonvoidwalker", "note": "Your tank."}, {"name": "Corruption", "icon": "spell_shadow_abominationexplosion", "note": "Near-instant: first."}, {"name": "Shadow Bolt", "icon": "spell_shadow_shadowbolt", "note": "Main spell."}, {"name": "Conflagrate", "icon": "spell_fire_fireball", "note": "On cooldown while Immolate is up."}], "aoeNote": "Life Tap between pulls."},
    },
  ],
  Mage: [
    {
      spec: "Arcane", title: "Mage — Level 30 Arcane", code: "230205023100111", rotation: {"confidence": "medium", "note": "Arcane Blast build with Missile Barrage and Presence of Mind.", "single": [{"name": "Arcane Blast", "icon": "spell_arcane_blast", "note": "Main nuke."}, {"name": "Arcane Missiles", "icon": "spell_nature_starfall", "note": "On Missile Barrage procs."}, {"name": "Presence of Mind", "icon": "spell_nature_enchantarmor", "note": "Instant big cast on cooldown (our PoM macros)."}, {"name": "Fire Blast", "icon": "spell_fire_fireball", "note": "Finisher while moving."}], "aoe": [{"name": "Frost Nova", "icon": "spell_frost_frostnova", "note": "Root the pack."}, {"name": "Arcane Explosion", "icon": "spell_nature_wispsplode", "note": "Spam in the middle."}]},
      talents: t30([["Wand Specialization","2/2","inv_wand_01"], ["Improved Channeling","3/5","spell_nature_starfall"], ["Arcane Subtlety","2/2","spell_holy_dispelmagic"], ["Arcane Concentration","5/5","spell_shadow_manaburn"], ["Arcane Geometry","2/2","inv_ability_mage_radiantspark"], ["Arcane Impact","3/3","spell_nature_wispsplode"], ["Arcane Blast","1/1","spell_arcane_blast"], ["Arcane Meditation","1/3","spell_shadow_siphonmana"], ["Arcane Wrath","1/1","ability_mage_netherwindpresence"], ["Presence of Mind","1/1","spell_nature_enchantarmor"]]),
    },
    {
      spec: "Frost", title: "Mage — Level 30 Frost", code: "--0525300001013001", rotation: {"confidence": "medium", "note": "Shatter build: freeze, then Ice Lance.", "single": [{"name": "Frostbolt", "icon": "spell_frost_frostbolt02", "note": "Main nuke."}, {"name": "Ice Lance", "icon": "spell_frost_frostblast", "note": "On Fingers of Frost procs or frozen targets (Shatter)."}, {"name": "Frost Nova", "icon": "spell_frost_frostnova", "note": "If it reaches you, then Ice Lance."}], "aoe": [{"name": "Frost Nova", "icon": "spell_frost_frostnova", "note": "Root the pack."}, {"name": "Cone of Cold", "icon": "spell_frost_glacier", "note": "Then step back and repeat."}]},
      talents: t30([
        ["Improved Frostbolt","5/5","spell_frost_frostbolt02"], ["Elemental Precision","2/5","spell_ice_magicdamage"],
        ["Ice Shards","5/5","spell_frost_iceshard"], ["Frostbite","3/3","spell_frost_frostarmor"],
        ["Ice Lance","1/1","spell_frost_frostblast"], ["Ice Block","1/1","spell_frost_frost"],
        ["Shatter","3/3","spell_frost_frostshock"], ["Fingers of Frost","1/2","ability_mage_wintersgrasp"],
      ]),
    },
    {
      spec: "Frost AoE", title: "Mage — Level 30 Frost AoE", code: "--05150003012031", rotation: {"confidence": "medium", "note": "AoE grinding: gather a pack and Blizzard it down.", "single": [{"name": "Frostbolt", "icon": "spell_frost_frostbolt02", "note": "Single targets."}, {"name": "Ice Lance", "icon": "spell_frost_frostblast", "note": "Frozen targets."}], "aoe": [{"name": "Frost Nova", "icon": "spell_frost_frostnova", "note": "Root the gathered pack."}, {"name": "Blizzard", "icon": "spell_frost_icestorm", "note": "Improved Blizzard slows them."}, {"name": "Cone of Cold", "icon": "spell_frost_glacier", "note": "When they get close."}], "aoeNote": "Cold Snap resets Frost Nova and Ice Block if a pull goes wrong."},
      talents: t30([
        ["Improved Frostbolt","5/5","spell_frost_frostbolt02"], ["Elemental Precision","3/5","spell_ice_magicdamage"],
        ["Ice Shards","1/5","spell_frost_iceshard"], ["Permafrost","3/3","spell_frost_wisp"],
        ["Piercing Ice","1/3","spell_frost_frostbolt"], ["Ice Lance","1/1","spell_frost_frostblast"],
        ["Improved Blizzard","3/3","spell_frost_icestorm"], ["Arctic Reach","2/2","spell_shadow_darkritual"],
        ["Ice Block","1/1","spell_frost_frost"], ["Cold Snap","1/1","spell_frost_wizardmark"],
      ]),
    },
    {
      spec: "Fire", title: "Mage — Level 30 Fire", code: "-50500301130111", rotation: {"confidence": "medium", "note": "Fireball; a Heating Up proc makes the next Pyroblast faster.", "single": [{"name": "Fireball", "icon": "spell_fire_flamebolt", "note": "Main nuke."}, {"name": "Pyroblast", "icon": "spell_fire_fireball02", "note": "Instant on Hot Streak procs."}, {"name": "Fire Blast", "icon": "spell_fire_fireball", "note": "Finisher / while moving."}], "aoe": [{"name": "Blast Wave", "icon": "spell_holy_excorcism_02", "note": "On cooldown."}, {"name": "Flamestrike", "icon": "spell_fire_selfdestruct", "note": "Stacked packs."}]},
      talents: t30([["Incineration","5/5","spell_fire_flameshock"], ["Ignite","5/5","spell_fire_incinerate"], ["Burning Soul","3/3","spell_fire_fire"], ["Pyroblast","1/1","spell_fire_fireball02"], ["Improved Fire Blast","1/2","spell_fire_lavaspawn"], ["Improved Scorch","3/3","spell_fire_soulburn"], ["Heating Up","1/1","spell_fire_firebolt"], ["Master of Elements","1/3","spell_fire_masterofelements"], ["Critical Mass","1/3","spell_nature_wispheal"]]),
    },
  ],
  Rogue: [{
    spec: "Combat", title: "Rogue — Level 30 Combat", code: "-3200330211011301", rotation: {"confidence": "medium", "note": "Sinister Strike build with Blade Flurry.", "single": [{"name": "Slice and Dice", "icon": "ability_rogue_slicedice", "note": "At 1-2 combo points on longer fights."}, {"name": "Sinister Strike", "icon": "spell_shadow_ritualofsacrifice", "note": "Builder."}, {"name": "Eviscerate", "icon": "ability_rogue_eviscerate", "note": "At 4-5 combo points."}], "aoe": [{"name": "Blade Flurry", "icon": "ability_warrior_punishingblow", "note": "Two mobs."}], "aoeNote": "Riposte after a parry; Evasion and Sprint to escape."},
    talents: t30([
      ["Improved Eviscerate","3/3","ability_rogue_eviscerate"], ["Improved Sinister Strike","2/2","spell_shadow_ritualofsacrifice"],
      ["Deflection","3/3","ability_parry"], ["Precision","3/3","ability_marksmanship"],
      ["Endurance","2/2","spell_shadow_shadowward"], ["Riposte","1/1","ability_warrior_challange"],
      ["Improved Sprint","1/2","ability_rogue_sprint"], ["Dual Wield Specialization","5/5","ability_dualwield"],
      ["Blade Flurry","1/1","ability_warrior_punishingblow"],
    ]),
  },
    {
      spec: "Assassination", title: "Rogue — Level 30 Assassination", code: "00530320250001", meta: "Reasoned from the guides' picks and our talent data (sources differ): not yet checked in the live game. The first 14 points agree everywhere; treat the last 7 as flexible.",
      talents: t30([["Malice","5/5","ability_racial_bloodrage"], ["Ruthlessness","3/3","ability_druid_disembowel"], ["Improved Slice and Dice","3/3","ability_rogue_slicedice"], ["Vigor","2/2","spell_nature_earthbindtotem"], ["Lethality","2/2","ability_criticalstrike"], ["Vile Poisons","5/5","ability_rogue_feigndeath"], ["Venom","1/1","inv_sword_31"]]),
      rotation: {"confidence": "medium", "note": "Daggers: Mutilate to build, spend on Eviscerate.", "single": [{"name": "Slice and Dice", "icon": "ability_rogue_slicedice", "note": "At 1-2 combo points on long fights."}, {"name": "Mutilate", "icon": "ability_rogue_deadlybrew", "note": "Builder."}, {"name": "Cold Blood", "icon": "spell_ice_lament", "note": "Before a big Eviscerate."}, {"name": "Eviscerate", "icon": "ability_rogue_eviscerate", "note": "At 4-5 combo points."}], "aoeNote": "Blade Flurry is not in this build; Sprint or Evasion if it goes wrong."},
    },
    {
      spec: "Subtlety", title: "Rogue — Level 30 Subtlety", code: "--32020303132101", meta: "From Mobalytics' and wowvendor's Forever builds (identical).",
      talents: t30([["Setup","3/3","spell_nature_mirrorimage"], ["Master of Deception","2/3","spell_shadow_charm"], ["Dirty Deeds","2/2","spell_shadow_summonsuccubus"], ["Improved Ambush","3/3","ability_rogue_ambush"], ["Initiative","3/3","spell_shadow_fumble"], ["Premeditation","1/1","spell_shadow_possession"], ["Serrated Blades","3/3","inv_sword_17"], ["Elusiveness","2/2","spell_magic_lesserinvisibilty"], ["Ghostly Strike","1/1","spell_shadow_curse"], ["Heightened Senses","1/2","ability_ambush"]]),
      rotation: {"confidence": "medium", "note": "Opener from stealth, then Hemorrhage.", "single": [{"name": "Premeditation", "icon": "spell_shadow_possession", "note": "Before opening from stealth."}, {"name": "Ambush", "icon": "ability_rogue_ambush", "note": "Opener."}, {"name": "Hemorrhage", "icon": "spell_shadow_lifedrain", "note": "Builder."}, {"name": "Eviscerate", "icon": "ability_rogue_eviscerate", "note": "At 4-5 combo points."}], "aoeNote": "Ghostly Strike when you need to dodge more."},
    },
  ],
  Druid: [
    {
      spec: "Feral", title: "Druid — Level 30 Feral (Bear tank / Cat)", code: "-502310020230021", meta: "From Mobalytics' Forever leveling guide.",
      talents: t30([["Ferocity","5/5","ability_hunter_pet_hyena"], ["Feral Swiftness","2/2","spell_nature_spiritwolf"], ["Feral Instinct","3/3","ability_ambush"], ["Brutal Impact","1/2","ability_druid_bash"], ["Savage Fury","2/2","ability_druid_ravage"], ["Sharpened Claws","2/2","inv_misc_monsterclaw_04"], ["Predatory Strikes","3/3","ability_hunter_pet_cat"], ["Blood Frenzy","2/2","ability_ghoulfrenzy"], ["Leader of the Pack","1/1","spell_nature_unyeildingstamina"]]),
      rotation: {"confidence": "high", "note": "Mobalytics' Forever 1-30 Feral build: works for bear tanking in dungeons and cat damage solo.", "single": [{"name": "Feral Charge", "icon": "ability_hunter_pet_bear", "note": "Bear: open with it (also interrupts)."}, {"name": "Enrage", "icon": "ability_druid_enrage", "note": "Bear: rage to start the fight."}, {"name": "Demoralizing Roar", "icon": "ability_druid_demoralizingroar", "note": "Bear: on everything except casters."}, {"name": "Maul", "icon": "ability_druid_rake", "note": "Bear: rage dump on one target."}], "aoe": [{"name": "Swipe", "icon": "inv_misc_monsterclaw_03", "note": "Bear: your AoE threat."}, {"name": "Demoralizing Roar", "icon": "ability_druid_demoralizingroar", "note": "Every pack."}], "aoeNote": "Cat: Prowl, Shred to open, Rake if it lives 6+ sec, Claw for combo points, Rip on long fights, Ferocious Bite otherwise."},
      guide: {
        title: "Bear tank cheat sheet", confidence: "medium",
        intro: "Two ways to play the bear while leveling. Stat order is our read of Icy Veins' Forever Feral guide plus the Classic tank guides: not yet checked in the live game.",
        modes: [
          {
            name: "Damage tank", sub: "Pull big, kill fast. You trade a little safety for threat and speed.",
            stats: ["Strength", "Stamina", "Agility", "Armor"],
            statTip: "Strength is your damage (2 Attack Power per point). Agility only gives Attack Power in Cat Form, so in Bear Form it is just dodge and crit. Weapon DPS beats everything: take the highest-DPS two-hander.",
            pull: [
              {name: "Feral Charge", icon: "ability_hunter_pet_bear", note: "Open with it: it closes the gap and interrupts."},
              {name: "Enrage", icon: "ability_druid_enrage", note: "Rage up front. It lowers your Armor a little, so it is fine for a damage tank."},
              {name: "Demoralizing Roar", icon: "ability_druid_demoralizingroar", note: "On the whole pack, so they hit you softer."},
              {name: "Swipe", icon: "inv_misc_monsterclaw_03", note: "Your AoE threat: spam it on every pull of 2+."}
            ], pullLoop: true,
            pullTip: "Swipe on packs, Maul on a lone target to burn spare rage. Enrage again when it is ready and you are out of rage."
          },
          {
            name: "Pure tank", sub: "Stay alive and hold everything. Use this when you are low on health or the healer is stretched.",
            stats: ["Stamina", "Armor", "Agility", "Strength"],
            statTip: "Stamina is your health bar, and Armor cuts every melee hit. Agility adds dodge on top. Same weapon rule: highest DPS wins, speed does not matter.",
            pull: [
              {name: "Feral Charge", icon: "ability_hunter_pet_bear", note: "Open with it on the mob you want first."},
              {name: "Demoralizing Roar", icon: "ability_druid_demoralizingroar", note: "Before the pack reaches you: it is your best safety button."},
              {name: "Swipe", icon: "inv_misc_monsterclaw_03", note: "Spam it to keep every mob on you."}
            ], pullLoop: true,
            pullTip: "Skip Enrage unless you are out of rage, because it lowers your Armor. Use Maul only when you have rage to spare; Roar and Swipe come first."
          }
        ],
        foot: "Gear: green items of the Bear (Strength + Stamina) fit both styles, Tiger (Strength + Agility) leans to damage, Monkey (Agility + Stamina) leans to pure tank. Hit, Expertise and Crit on a piece are a bonus. Check the tooltip, since Forever can change suffix stats."
      },
    },
    {
      spec: "Restoration", title: "Druid — Level 30 Restoration (Healer)", code: "--505002400311", meta: "Our proposal from the live Forever talent trees (no guide has a Forever build for this yet): re-check it after launch.",
      talents: t30([["Nature's Focus","5/5","spell_nature_healingwavegreater"], ["Naturalist","5/5","spell_nature_healingtouch"], ["Subtlety","2/3","ability_eyeoftheowl"], ["Gift of Nature","4/5","spell_nature_protectionformnature"], ["Improved Rejuvenation","3/3","spell_nature_rejuvenation"], ["Swiftmend","1/1","inv_relics_idolofrejuvenation"], ["Nature's Swiftness","1/1","spell_nature_ravenform"]]),
      rotation: {"confidence": "medium", "note": "Our dungeon-healer proposal: stronger heals (Gift of Nature), mana while casting (Reflection) and better Rejuvenation.", "single": [{"name": "Rejuvenation", "icon": "spell_nature_rejuvenation", "note": "Keep it on the tank."}, {"name": "Regrowth", "icon": "spell_nature_resistnature", "note": "Bigger hit plus a HoT."}, {"name": "Healing Touch", "icon": "spell_nature_healingtouch", "note": "Big heal; downrank to save mana."}], "aoeNote": "Mark of the Wild on everyone, Thorns on the tank, Abolish Poison / Remove Curse."},
    },
    {
      spec: "Balance", title: "Druid — Level 30 Balance", code: "5032220114001", meta: "Reasoned from the guides' picks and our talent data (sources differ): not yet checked in the live game. Mobalytics calls Nature's Grace the level 30 power spike; Balance is a low-priority leveler.",
      talents: t30([["Improved Wrath","5/5","spell_nature_abolishmagic"], ["Moonglow","3/3","spell_nature_sentinal"], ["Improved Moonfire","2/2","spell_nature_starfall"], ["Nature's Majesty","2/2","inv_staff_01"], ["Nature's Reach","2/2","spell_nature_naturetouchgrow"], ["Nature's Splendor","1/1","spell_nature_natureresistancetotem"], ["Insect Swarm","1/1","spell_nature_insectswarm"], ["Vengeance","4/5","ability_racial_avatar"], ["Nature's Grace","1/1","spell_nature_naturesblessing"]]),
      rotation: {"confidence": "medium", "note": "Wrath and Moonfire, Insect Swarm on long fights.", "single": [{"name": "Moonfire", "icon": "spell_nature_starfall", "note": "Opener."}, {"name": "Insect Swarm", "icon": "spell_nature_insectswarm", "note": "Long fights."}, {"name": "Wrath", "icon": "spell_nature_abolishmagic", "note": "Main spell."}], "aoeNote": "Entangling Roots if a mob reaches you; Hurricane under groups."},
    },
  ],
  Shaman: [{
    spec: "Enhancement", title: "Shaman — Level 30 Enhancement", code: "-05203031150001", rotation: {"confidence": "medium", "note": "Stormstrike build.", "single": [{"name": "Lightning Shield", "icon": "spell_nature_lightningshield", "note": "Before the pull."}, {"name": "Flame Shock", "icon": "spell_fire_flameshock", "note": "Pull with it."}, {"name": "Stormstrike", "icon": "ability_shaman_stormstrike", "note": "On cooldown; starts auto-attack."}, {"name": "Earth Shock", "icon": "spell_nature_earthshock", "note": "Right after Stormstrike (it boosts the next shock)."}], "aoe": [{"name": "Fire Nova Totem", "icon": "spell_fire_sealoffire", "note": "Two or more mobs."}]},
    talents: t30([
      ["Thundering Strikes","5/5","ability_thunderbolt"], ["Mental Dexterity","3/3","spell_nature_mentalquickness"],
      ["Improved Ghost Wolf","2/2","spell_nature_spiritwolf"], ["Improved Lightning Shield","1/3","spell_nature_lightningshield"],
      ["Elemental Weapons","3/3","spell_fire_flametounge"], ["Shamanistic Focus","1/1","spell_nature_elementalabsorption"],
      ["Flurry","5/5","ability_ghoulfrenzy"], ["Stormstrike","1/1","ability_shaman_stormstrike"],
    ]),
  },
    {
    spec: "Restoration", title: "Shaman — Level 30 Restoration (Healer)", code: "--5500003305", meta: "Our proposal from the live Forever talent trees (no guide has a Forever build for this yet): re-check it after launch.",
    talents: t30([["Improved Healing Wave","5","spell_nature_magicimmunity"], ["Tidal Focus","5","spell_frost_manarecharge"], ["Ancestral Healing","3","spell_nature_undyingstrength"], ["Healing Focus","3","spell_nature_healingwavelesser"], ["Tidal Mastery","5","spell_nature_tranquility"]]),
    rotation: {"confidence": "medium", "note": "Our dungeon-healer proposal: faster Healing Wave, cheaper heals, more heal crits.", "single": [{"name": "Healing Wave", "icon": "spell_nature_magicimmunity", "note": "Main heal; downrank to save mana."}, {"name": "Lesser Healing Wave", "icon": "spell_nature_healingwavelesser", "note": "Fast heal when damage spikes."}], "aoe": [{"name": "Chain Heal", "icon": "spell_nature_healingwavegreater", "note": "When several players are hurt (level 40)."}, {"name": "Healing Stream Totem", "icon": "inv_spear_04", "note": "Free extra healing on every fight."}], "aoeNote": "Water Shield for mana; Cure Poison and Cure Disease; Mana Spring Totem."},
  },
    {
    spec: "Elemental", title: "Shaman — Level 30 Elemental", code: "4502331003", meta: "Our proposal from the live Forever talent trees (no guide has a Forever build for this yet): re-check it after launch.",
    talents: t30([["Convection","4","spell_nature_wispsplode"], ["Concussion","5","spell_nature_earthshock"], ["Reverberation","2","spell_frost_frostward"], ["Elemental Alacrity","3","spell_lightning_lightningbolt01"], ["Call of Flame","3","spell_fire_immolation"], ["Elemental Focus","1","spell_shadow_manaburn"], ["Eye of the Storm","3","spell_nature_eyeofthestorm"]]),
    rotation: {"confidence": "medium", "note": "Our proposal: stronger and cheaper shocks and Lightning Bolt, better fire totems.", "single": [{"name": "Flame Shock", "icon": "spell_fire_flameshock", "note": "Pull with it."}, {"name": "Searing Totem", "icon": "spell_fire_searingtotem", "note": "Drop it for free damage."}, {"name": "Lightning Bolt", "icon": "spell_nature_lightning", "note": "Main nuke."}, {"name": "Earth Shock", "icon": "spell_nature_earthshock", "note": "Interrupt or finisher."}], "aoe": [{"name": "Fire Nova Totem", "icon": "spell_fire_sealoffire", "note": "Two or more mobs."}, {"name": "Chain Lightning", "icon": "spell_nature_chainlightning", "note": "From level 32."}], "aoeNote": "Front-load spells on the pull, then melee while mana regenerates."},
  }],
  Hunter: [{
    spec: "Beast Mastery", title: "Hunter — Level 30 Beast Mastery", code: "5120221205001", rotation: {"confidence": "medium", "note": "Pet does the tanking; you shoot.", "single": [{"name": "Hunter's Mark", "icon": "ability_hunter_snipershot", "note": "Our HMark + pet macro sends the pet."}, {"name": "Serpent Sting", "icon": "ability_hunter_quickshot", "note": "Longer fights."}, {"name": "Arcane Shot", "icon": "ability_impalingbolt", "note": "On cooldown."}, {"name": "Auto Shot", "icon": "ability_whirlwind", "note": "Never clip it."}], "aoe": [{"name": "Multi-Shot", "icon": "ability_upgrademoonglaive", "note": "On cooldown."}], "aoeNote": "Intimidation stuns a mob off you; Raptor Strike + Wing Clip in melee."},
    talents: t30([
      ["Deadly Aspects","5/5","spell_nature_ravenform"], ["Focused Fire","2/2","inv_weapon_crossbow_10"],
      ["Pathfinding","2/2","ability_mount_jungletiger"], ["Improved Revive Pet","2/2","ability_hunter_beastsoothe"],
      ["Bestial Swiftness","1/1","ability_druid_dash"], ["Unleashed Fury","5/5","ability_bullrush"],
      ["Ferocity","2/5","inv_misc_monsterclaw_04"], ["Summon Hawk","1/1","ability_hunter_animalhandler"],
      ["Intimidation","1/1","ability_devour"],
    ]),
  },
    {
      spec: "Marksmanship", title: "Hunter — Level 30 Marksmanship", code: "-30500520015", meta: "From Mobalytics' and LepreStore's Forever builds (identical). Trueshot Aura helps the whole group.",
      talents: t30([["Hawk Eye","3/3","ability_townwatch"], ["Lethal Attacks","5/5","ability_searingarrow"], ["Careful Aim","5/5","ability_hunter_zenarchery"], ["Rapid Killing","2/2","ability_hunter_rapidkilling"], ["Trueshot Aura","1/1","ability_trueshot"], ["Mortal Shots","5/5","ability_piercedamage"]]),
      rotation: {"confidence": "medium", "note": "Mark, shoot, keep the pet on the target.", "single": [{"name": "Hunter's Mark", "icon": "ability_hunter_snipershot", "note": "Before the pull."}, {"name": "Auto Shot", "icon": "ability_whirlwind", "note": "Keep it running."}, {"name": "Serpent Sting", "icon": "ability_hunter_quickshot", "note": "Long fights only."}, {"name": "Arcane Shot", "icon": "ability_impalingbolt", "note": "Between Auto Shots."}, {"name": "Raptor Strike", "icon": "ability_meleedamage", "note": "If a mob reaches you."}], "aoeNote": "Multi-Shot on two or more mobs; Trueshot Aura on at all times."},
    },
    {
      spec: "Survival", title: "Hunter — Level 30 Survival", code: "--5402000310410001", meta: "Reasoned from the guides' picks and our talent data (sources differ): not yet checked in the live game. Mobalytics and LepreStore agree; other guides take Survivalist and Clever Traps instead.",
      talents: t30([["Improved Tracking","5/5","inv_misc_head_dragon_black"], ["Deflection","4/5","ability_parry"], ["Savage Strikes","2/2","ability_racial_bloodrage"], ["Surefooted","3/3","ability_kick"], ["Deterrence","1/1","ability_whirlwind"], ["Predator's Edge","4/5","ability_dualwield"], ["Counterattack","1/1","ability_warrior_challange"], ["Strider Kick","1/1","ability_hunter_pet_tallstrider"]]),
      rotation: {"confidence": "medium", "note": "Traps and melee, with Counterattack when you are hit.", "single": [{"name": "Hunter's Mark", "icon": "ability_hunter_snipershot", "note": "Before the pull."}, {"name": "Serpent Sting", "icon": "ability_hunter_quickshot", "note": "Keep it up."}, {"name": "Arcane Shot", "icon": "ability_impalingbolt", "note": "Main shot."}, {"name": "Raptor Strike", "icon": "ability_meleedamage", "note": "In melee."}, {"name": "Counterattack", "icon": "ability_warrior_challange", "note": "After you parry or dodge."}], "aoeNote": "Immolation Trap or Explosive Trap under groups."},
    },
  ],
  Paladin: [
    {
      spec: "Retribution", title: "Paladin — Level 30 Retribution", code: "--05230301201301", meta: "From Mobalytics' Forever leveling guide.",
      talents: t30([["Benediction","5/5","spell_frost_windwalkon"], ["Improved Judgement","2/2","spell_holy_righteousfury"], ["Conviction","3/3","spell_holy_retributionaura"], ["Vindication","3/3","spell_holy_vindication"], ["Seal of Command","1/1","ability_warrior_innerrage"], ["Pursuit of Justice","2/2","spell_holy_persuitofjustice"], ["Sacred Arbiter","1/1","inv_sword_08"], ["Two-Handed Weapon Specialization","3/3","inv_hammer_04"], ["Repentance","1/1","spell_holy_prayerofhealing"]]),
      rotation: {"confidence": "high", "note": "Mobalytics' Forever 1-30 Retribution build.", "single": [{"name": "Seal of Command", "icon": "ability_warrior_innerrage", "note": "Seal of Command on slow weapons (3.8 sec or slower), Righteousness on faster ones."}, {"name": "Holy Strike", "icon": "spell_holy_holysmite", "note": "On cooldown: Forever's new paladin strike."}, {"name": "Judgement", "icon": "spell_holy_righteousfury", "note": "On cooldown, then reseal."}], "aoe": [{"name": "Consecration", "icon": "spell_holy_innerfire", "note": "Keep it down when two or more mobs are on you."}], "aoeNote": "Flash of Light for burst heals, Holy Light between pulls."},
    },
    {
      spec: "Protection", title: "Paladin — Level 30 Protection (Tank)", code: "-5030210041311", rotation: {"confidence": "medium", "note": "Seal of Fury tanking.", "single": [{"name": "Seal of Fury", "icon": "spell_holy_sealoffury", "note": "Tank seal with Righteous Fury on."}, {"name": "Judgement", "icon": "spell_holy_righteousfury", "note": "On cooldown; taunts loose mobs."}, {"name": "Holy Strike", "icon": "spell_holy_holysmite", "note": "On cooldown."}], "aoe": [{"name": "Consecration", "icon": "spell_holy_innerfire", "note": "Your AoE threat."}], "aoeNote": "Templar's Bulwark and Divine Protection for emergencies."},
      talents: t30([
        ["Redoubt","5/5","ability_defend"], ["Precision","3/3","ability_rogue_ambush"],
        ["Anticipation","2/5","spell_magic_lesserinvisibilty"], ["Improved Seal of Fury","1/1","spell_holy_righteousnessaura"],
        ["Improved Righteous Fury","1/3","spell_holy_sealoffury"], ["Shield Specialization","3/3","inv_shield_06"],
        ["Swift Judgement","1/1","ability_paladin_judgementred"], ["One-Handed Weapon Specialization","3/3","inv_sword_20"],
        ["Improved Hammer of Justice","1/3","spell_holy_sealofmight"], ["Templar's Bulwark","1/1","ability_paladin_shieldofthetemplar"],
      ]),
    },
    {
      spec: "Holy", title: "Paladin — Level 30 Holy (Healer)", code: "50320015012101", meta: "Our proposal from the live Forever talent trees (no guide has a Forever build for this yet): re-check it after launch.",
      talents: t30([["Spiritual Focus","5/5","spell_arcane_blink"], ["Healing Light","3/3","spell_holy_holybolt"], ["Reverence","2/2","spell_holy_divineillumination"], ["Divine Favor","1/1","spell_holy_heal"], ["Illumination","5/5","spell_holy_greaterheal"], ["Divine Precision","1/2","spell_holy_mindsooth"], ["Infusion of Light","2/2","ability_paladin_infusionoflight"], ["Oath of Light","1/1","spell_holy_greaterblessingoflight"], ["Holy Shock","1/1","spell_holy_searinglight"]]),
      rotation: {"confidence": "medium", "note": "Our dungeon-healer proposal: more mana (Divine Intellect, Illumination), stronger heals (Healing Light) and Holy Shock at 30.", "single": [{"name": "Holy Light", "icon": "spell_holy_holybolt", "note": "Main heal on the tank; downrank to save mana."}, {"name": "Flash of Light", "icon": "spell_holy_flashheal", "note": "Cheap, fast top-ups and moving damage."}, {"name": "Holy Shock", "icon": "spell_holy_searinglight", "note": "Instant emergency heal (or damage) on cooldown."}], "aoeNote": "Cleanse poisons, diseases and magic. Keep Blessing of Wisdom on yourself and the right blessing on each player."},
    },
  ],
  Warrior: [
    {
      spec: "Protection", title: "Warrior — Level 30 Protection (Tank)", code: "--250033120131", meta: "From Mobalytics' Forever leveling guide.",
      talents: t30([["Improved Bloodrage","2","ability_racial_bloodrage"], ["Shield Specialization","5","inv_shield_06"], ["Improved Revenge","3","ability_warrior_revenge"], ["Improved Thunder Clap","3","ability_thunderclap"], ["Last Stand","1","spell_holy_ashestoashes"], ["Master of Defense","2","ability_warrior_shieldguard"], ["Defiance","1","ability_warrior_innerrage"], ["Improved Sunder Armor","3","ability_warrior_sunder"], ["Vanguard","1","ability_warrior_shieldcharge"]]),
      rotation: {"confidence": "high", "note": "Mobalytics' Forever 1-30 tank build (their Bastion point needs 25 points in the tree, so it went into Defiance). Three buttons: Sunder to spam, Revenge whenever it lights up, Victory Rush after kills (Forever macros can't fall through from one spell to the next).", "single": [{"name": "Charge", "icon": "ability_warrior_charge", "note": "Vanguard lets you Charge in Defensive Stance: no stance swap."}, {"name": "Shield Block", "icon": "ability_defend", "note": "Right before the hits land: more blocks = more Revenge."}, {"name": "Revenge", "icon": "ability_warrior_revenge", "note": "Whenever it lights up: best threat per rage."}, {"name": "Sunder Armor", "icon": "ability_warrior_sunder", "note": "Filler; stack to 5 on elites and bosses (cheaper with Improved Sunder Armor)."}, {"name": "Heroic Strike", "icon": "ability_rogue_ambush", "note": "Only with spare rage."}], "aoe": [{"name": "Thunder Clap", "icon": "ability_thunderclap", "note": "Battle or Defensive Stance in Forever: your AoE threat."}, {"name": "Demoralizing Shout", "icon": "ability_warrior_warcry", "note": "Every pack, and every hard single mob."}, {"name": "Revenge", "icon": "ability_warrior_revenge", "note": "Still on every proc; Sunder the loose ones."}, {"name": "Cleave", "icon": "ability_warrior_cleave", "note": "Rage dump on packs (Shift on the HS/Cleave macro)."}], "aoeNote": "Last Stand is the panic button. Shield Bash interrupts (our Kick macro)."},
    },
    {
      spec: "Arms", title: "Warrior — Level 30 Arms", code: "3232020303201", rotation: {"confidence": "medium", "note": "Two-hander with Sweeping Strikes.", "single": [{"name": "Charge", "icon": "ability_warrior_charge", "note": "Opener."}, {"name": "Rend", "icon": "ability_gouge", "note": "On longer fights (our Charge + Rend macro)."}, {"name": "Overpower", "icon": "ability_meleedamage", "note": "After a dodge."}, {"name": "Heroic Strike", "icon": "ability_rogue_ambush", "note": "Rage dump."}, {"name": "Victory Rush", "icon": "ability_warrior_devastate", "note": "After kills."}], "aoe": [{"name": "Sweeping Strikes", "icon": "ability_rogue_slicedice", "note": "Two or more mobs."}, {"name": "Cleave", "icon": "ability_warrior_cleave", "note": "With Sweeping Strikes up."}]},
      talents: t30([
        ["Improved Heroic Strike","3/3","ability_rogue_ambush"], ["Deflection","2/5","ability_parry"],
        ["Improved Rend","3/3","ability_gouge"], ["Improved Charge","2/2","ability_warrior_charge"],
        ["Improved Overpower","2/2","inv_sword_05"], ["Deep Wounds","3/3","ability_backstab"],
        ["Two-Handed Weapon Specialization","3/3","inv_axe_09"], ["Impale","2/2","ability_searingarrow"],
        ["Sweeping Strikes","1/1","ability_rogue_slicedice"],
      ]),
    },
    {
      spec: "Fury", title: "Warrior — Level 30 Fury (two-hander)", code: "-0555000500001", meta: "Reasoned from the guides' picks and our talent data (sources differ): not yet checked in the live game. Mobalytics' build after the Oct 2 rework (Lingering Rage); the only guide updated for it.",
      talents: t30([["Cruelty","5/5","ability_rogue_eviscerate"], ["Lingering Rage","5/5","ability_warrior_secondwind"], ["Unbridled Wrath","5/5","spell_nature_stoneclawtotem"], ["Enrage","5/5","spell_shadow_unholyfrenzy"], ["Death Wish","1/1","spell_shadow_deathpact"]]),
      rotation: {"confidence": "medium", "note": "Two-hander with Death Wish.", "single": [{"name": "Charge", "icon": "ability_warrior_charge", "note": "Opener."}, {"name": "Battle Shout", "icon": "ability_warrior_battleshout", "note": "Before the pull."}, {"name": "Death Wish", "icon": "spell_shadow_deathpact", "note": "On cooldown for big fights."}, {"name": "Rend", "icon": "ability_gouge", "note": "Long fights."}, {"name": "Heroic Strike", "icon": "ability_rogue_ambush", "note": "Rage dump."}, {"name": "Execute", "icon": "inv_sword_48", "note": "Below 20% health."}], "aoeNote": "Cleave on two or more mobs."},
    },
    {
      spec: "Fury (dual-wield)", title: "Warrior — Level 30 Fury (dual-wield, 26 points)", code: "-4505010550001", meta: "Our own code. 26 points: turn the Talented perk on (+5 points). It uses Booming Voice and Piercing Howl as filler that the two-hander no longer needs.",
      talents: t30([["Booming Voice","4/5","spell_nature_purge"], ["Cruelty","5/5","ability_rogue_eviscerate"], ["Unbridled Wrath","5/5","spell_nature_stoneclawtotem"], ["Piercing Howl","1/1","spell_shadow_deathscream"], ["Enrage","5/5","spell_shadow_unholyfrenzy"], ["Dual Wield Specialization","5/5","ability_dualwield"], ["Death Wish","1/1","spell_shadow_deathpact"]]),
      rotation: {"confidence": "medium", "note": "Dual-wield with Death Wish.", "single": [{"name": "Charge", "icon": "ability_warrior_charge", "note": "Opener."}, {"name": "Battle Shout", "icon": "ability_warrior_battleshout", "note": "Before the pull."}, {"name": "Death Wish", "icon": "spell_shadow_deathpact", "note": "On cooldown."}, {"name": "Heroic Strike", "icon": "ability_rogue_ambush", "note": "Rage dump."}, {"name": "Execute", "icon": "inv_sword_48", "note": "Below 20% health."}]},
    },
  ],
};
// =============================================================================
// Level-60 builds (51 points), added 2026-10-08. Most are our own proposals from
// Wowhead's live Forever trees (no guide had Forever level-60 builds yet); each
// was validated (names, max ranks, row gates, prerequisites, 51 points) against
// that data before saving. Re-check them after launch.
// =============================================================================
