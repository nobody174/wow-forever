// Shaman layout for builds.html: specs, builds, cheat sheets and macros (class-macros.js, from data.py).
// The addon's recommended Shaman builds are read from BUILDS below (addon/tools/gen_talent_data.py): one build per line.
(function () {
  "use strict";
  // spec, name, split (Ele/Enh/Resto), short line, why, warning, talent code, source keys, icon
  var SRC = {
    "wE": ["Wowhead: Enhancement talent builds (Yebb, checked 8 Dec)","https://www.wowhead.com/forever/guide/classes/shaman/enhancement/talent-builds-pve-dps"],
    "wR": ["Wowhead: Restoration talent builds (Woah, updated 24 Nov)","https://www.wowhead.com/forever/guide/classes/shaman/restoration/talent-builds-pve-healer"],
    "wL": ["Wowhead: Enhancement leveling guide (Drakanthos, user guide, updated 20 Oct)","https://www.wowhead.com/forever/guide/enhancement-shaman-leveling-guide-for-wow-forever-35070"],
    "cc": ["ConquestCapped: Enhancement talents (Sibop, updated 21 Nov)","https://conquestcapped.com/guides/wow-forever/wow-forever-enhancement-shaman-talents/"],
    "me": ["Method: Restoration talents (Finduz, updated 3 Dec)","https://www.method.gg/wow-forever/class-guides/restoration-shaman/talents"],
    "be": ["wowforever.be: Restoration (updated 30 Nov)","https://wowforever.be/classes/shaman/restoration/"],
    "s60": ["60.tools: Shaman macros","https://www.60.tools/macros/shaman"],
    "fdb": ["ForeverDB: Shaman macros (data extracted 1 Dec)","https://foreverdb.net/macros/shaman"],
    "fw": ["ForeverWoW: Shaman macros (reviewed 7 Nov)","https://foreverwow.com/macros/shaman/"],
    "wcf": ["WoW Classic Forever: Shaman macros","https://wowclassicforever.info/macros/shaman/"],
    "eg": ["Endgame Tools: 19 Shaman macros (14 Nov)","https://endgametools.com/en/wow-forever/news/wow-forever-shaman-macros"],
    "wb": ["WoW Builds Forever: Shaman macros","https://wowbuildsforever.com/macros/shaman"],
    "wX": ["Wowhead: Elemental talent builds (checked 8 Dec)","https://www.wowhead.com/forever/guide/classes/shaman/elemental/talent-builds-pve-dps"],
    "wXs": ["Wowhead: Elemental stat priority","https://www.wowhead.com/forever/guide/classes/shaman/elemental/stat-priority-pve-dps"],
    "wXr": ["Wowhead: Elemental rotation","https://www.wowhead.com/forever/guide/classes/shaman/elemental/rotation-cooldowns-pve-dps"]
  };
  var OTHER = [
    ["Mobalytics: Enhancement guide (blocked the fetch)","https://mobalytics.gg/wow-forever/classes/enhancement-shaman-guide"],
    ["Mobalytics: Restoration guide (blocked the fetch)","https://mobalytics.gg/wow-forever/classes/restoration-shaman-guide"],
    ["ConquestCapped: Enhancement PvP (11/35/5, search summary only)","https://conquestcapped.com/guides/wow-forever/wow-forever-enhancement-shaman-pvp-talents/"],
    ["classicwow.gg: Enhancement overview","https://classicwow.gg/forever/guides/shaman/enhancement"],
    ["classicwowforever.com: talents","https://classicwowforever.com/talents/shaman/"],
    ["Wowhead: Restoration healing guide","https://www.wowhead.com/forever/guide/restoration-shaman-healing-guide-for-wow-forever-35071"]
  ];
  var BUILDS = [
    ["ele","Raid and dungeon: Mana Tide","31 / 4 / 16","Deep Elemental with Mana Tide Totem for the casters.","Brings a group mana cooldown. Wowhead notes Water Shield is clunky because your own crits eat its charges.","","3500331023101351-04-053150001001",["wX"],"raid"],
    ["ele","Raid: Shamanistic Focus","32 / 11 / 8","More reliable mana and a bit more damage.","Takes the shock mana discount and a bigger mana pool, with a little more crit.","","4500331023101351-05500001-053",["wX"],"dungeon"],
    ["ele","PvP: deep Elemental","33 / 18 / 0","Kiting and control with the full Elemental tree.","Lightning Mastery for burst, then down Enhancement for mobility. Takes Reverberation and Elemental Warding.","","0505301303121351-2522000130012",["wX"],"pvp"],
    ["ele","PvP: Nature's Swiftness","30 / 0 / 21","Hybrid with much better healing.","Takes Nature's Swiftness, Reverberation and Tidal Mastery.","","050530120312134--05300213140101",["wX"],"pvp"],
    ["enh","Raid","17 / 34 / 0","Full Enhancement plus a deep Elemental dip.","Little freedom in the Enhancement tree; the Elemental points add spell damage and ease mana. With more hit gear, Wowhead suggests moving 2-3 points into the hit talent.","","053303102-053030310051212251",["wE"],"raid"],
    ["enh","Raid (alternative)","17 / 32 / 2","Flurry 5/5, Maelstrom Weapon 1/5, 2 points in Tidal Focus.","Also takes Ancestral Knowledge 5/5, Rage of the Farseer, Stormstrike and Elemental Devastation. Below 6% hit, move a point from Ancestral Knowledge to Tidal Focus.","The source gives no full talent layout, so no talent tree is shown.","",["cc"],"raid"],
    ["enh","Dungeon","17 / 31 / 3","Close to the raid build, with three flexible points.","Wowhead's example puts the three free points in Tidal Focus; move them where your group needs them.","","053303102-053030310031202251-03",["wE"],"dungeon"],
    ["enh","Leveling and solo","17 / 34 / 0","Mental Dexterity, Flurry, Maelstrom Weapon, Stormstrike.","Intellect turns into attack power, and swings turn into instant Lightning Bolts. Anticipation and Toughness keep you alive. The author's 8/33/10 branch is for grouping.","A user guide, checked against an October build. No talent tree is shown; follow the order in the guide.","",["wL"],"level"],
    ["enh","PvP: control","18 / 26 / 7","Deeper Elemental for spell damage and control.","Pick this if you want to burst and lock down rather than outlast.","","05350310001-2502300130212122-050002",["wE"],"pvp"],
    ["enh","PvP: sustain","0 / 19 / 32","Deep Restoration for outlasting and supporting.","Gives up damage and control to survive longer and heal the team.","","-0512300131012-0530523315003101",["wE"],"pvp"],
    ["res","Raid, dungeon, PvP: Ghost Wolf","0 / 17 / 34","The flexible healer: instant, indoor Ghost Wolf plus Riptide.","Takes Riptide, Nature's Swiftness, Mana Tide Totem, Water Shield and Purification. Wowhead recommends it for dungeons and PvP too.","","-2552000100002-5330003315013151",["wR"],"raid"],
    ["res","Raid and dungeon (wowforever.be)","0 / 17 / 34","Same Restoration tree, different Enhancement points.","Takes Mental Dexterity and Elemental Weapons in Enhancement, next to Thundering Strikes, Ancestral Knowledge and Improved Ghost Wolf.","","-0550302000002-5330003315013151",["be"],"dungeon"],
    ["res","Raid: Restorative Totems","0 / 10 / 41","More healing and totem talents, less mobility.","Use it on fights where Ghost Wolf mobility doesn't help. The 10 Enhancement points buy crit and Intellect.","","-055-5530003315513151",["wR","be"],"raid"],
    ["res","Leveling","19 / 32 / 0","Level as a damage dealer, respec to heal.","These points are for solo killing, which a deep healing tree does slowly.","","45300310201-053030310051012251",["be"],"level"],
    ["res","Deep Restoration (Method)","no split given","Take nearly the whole Restoration tree plus Ancestral Knowledge.","Water Shield and Mana Tide for mana, Riptide mainly on the main tank, Nature's Swiftness as the emergency button.","The source gives no point layout, so no talent tree is shown.","",["me"],"raid"]
  ];
  var SHEETS = {
    "enh": {"stats":["Hit (to 8%)","Expertise (to 6.5%)","Crit","Strength","Intellect","Spell Piercing","Haste","Agility","Spell Damage","Attack Power","Spirit","Stamina"],"tip":"Wowhead calls this speculative: the beta stopped at level 30, so it is untested at 60.","rot":[["Single target",[["Magma Totem","Keep it down."],["Flame Shock","Keep it up."],["Stormstrike","On cooldown."],["Lightning Bolt","At 5 Maelstrom Weapon stacks."],["Earth Shock","Otherwise shock."],["Fire Nova","Filler if you have mana to spare."]]],["AoE",[["Magma Totem","Keep it down, hitting as many as possible."],["Fire Nova","On cooldown as far as mana allows."],["Flame Shock","On as many enemies as possible."],["Stormstrike","On cooldown."],["Lightning Bolt","At 5 Maelstrom Weapon stacks."],["Earth Shock","Otherwise shock."]]]],"foot":"Cooldown: use Rage of the Farseer together with trinkets and procs. Keep Strength of Earth and Windfury Totem up for the melee.","src":["Stat priority","https://www.wowhead.com/forever/guide/classes/shaman/enhancement/stat-priority-pve-dps","Rotation","https://www.wowhead.com/forever/guide/classes/shaman/enhancement/rotation-cooldowns-pve-dps"]},
    "res": {"stats":["Spell Healing","Crit","Haste / Cast Speed","Intellect","Spirit","MP5","Stamina"],"tip":"While leveling only, Wowhead puts Spell Damage, Hit, Spell Piercing and Strength above Stamina.","rot":[["Single target",[["Strength of Earth Totem","Keep your buff totems up."],["Windfury Totem","For the melee in your group."],["Searing Totem","Cheap passive damage."],["Riptide","Keep on the most damaged ally."],["Healing Wave","Main single heal; downrank to save mana."]]],["AoE",[["Strength of Earth Totem","Keep your buff totems up."],["Riptide","On the most damaged allies."],["Chain Heal","Aim it at Riptide targets."],["Magma Totem","Only if mana allows."],["Fire Nova","Only if mana allows."]]]],"foot":"Cooldowns: Mana Tide Totem early, at about 80% mana so nobody overcaps. Nature's Swiftness + Healing Wave is the emergency heal.","src":["Stat priority","https://www.wowhead.com/forever/guide/classes/shaman/restoration/stat-priority-pve-healer","Rotation","https://www.wowhead.com/forever/guide/classes/shaman/restoration/rotation-cooldowns-pve-healer"]},
    "ele": {"stats":["Haste / Cast Speed","Hit (to 17%)","Crit","Spell Piercing","Spell Damage","Nature / Fire Damage","Intellect","Spirit","Stamina"],"tip":"Strength only matters while leveling. Balance damage stats with Intellect and Spirit: Elemental runs out of mana.","rot":[["Single target",[["Strength of Earth Totem","Keep your buff totems up."],["Searing Totem","Efficient passive damage."],["Flame Shock","Keep it up; refresh when it ends."],["Lightning Mastery","Cooldown, once totems and Flame Shock are up."],["Chain Lightning","Only on a Clearcasting proc while Lightning Mastery is not active."],["Lightning Bolt","Filler. Downrank to save mana."]]],["AoE",[["Strength of Earth Totem","Keep your buff totems up."],["Magma Totem","Keep it down."],["Lightning Mastery","With your other cooldowns."],["Chain Lightning","On cooldown."],["Fire Nova","On cooldown."],["Flame Shock","Up to 3 targets, if mana allows."],["Lightning Bolt","Only if mana allows."]]]],"foot":"Pair Lightning Mastery with trinkets, potions and your racial. Earthbind and Stoneclaw Totem buy room when pulling packs. Bring mana potions.","src":["Stat priority","https://www.wowhead.com/forever/guide/classes/shaman/elemental/stat-priority-pve-dps","Rotation","https://www.wowhead.com/forever/guide/classes/shaman/elemental/rotation-cooldowns-pve-dps"]}
  };
  var SPELLS = {
    "Stormstrike": ["ability_shaman_stormstrike","Instantly strike for 100% weapon damage and increase the damage you deal to the target with your next Lightning Bolt, Chain Lightning, or Earth Shock spell by 20% for 12 sec."],
    "Earth Shock": ["spell_nature_earthshock","Instantly shocks the target with concussive force, causing 21 to 24 Nature damage. It also interrupts spellcasting and prevents any spell in that school from being cast for 2 sec. Causes a high amount of threat."],
    "Lightning Bolt": ["spell_nature_lightning","Casts a bolt of lightning at the target for 15 to 18 Nature damage."],
    "Chain Lightning": ["spell_nature_chainlightning","Hurls a lightning bolt at the enemy, dealing 208 to 236 Nature damage and then jumping to additional nearby enemies. Each jump reduces the damage by 30%. Affects 3 total targets."],
    "Flame Shock": ["spell_fire_flameshock","Instantly sears the target with fire, causing 29 Fire damage immediately and 28 Fire damage over 12 sec."],
    "Frost Shock": ["spell_frost_frostshock","Instantly shocks the target with frost, causing 99 to 106 Frost damage and slowing movement speed by 50%. Lasts 8 sec."],
    "Rage of the Farseer": ["spell_nature_bloodlust","Increases your attack speed by 30% for 25 sec."],
    "Berserking": ["racial_troll_berserk","Increases your spellcasting and attack speed by 10% for 15 sec."],
    "Blood Fury": ["racial_orc_berserkerstrength","Increases Attack Power and Spell Power by 10% for 15 sec."],
    "Windfury Weapon": ["spell_nature_cyclone","Imbue the Shaman's weapon with wind. Each hit has a 20% chance of granting you 2 extra attacks with 104 extra melee attack power. Lasts for 60 minutes."],
    "Flametongue Weapon": ["spell_fire_flametounge","Imbue the Shaman's weapon with fire. Each hit causes extra Fire damage, based on the speed of the weapon."],
    "Frostbrand Weapon": ["spell_frost_frostbrand","Imbue the Shaman's weapon with frost. Each hit has a chance of causing 32 additional Frost damage and slowing the target's movement speed by 25% for 8 sec. Lasts for 60 minutes."],
    "Rockbiter Weapon": ["spell_nature_rockbiter","Imbue the Shaman's weapon, increasing melee attack power by 50 and allowing melee attacks to cause additional threat when using that weapon. Lasts for 60 minutes."],
    "Strength of Earth Totem": ["spell_nature_earthbindtotem","Summons a Strength of Earth Totem with 5 health at the feet of the caster. The totem increases the strength of party or raid members within 30 yards by 7. Lasts 5 min."],
    "Lightning Mastery": ["spell_nature_unrelentingstorm","Gain mastery over Lightning, reducing the cast time of your Lightning Bolt spell by 0.5 sec, and removing the cooldown from your Chain Lightning spell. Lasts 15 sec."],
    "Windfury Totem": ["spell_nature_windfury","Summons a Windfury Totem with 5 health at the feet of the caster. The totem enhances the melee attacks of all party or raid members within 30 yards. Each main hand hit has a 20% chance of granting the attacker 1 extra attack with (95 * 1) extra melee attack power. Lasts 5 min."],
    "Mana Spring Totem": ["spell_nature_manaregentotem","Summons a Mana Spring Totem with 5 health at the feet of the caster for 5 min that restores 4 mana every 2 seconds to group members within 30 yards."],
    "Healing Stream Totem": ["inv_spear_04","Summons a Healing Stream Totem with 5 health at the feet of the caster for 5 min that heals group members within 30 yards for 5 every 2 seconds."],
    "Mana Tide Totem": ["spell_frost_summonwaterelemental","Summons a Mana Tide Totem with 5 health at the feet of the caster for 12 sec that restores 88 mana every 3 seconds to group members within 30 yards."],
    "Riptide": ["spell_nature_riptide","Heals a friendly target for 445 over 15 sec, and increases the effectiveness of your Chain Heal casts directly on that target by 25%."],
    "Chain Heal": ["spell_nature_healingwavegreater","Heals the friendly target for 246 to 281, then jumps to heal additional nearby targets. If cast on a party member, the heal will only jump to other party members. Each jump is 50% as effective as the previous target. Heals 3 total targets."],
    "Lesser Healing Wave": ["spell_nature_healingwavelesser","Heals a friendly target for 151 to 172."],
    "Healing Wave": ["spell_nature_magicimmunity","Heals a friendly target for 37 to 47."],
    "Nature's Swiftness": ["spell_nature_ravenform","When activated, your next Nature spell with a casting time less than 10 sec. becomes an instant cast spell."],
    "Cure Poison": ["spell_nature_nullifypoison","Cures 1 poison effect on the target."],
    "Cure Disease": ["spell_nature_removedisease","Cures 1 disease on the target."],
    "Lightning Shield": ["spell_nature_lightningshield","The caster is surrounded by 3 balls of lightning. When a spell, melee or ranged attack hits the caster, the attacker will be struck for 13 Nature damage. This expends one lightning ball. Only one ball will fire every few seconds."],
    "Water Shield": ["ability_shaman_watershield","The caster is surrounded by 3 globes of water. When a spell, melee, or ranged attack hits the caster or when one of the caster's spells gets a critical result, 2% of maximum mana is restored to the caster, expending one water globe. Only one globe will activate every few seconds. Lasts 10 min. Only one Elemental Shield can be active on the Shaman at any one time."],
    "Purge": ["spell_nature_purge","Purges the enemy target, removing 1 magic effect."],
    "Grounding Totem": ["spell_nature_groundingtotem","Summons a Grounding Totem with 5 health at the feet of the caster that will redirect one harmful spell cast on a nearby party member to itself every 10 seconds. Will not redirect area of effect spells. Lasts 45 sec."],
    "Tremor Totem": ["spell_nature_tremortotem","Summons a Tremor Totem with 5 health at the feet of the caster that shakes the ground around it, removing Fear, Charm and Sleep effects from party members within 30 yards. Lasts 5 min."],
    "Earthbind Totem": ["spell_nature_strengthofearthtotem02","Summons an Earthbind Totem with 5 health at the feet of the caster for 45 sec that slows the movement speed of enemies within 10 yards."],
    "Stoneclaw Totem": ["spell_nature_stoneclawtotem","Summons a Stoneclaw Totem with 480 health at the feet of the caster for 15 sec that taunts creatures within 8 yards to attack it."],
    "Ghost Wolf": ["spell_nature_spiritwolf","Turns the Shaman into a Ghost Wolf, increasing speed by 40%. Only useable outdoors."],
    "Totemic Recall": ["spell_shaman_totemrecall","Returns your totems to the earth, giving you 25% of the mana required to cast each totem destroyed by Totemic Recall."],
    "Call of the Elements": ["spell_shaman_dropall_01","Simultaneously places up to 4 totems specified in the Totem Bar."],
    "Call of the Ancestors": ["spell_shaman_dropall_02","Simultaneously places up to 4 totems specified in the Totem Bar. Can call different totems than Call of the Elements."],
    "Call of the Spirits": ["spell_shaman_dropall_03","Simultaneously places up to 4 totems specified in the Totem Bar. Can call different totems than Call of the Elements or Call of the Ancestors."],
    "Magma Totem": ["spell_fire_selfdestruct","Summons a Magma Totem with 5 health at the feet of the caster for 20 sec that causes 20 Fire damage to creatures within 8 yards every 2 seconds."],
    "Searing Totem": ["spell_fire_searingtotem","Summons a Searing Totem with 5 health at your feet for 30 sec that repeatedly attacks an enemy within 20 yards for 9 to 11 Fire damage."],
    "Fire Nova": ["spell_fire_sealoffire","Instantly inflicts 232 to 259 fire damage to enemies within 10 yd of your active Fire totem."],
    "Lightning Mastery": ["spell_nature_unrelentingstorm","Gain mastery over Lightning, reducing the cast time of your Lightning Bolt spell by 0.5 sec, and removing the cooldown from your Chain Lightning spell. Lasts 15 sec."]
  };

  var CDN = "https://wow.zamimg.com/images/wow/icons/large/";
  var PURPOSE = { raid: "inv_misc_head_dragon_01", dungeon: "inv_misc_key_03", level: "inv_misc_map_01", pvp: "ability_dualwield" };
  var GROUPS = [["raid", "Raid"], ["dungeon", "Dungeon"], ["pvp", "PvP build"], ["level", "Leveling"]];
  // Builds the source recommends for more than one use show up under each tab (by talent code).
  var ALSO = { "-2552000100002-5330003315013151": ["raid", "dungeon", "pvp"], "-0550302000002-5330003315013151": ["raid", "dungeon"],
    "3500331023101351-04-053150001001": ["raid", "dungeon"] };
  // Talent-tree order.
  var SPECS = [["ele", "Elemental", "spell_nature_lightning"], ["enh", "Enhancement", "spell_nature_lightningshield"],
    ["res", "Restoration", "spell_nature_magicimmunity"], ["all", "General", "classicon_shaman"]];
  var VIEWS = ["builds", "macros", "sources"];
  function el(t, c, x) { var e = document.createElement(t); if (c) e.className = c; if (x != null) e.textContent = x; return e; }
  function icon(n, c) { var i = el("img", c == null ? "ic" : c); i.src = CDN + n + ".jpg"; i.alt = ""; i.loading = "lazy"; return i; }
  function anchor(text, url) { var a = el("a", null, text); a.href = url; a.target = "_blank"; a.rel = "noopener"; return a; }
  function short(k) { return SRC[k][0].split(":")[0]; }
  function specName(s) { return SPECS.filter(function (x) { return x[0] === s; })[0]; }
  var tip = null;
  function hideTip() { if (tip) tip.hidden = true; }
  function showTip(b, name) {
    if (!tip) { tip = el("div", "sg-tip"); document.body.appendChild(tip); window.addEventListener("scroll", hideTip, { passive: true }); }
    tip.textContent = ""; tip.append(el("b", null, name), el("p", null, SPELLS[name][1])); tip.hidden = false;
    var r = b.getBoundingClientRect(), w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, Math.min(r.left, innerWidth - w - 8)) + "px";
    tip.style.top = (r.top - h - 8 > 8 ? r.top - h - 8 : r.bottom + 8) + "px";
  }
  function spellRow(list) {
    var row = el("div", "sg-spells");
    list.filter(function (x) { return x === ">" || SPELLS[x.split("|")[0]]; }).forEach(function (x) {
      if (x === ">") { row.append(el("span", "sg-arrow", "\u2192")); return; }
      var p = x.split("|"), name = p[0], b = el("button", "sg-spell"); b.type = "button";
      b.setAttribute("aria-label", name + ": " + SPELLS[name][1]);
      b.append(icon(SPELLS[name][0], ""), el("span", null, p[1] || ""));
      b.onmouseenter = b.onfocus = b.onclick = function () { showTip(b, name); };
      b.onmouseleave = b.onblur = hideTip;
      row.append(b);
    });
    return row;
  }
  function copyBox(text) {
    var b = el("button", "sg-code"), s = el("span", null, "Click to copy"); b.type = "button"; b.append(s, el("pre", null, text));
    b.onclick = function () {
      function done(ok) { b.classList.toggle("done", ok); s.textContent = ok ? "\u2713 Copied" : "Copy failed: select the text"; setTimeout(function () { b.classList.remove("done"); s.textContent = "Click to copy"; }, 1600); }
      if (navigator.clipboard) navigator.clipboard.writeText(text).then(function () { done(true); }, function () { done(false); });
      else done(false);
    };
    return b;
  }
  function card(spec, title, tag, line, why, note, extra, pic, sig) {
    var c = el("article", "sg-card sg-item sg-" + spec); c.dataset.s = spec;
    var h = el("h4"), n = el("span", "sg-name"); if (pic) n.append(icon(pic)); if (sig) { var g = el("i", "sig"); g.dataset.spec = sig; g.setAttribute("aria-hidden", "true"); n.append(g); } n.append(title); h.append(n, el("span", "sg-tag", tag));
    c.append(h);
    if (line) c.append(el("p", null, line));
    if (why) { var w = el("p", "sg-why"); w.append(el("b", null, "Why: "), why); c.append(w); }
    if (note) c.append(el("p", "sg-note", "\u26a0 " + note));
    c.append.apply(c, extra);
    c.dataset.q = c.textContent.toLowerCase();
    return c;
  }
  // Two sheet shapes: Shaman's (hand-written notes per step) and the generated one (spell order, other sites' stats).
  function sheet(spec) {
    var d = SHEETS[spec], own = !d.links, c = el("div", "sg-sheet sg-" + spec); c.dataset.s = spec;
    c.append(el("h4", null, specName(spec)[1] + " cheat sheet"));
    function statList(label, stats) {
      var st = el("ol", "sg-stats"); stats.forEach(function (x, i) { var l = el("li"); l.append(el("b", null, i + 1), x); st.append(l); });
      c.append(el("p", "sg-label", label), st);
    }
    (own ? [["Stat order", d.stats]] : d.stats).forEach(function (x) { statList(x[0] + (own ? "" : " (Wowhead)"), x[1]); });
    (d.others || []).forEach(function (x) { statList("Alternative (" + x[0] + ")", x[1]); });
    if ((d.others || []).length) c.append(el("p", "sg-why", d.alt || "A second opinion. Our builds follow Wowhead, so where the two disagree, use the Wowhead order."));
    if (d.tip) c.append(el("p", "sg-why", d.tip));
    d.rot.forEach(function (r) {
      var steps = r[1].map(function (s) { return typeof s === "string" ? [s, ""] : s; }), icons = [];
      steps.forEach(function (s, i) { if (i) icons.push(">"); icons.push(s[0]); });
      var list = el("ol", "sg-steps"); steps.forEach(function (s) { list.append(el("li", null, s[1] ? s[0] + ": " + s[1] : s[0])); });
      c.append(el("p", "sg-label", r[0]), spellRow(icons), list);
    });
    var links = el("div", "sg-links");
    (own ? [["Wowhead stat priority", d.src[1]], ["Wowhead rotation", d.src[3]]] : d.links).forEach(function (l) { links.append(anchor(l[0] + " \u2197", l[1])); });
    c.append(el("p", "sg-why", d.foot || "Spell order as Wowhead lists it. The conditions for each step are in the guide."), links);
    return c;
  }
  function section(root, spec, title) {
    var w = el("div", "sg-block sg-" + spec), h = el("h3"); h.dataset.s = spec; h.append(icon(specName(spec)[2]), title); w.append(h);
    var g = el("div", "sg-grid"); w.append(g); root.append(w); return g;
  }

  // --- Talent order: which talent to take at which level -----------------------
  // Wowhead's own order where its guide gives one (talent-orders.js), else ours: of the talents the build still wants
  // and the game allows, take the deepest one; at the same depth the main tree first (same rule as the addon).
  var LETTERS = "abcdefghjkmnpqrstvwzxyilou468-~!";
  function ownOrder(trees, code) {
    var parts = code.split("-"), want = trees.map(function (t, i) { return t.talents.map(function (x, k) { return +(parts[i] || "").charAt(k) || 0; }); });
    var weight = want.map(function (w) { return w.reduce(function (a, n) { return a + n; }, 0); });
    var have = trees.map(function (t) { return t.talents.map(function () { return 0; }); }), out = [];
    function allowed(i, k) {
      var x = trees[i].talents[k];
      var below = trees[i].talents.reduce(function (a, y, j) { return a + (y.row < x.row ? have[i][j] : 0); }, 0);
      return below >= (x.requiredPoints || x.row * 5) && (x.requires || []).every(function (q) {
        return trees[i].talents.some(function (y, j) { return y.id === q.id && have[i][j] >= q.qty; });
      });
    }
    for (;;) {
      var best = null;
      trees.forEach(function (t, i) {
        t.talents.forEach(function (x, k) {
          if (have[i][k] >= want[i][k] || !allowed(i, k)) return;
          var d = best && (x.row - best.row || weight[i] - weight[best.i] || best.i - i || best.col - x.col);
          if (!best || d > 0) best = { i: i, k: k, row: x.row, col: x.col };
        });
      });
      if (!best) return out;
      have[best.i][best.k]++;
      out.push([best.i, best.k]);
    }
  }
  function orderBox(raw, cls, code) {
    var d = el("details", "sg-order"), sum = el("summary", null, "Talent order: what to take, level by level"), body = el("div");
    d.append(sum, body);
    function draw() {
      var trees = window.TalentCalc.sortedTrees(raw, cls.toLowerCase()), wh = ((window.TALENT_ORDERS || {})[cls.toLowerCase()] || {})[code];
      var picks = wh ? wh[1].match(/../g).map(function (p) { return [+p[0], LETTERS.indexOf(p[1])]; }) : ownOrder(trees, code);
      var why = el("p", "sg-why");
      if (wh) why.append("Order from ", anchor("Wowhead's guide ↗", wh[0]), ".");
      else why.textContent = "Our suggested order (reach the deepest talents first): no Wowhead order for this build.";
      var list = el("ol", "sg-picks"), taken = {}, run = null;
      picks.forEach(function (p, n) {
        var x = trees[p[0]].talents[p[1]], key = p.join(":"), level = window.TalentCalc.levelFor(n + 1);
        taken[key] = (taken[key] || 0) + 1;
        if (!run || run.key !== key) {
          run = { key: key, from: level, first: taken[key], lv: el("b"), rank: el("span", "sg-rank") };
          var li = el("li"), pic = el("img"), name = el("span", null, x.name);
          pic.src = window.TalentCalc.ICON + x.icon + ".jpg"; pic.alt = ""; pic.loading = "lazy";
          li.title = (x.descriptions || {})[x.ranks.length] || "";
          name.append(el("small", null, trees[p[0]].name));
          li.append(run.lv, pic, name, run.rank);
          list.append(li);
        }
        run.lv.textContent = "Level " + (level === run.from ? level : run.from + "–" + level);
        run.rank.textContent = (taken[key] === run.first ? run.first : run.first + "–" + taken[key]) + "/" + x.ranks.length;
      });
      body.textContent = "";
      body.append(why, list);
    }
    d.addEventListener("toggle", function () { if (d.open) draw(); });
    // The "Talented" perk switch moves every level.
    document.addEventListener("wf-talented", function () { if (d.open && d.isConnected) draw(); });
    return d;
  }

  // Sub pages have their own address: #ele/builds, #res/macros, #sources
  var current = null;
  function route() { if (current) current(); }
  window.addEventListener("hashchange", route);
  function unmount() { current = null; hideTip(); }
  var OWN = null;
  // Shaman's data lives in this file; the other classes come from class-guides.js.
  function use(cls) {
    OWN = OWN || { SRC: SRC, OTHER: OTHER, BUILDS: BUILDS, SHEETS: SHEETS, SPELLS: SPELLS, SPECS: SPECS };
    var g = (window.CLASS_GUIDES || {})[cls], d = OWN;
    if (g) d = { SRC: g.src, OTHER: [], BUILDS: g.builds, SHEETS: g.sheets, SPELLS: window.CLASS_SPELLS, SPECS: g.specs };
    SRC = d.SRC; OTHER = d.OTHER; BUILDS = d.BUILDS; SHEETS = d.SHEETS; SPELLS = d.SPELLS; SPECS = d.SPECS;
    var macros = (window.CLASS_MACROS || {})[cls] || [];
    if (!g) { SPELLS = Object.assign({}, window.CLASS_SPELLS, SPELLS); return macros; }
    var n = (window.CLASS_NOTES || {})[cls];
    if (!n) return macros;
    // Hand-written notes go on top of the generated data.
    SRC = Object.assign({}, g.src, n.src);
    BUILDS = g.builds.map(function (b) { var w = n.builds[b[6]]; return w ? [b[0], w[0], b[2], w[1], w[2], b[5], b[6], b[7], b[8]] : b; });
    SPELLS = Object.assign({}, SPELLS, n.spells);
    SHEETS = {};
    Object.keys(g.sheets).forEach(function (k) { SHEETS[k] = Object.assign({}, g.sheets[k], n.sheets[k] || {}); });
    return macros;
  }
  function has(cls) { return cls === "Shaman" || !!(window.CLASS_GUIDES || {})[cls]; }
  // Which tabs a build shows under.
  function tabs(b) { return Array.isArray(b[8]) ? b[8] : ALSO[b[6]] || [b[8]]; }
  function mount(host, cls, color) {
    hideTip();
    var MACROS = use(cls), root = el("div", "sg");
    if (cls !== "Shaman" && color) root.style.setProperty("--accent", color);
    var bar = el("nav", "specs"), sub = el("nav", "specs sg-sub"), q = el("input", "sg-search");
    q.type = "search"; q.placeholder = "Search builds and macros\u2026"; q.setAttribute("aria-label", "Search");
    function button(nav, key, label, pic) { var b = el("button"); b.type = "button"; b.dataset.k = key; if (pic) b.append(icon(pic)); b.append(label); nav.append(b); return b; }
    button(bar, "", "All");
    SPECS.forEach(function (s) { button(bar, s[0], s[1], s[2]); });
    VIEWS.forEach(function (v) { button(sub, v, v.charAt(0).toUpperCase() + v.slice(1)); });
    var kinds = el("nav", "specs sg-sub");
    var kindsNote = el("p", "sg-why"); kindsNote.hidden = true;
    GROUPS.forEach(function (k) { button(kinds, k[0], k[1], PURPOSE[k[0]]); });
    var empty = el("p", "sg-why", "Nothing matches your search on this page."), pages = {};
    VIEWS.forEach(function (v) { pages[v] = el("div"); });
    var before = el("p", "sg-warn", "Community macros and ours, not all tested in game: try each before a raid. To add one: type /macro, make a new macro, pick the ? icon, paste, drag it to your bar.");
    pages.macros.append(before);
    var left = ((window.CLASS_NOTES || {})[cls] || {}).macroNote;
    if (left) pages.macros.append(el("p", "sg-why", left));

    var mounts = [], talents = null;
    // A calculator is drawn the first time its card is shown.
    function fill() {
      if (!talents) return;
      mounts.forEach(function (m) {
        if (m.done || m[0].closest("[hidden]")) return;
        m.done = true;
        window.TalentCalc.mountSync(m[0], talents, { cls: cls.toLowerCase(), compact: true, code: m[1][6], saveName: cls + " " + specName(m[1][0])[1] + ": " + m[1][1] });
        m[0].after(orderBox(talents, cls, m[1][6]));
      });
    }
    SPECS.filter(function (s) { return s[0] !== "all"; }).forEach(function (s) {
      pages.builds.append(sheet(s[0]));
      var g = section(pages.builds, s[0], s[1] + " builds");
      BUILDS.filter(function (b) { return b[0] === s[0]; }).forEach(function (b) {
        var links = el("div", "sg-links"), extra = [links];
        b[7].forEach(function (k) { links.append(anchor(short(k) + " guide \u2197", SRC[k][1])); });
        if (b[6]) { var box = el("div", "build-calc", "Loading talents\u2026"); extra.unshift(box); mounts.push([box, b]); }
        var c = card(s[0], b[1], b[2], b[3], b[4], b[5], extra, PURPOSE[tabs(b)[0]], b[6] && window.TalentCalc ? window.TalentCalc.specOf(cls.toLowerCase(), b[6]) : "");
        c.dataset.t = tabs(b).join(" ");
        g.append(c);
      });
    });
    SPECS.forEach(function (s) {
      var list = MACROS.filter(function (m) { return m[0] === s[0]; }), groups = [];
      list.forEach(function (m) { if (groups.indexOf(m[1]) < 0) groups.push(m[1]); });
      groups.forEach(function (gr) {
        var g = section(pages.macros, s[0], s[1] + ": " + gr);
        list.filter(function (m) { return m[1] === gr; }).forEach(function (m) {
          var src = el("p", "sg-why", "Source: ");
          m[7].forEach(function (k, i) { if (i) src.append(", "); src.append(anchor(short(k), SRC[k][1])); });
          if (!m[7].length) src.textContent = "Source: Road to Forever macros";
          var c = card(s[0], m[2], m[6].length + "/255", m[3], m[4], m[5], [spellRow(m[8]), copyBox(m[6]), src]);
          c.dataset.q += " " + gr.toLowerCase() + " " + m[8].join(" ").toLowerCase();
          g.append(c);
        });
      });
    });
    [["Used for this page", Object.keys(SRC).map(function (k) { return SRC[k]; })], ["Found but not usable or only seen in search results", OTHER]].forEach(function (x) {
      var box = el("div", "sg-sheet"), ul = el("ul"); box.append(el("h4", null, x[0]), ul);
      x[1].forEach(function (v) { var li = el("li"); li.append(anchor(v[0], v[1])); ul.append(li); });
      if (x[1].length) pages.sources.append(box);
    });
    root.append(bar, sub, kinds, kindsNote, q, empty, pages.builds, pages.macros, pages.sources);
    host.textContent = ""; host.append(root);

    var spec = "", view = "builds", kind = "raid";
    function filter() {
      var t = q.value.trim().toLowerCase();
      root.querySelectorAll(".sg-item").forEach(function (c) { c.hidden = !((!spec || c.dataset.s === spec) && (!c.dataset.t || c.dataset.t.split(" ").indexOf(kind) >= 0) && c.dataset.q.indexOf(t) >= 0); });
      root.querySelectorAll(".sg-block").forEach(function (b) { b.hidden = !b.querySelector(".sg-item:not([hidden])"); });
      pages.builds.querySelectorAll(".sg-sheet").forEach(function (c) { c.hidden = !!t || (!!spec && c.dataset.s !== spec); });
      empty.hidden = view === "sources" || !!pages[view].querySelector(".sg-item:not([hidden])");
      empty.textContent = t ? "Nothing matches your search on this tab." : "No build for this yet.";
      fill();
    }
    current = function () {
      var p = location.hash.slice(1).split("/"), f = specName(p[0]) ? p.shift() : "";
      spec = f; view = VIEWS.indexOf(p[0]) < 0 ? "builds" : p[0];
      kind = GROUPS.some(function (k) { return k[0] === p[1]; }) ? p[1] : "raid";
      if (spec === "all" && view === "builds") view = "macros";
      VIEWS.forEach(function (x) { pages[x].hidden = x !== view; });
      q.hidden = view === "sources";
      bar.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(view !== "sources" && b.dataset.k === spec)); });
      sub.querySelectorAll("button").forEach(function (b) { b.setAttribute("aria-pressed", String(b.dataset.k === view)); b.disabled = spec === "all" && b.dataset.k === "builds"; });
      kinds.hidden = view !== "builds";
      kinds.querySelectorAll("button").forEach(function (b) {
        b.setAttribute("aria-pressed", String(b.dataset.k === kind));
        b.disabled = !BUILDS.some(function (x) { return (!spec || x[0] === spec) && tabs(x).indexOf(b.dataset.k) >= 0; });
        if (b.disabled) b.title = "No " + b.textContent.toLowerCase() + " for this spec yet"; else b.removeAttribute("title");
      });
      var offKinds = [].filter.call(kinds.querySelectorAll("button"), function (b) { return b.disabled; }).map(function (b) { return b.textContent.toLowerCase(); });
      var sb = spec && spec !== "all" ? bar.querySelector('button[data-k="' + spec + '"]') : null;
      kindsNote.textContent = offKinds.length ? "No " + offKinds.join(" or ") + " build yet for " + (sb ? sb.textContent : cls) + "." : "";
      kindsNote.hidden = view !== "builds" || !offKinds.length;
      root.querySelectorAll("h3[data-s]").forEach(function (h) { h.hidden = view === "builds" && !!spec; });
      hideTip(); filter();
    };
    function go(f, v, k) { location.hash = v === "sources" ? v : (f ? f + "/" : "") + v + (v === "builds" ? "/" + (k || kind) : ""); }
    bar.onclick = function (e) { var b = e.target.closest("button"); if (b) go(b.dataset.k, view === "sources" ? "builds" : view); };
    sub.onclick = function (e) { var b = e.target.closest("button"); if (b) go(spec, b.dataset.k); };
    kinds.onclick = function (e) { var b = e.target.closest("button"); if (b) go(spec, "builds", b.dataset.k); };
    q.oninput = filter;
    current();

    var TC = window.TalentCalc;
    function failed() { mounts.forEach(function (m) { m[0].textContent = "Talent calculator could not load."; }); }
    if (!TC) return failed();
    TC.load().then(function (raw) {
      if (!root.isConnected) return;
      talents = raw;
      fill();
    }, failed);
  }
  window.ClassPage = { has: has, mount: mount, unmount: unmount };
})();
