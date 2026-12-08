"""Write enchants60.js, the level 60 data behind professions.html.

    python tools/build_enchants60.py

Inputs (not committed, in tools/cache/enchants60/):
  picks.json    the first pick per slot on each ForeverChanges level 60 spec page
  catalog.json  every enchant from foreverchanges.pro/professions/enchanting
  (armor kits and scopes are written out below, from the same site's leatherworking and engineering pages)

ForeverChanges' pick is first, unless an enchant beats it in the same stats: then that one is first and theirs
second. Everything else is OUR ranking: the ordered lists below. A slot shows fewer than four when there is nothing sensible left to add.
"""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "tools", "cache", "enchants60")
OUT = os.path.join(ROOT, "enchants60.js")

catalog = json.load(open(os.path.join(CACHE, "catalog.json"), encoding="utf-8"))
ITEMS = catalog.pop("_items")
picks = json.load(open(os.path.join(CACHE, "picks.json"), encoding="utf-8"))

# page -> (class, spec shown on the site, role, glove school)
SPECS = [
    ("priest_holy", "Priest", "Holy", "heal", None), ("priest", "Priest", "Shadow", "spell", "Shadow"),
    ("warlock", "Warlock", "All specs", "spell", "Shadow"),
    ("mage_arcane", "Mage", "Arcane", "spell", "Arcane"), ("mage_fire", "Mage", "Fire", "spell", "Fire"),
    ("mage", "Mage", "Frost", "spell", "Frost"),
    ("rogue_assassination", "Rogue", "Assassination", "agi", None), ("rogue", "Rogue", "Combat", "agi", None),
    ("druid_balance", "Druid", "Balance", "spell", "Arcane"), ("druid", "Druid", "Feral (damage)", "agi", None),
    ("druid_tank", "Druid", "Feral (tank)", "tank", None), ("druid_restoration", "Druid", "Restoration", "heal", None),
    ("shaman", "Shaman", "Elemental", "spell", "Natural"), ("shaman_enhancement", "Shaman", "Enhancement", "str", None),
    ("shaman_restoration", "Shaman", "Restoration", "heal", None),
    ("hunter", "Hunter", "All specs", "agi", None),
    ("paladin_holy", "Paladin", "Holy", "heal", None), ("paladin_tank", "Paladin", "Protection", "tank", None),
    ("paladin", "Paladin", "Retribution", "str", None),
    ("warrior", "Warrior", "Arms and Fury", "str", None), ("warrior_tank", "Warrior", "Protection", "tank", None),
]

E = "Enchant "


def names(group, *shorts):
    return [E + group + " - " + s for s in shorts]


# OUR ranking, best first. Only names; values and sources come from the catalogue.
STR_NECK = names("Necklace", "Strength", "Agility")
RANK = {
    "agi": {
        "Necklace": names("Necklace", "Agility", "Strength"),
        "Cloak": names("Cloak", "Agility", "Lesser Agility", "Superior Defense"),
        "Chest": names("Chest", "Greater Stats", "Stats", "Lesser Stats", "Major Stamina"),
        "Bracer": names("Bracer", "Superior Agility", "Superior Strength", "Greater Agility", "Agility", "Lesser Agility"),
        "Gloves": names("Gloves", "Superior Agility", "Greater Agility", "Agility", "Minor Haste"),
        "Boots": names("Boots", "Greater Agility", "Agility", "Lesser Agility"),
        "Weapon": names("Weapon", "Crusader", "Agility", "Superior Striking"),
        "2H Weapon": names("2H Weapon", "Agility", "Superior Impact", "Lesser Agility", "Greater Impact"),
        "Hands, Legs": ["Forceful Thick Armor Kit", "Forceful Heavy Armor Kit", "Rugged Armor Kit"],
        "Ranged": ["Sniper Scope", "Deadly Scope"],
    },
    "str": {
        "Necklace": STR_NECK,
        "Cloak": names("Cloak", "Agility", "Lesser Agility", "Superior Defense"),
        "Chest": names("Chest", "Greater Stats", "Stats", "Lesser Stats", "Major Stamina"),
        "Bracer": names("Bracer", "Superior Strength", "Greater Strength", "Strength", "Superior Stamina"),
        "Gloves": names("Gloves", "Superior Strength", "Greater Strength", "Strength", "Greater Agility"),
        "Boots": names("Boots", "Greater Agility", "Greater Stamina", "Agility"),
        "Weapon": names("Weapon", "Crusader", "Strength", "Superior Striking", "Fiery Weapon"),
        "2H Weapon": names("2H Weapon", "Strength", "Superior Impact", "Lesser Strength", "Greater Impact"),
        "Shield": names("Shield", "Greater Stamina", "Stamina", "Lesser Stamina"),
        "Hands, Legs": ["Forceful Thick Armor Kit", "Forceful Heavy Armor Kit", "Rugged Armor Kit"],
    },
    "tank": {
        "Necklace": names("Necklace", "Deflection"),
        "Cloak": names("Cloak", "Superior Defense", "Dodge", "Greater Defense", "Greater Resistance"),
        "Chest": names("Chest", "Major Stamina", "Greater Stats", "Superior Stamina"),
        "Bracer": names("Bracer", "Superior Stamina", "Superior Deflection", "Greater Stamina", "Deflection"),
        "Gloves": names("Gloves", "Superior Agility", "Greater Agility", "Agility"),
        "Boots": names("Boots", "Greater Stamina", "Greater Agility", "Stamina"),
        "Weapon": names("Weapon", "Crusader", "Agility", "Strength"),
        "2H Weapon": names("2H Weapon", "Agility", "Superior Impact", "Lesser Agility"),
        "Shield": names("Shield", "Greater Stamina", "Lesser Block", "Stamina"),
        "Hands, Legs": ["Rugged Armor Kit", "Thick Armor Kit", "Heavy Armor Kit"],
    },
    "spell": {
        "Necklace": names("Necklace", "Spell Power"),
        "Cloak": names("Cloak", "Superior Defense", "Greater Resistance", "Greater Defense"),
        "Chest": names("Chest", "Greater Stats", "Major Intellect", "Stats", "Superior Intellect"),
        "Bracer": names("Bracer", "Greater Spellpower", "Superior Intellect", "Mana Regeneration", "Greater Intellect"),
        "Gloves": [],  # the school enchant is set per spec
        "Boots": names("Boots", "Greater Stamina", "Spirit", "Stamina"),
        "Weapon": names("Weapon", "Spell Power", "Mighty Intellect", "Revelation"),
        "2H Weapon": names("2H Weapon", "Spellblasting", "Mighty Spell Power", "Major Intellect"),
        "Shield": names("Shield", "Superior Spirit", "Greater Stamina", "Greater Spirit"),
        "Off-Hand": names("Off-Hand", "Wisdom"),
        "Hands, Legs": ["Mystic Rugged Armor Kit", "Mystic Heavy Armor Kit", "Rugged Armor Kit"],
    },
    "heal": {
        "Necklace": names("Necklace", "Healing Power"),
        "Cloak": names("Cloak", "Superior Defense", "Greater Resistance", "Greater Defense"),
        "Chest": names("Chest", "Major Intellect", "Greater Stats", "Superior Intellect"),
        "Bracer": names("Bracer", "Healing Power", "Mana Regeneration", "Superior Intellect", "Lesser Healing Power"),
        "Gloves": names("Gloves", "Healing Power"),
        "Boots": names("Boots", "Spirit", "Greater Stamina", "Lesser Spirit"),
        "Weapon": names("Weapon", "Healing Power", "Mighty Spirit", "Mighty Intellect"),
        "2H Weapon": names("2H Weapon", "Mighty Healing Power", "Major Intellect", "Major Spirit"),
        "Shield": names("Shield", "Superior Spirit", "Greater Spirit", "Greater Stamina"),
        "Off-Hand": names("Off-Hand", "Wisdom"),
        "Hands, Legs": ["Mystic Rugged Armor Kit", "Mystic Heavy Armor Kit", "Rugged Armor Kit"],
    },
}


def optional(role, cls, group):
    """Taste or situation: shown as "your call", never ranked."""
    out = []
    if group == "Boots":
        out += names("Boots", "Speed", "Minor Speed")
    if group == "Cloak" and role in ("agi", "str", "spell"):
        out += names("Cloak", "Subtlety")
    if group == "Cloak" and (cls == "Rogue" or (cls == "Druid" and role == "agi")):
        out += names("Cloak", "Stealth")
    if group == "Gloves" and role == "tank":
        out += names("Gloves", "Threat")
    if group == "Gloves" and role != "tank":
        out += names("Gloves", "Riding Skill")
    if group == "Weapon" and role == "tank":
        out += names("Weapon", "Lifestealing")
    return out


RAIDS = {"Molten Core", "Onyxia's Lair", "Blackwing Lair", "Zul'Gurub", "Ruins of Ahn'Qiraj", "Ahn'Qiraj Temple", "Naxxramas"}


def vendors(src):
    who = " and ".join("%s in %s" % (v["npc"], v["zone"]) for v in src.get("vendors", [])[:2])
    cost = src.get("cost")
    return who + (" for %s %s" % (cost["amount"], cost["currency"]) if cost and "currency" in cost else "")


def enchant(name):
    r = catalog[name]
    src = r.get("source") or {}
    if src.get("vendors"):
        kind, how = ("favor" if "currency" in (src.get("cost") or {}) else "vendor"), "Formula sold by %s." % vendors(src)
    elif src.get("drops"):
        kind = "drop"
        how = "Formula drops from %s." % " and ".join("%s in %s" % (d["npc"], d["zone"]) for d in src["drops"][:2])
    elif src.get("places"):
        kind, how = "drop", "Formula found in %s." % ", ".join(p["zone"] for p in src["places"][:3])
    elif r.get("formula"):
        kind, how = "unknown", "Nobody has reported where the formula comes from yet."
    else:
        kind, how = "trainer", "Taught by an Enchanting trainer."
    zones = [x["zone"] for x in src.get("drops", [])] + [x["zone"] for x in src.get("places", [])]
    raid = sorted({z for z in zones if z in RAIDS}) if zones and not src.get("vendors") and all(z in RAIDS for z in zones) else []
    text = r.get("text") or ""
    if name.endswith("Boots - Speed"):
        text = "Faster movement"
    if name.endswith("Boots - Minor Speed"):
        text = "Slightly faster movement"
    return {"name": name, "prof": "Enchanting", "skill": r["learn"], "slot": GROUP_SLOT[r["group"]], "eff": text,
            "src": kind, "how": how, "raid": ", ".join(raid), "mats": [[ITEMS[str(x["id"])], x["count"]] for x in r["reagents"]]}


GROUP_SLOT = {"Necklace": "Neck", "Cloak": "Back", "Chest": "Chest", "Bracer": "Wrist", "Gloves": "Hands",
              "Boots": "Feet", "Weapon": "Weapon", "2H Weapon": "2H Weapon", "Shield": "Shield", "Off-Hand": "Off-Hand"}

MAT_IDS = {}
for r in catalog.values():
    for x in r["reagents"]:
        MAT_IDS[ITEMS[str(x["id"])]] = x["id"]


def kit(prof, name, skill, slot, eff, src, how, mats):
    for mat, item, _ in mats:
        MAT_IDS[mat] = item
    return {"name": name, "prof": prof, "skill": skill, "slot": slot, "eff": eff, "src": src, "how": how,
            "mats": [[m, c] for m, _, c in mats]}


FAVOR_KIT = "Pattern sold by Daniel Stitchsong in Redridge Mountains and Pawani in The Barrens for %d Merchant's Favor."
OTHER = [
    kit("Leatherworking", "Heavy Armor Kit", 125, "Hands, Legs", "+3 Stamina, +24 Armor", "trainer",
        "Taught by a Leatherworking trainer.", [("Heavy Leather", 4234, 5), ("Fine Thread", 2321, 1)]),
    kit("Leatherworking", "Thick Armor Kit", 175, "Hands, Legs", "+4 Stamina, +32 Armor", "trainer",
        "Taught by a Leatherworking trainer.", [("Thick Leather", 4304, 5), ("Silken Thread", 4291, 1)]),
    kit("Leatherworking", "Rugged Armor Kit", 225, "Hands, Legs", "+5 Stamina, +40 Armor", "trainer",
        "Taught by a Leatherworking trainer.", [("Rugged Leather", 8170, 5)]),
    kit("Leatherworking", "Forceful Heavy Armor Kit", 135, "Hands, Legs", "+6 Attack Power, +24 Armor", "vendor",
        "Pattern sold by Saenorion in Darnassus and Mahu in Thunder Bluff.",
        [("Heavy Armor Kit", 4265, 1), ("Soul Dust", 11083, 2), ("Elixir of Giant Growth", 6662, 2)]),
    kit("Leatherworking", "Mystic Heavy Armor Kit", 135, "Hands, Legs", "+4 Spell Power, +24 Armor", "vendor",
        "Pattern sold by Saenorion in Darnassus and Mahu in Thunder Bluff.",
        [("Heavy Armor Kit", 4265, 1), ("Soul Dust", 11083, 2), ("Lesser Mana Potion", 3385, 2)]),
    kit("Leatherworking", "Forceful Thick Armor Kit", 185, "Hands, Legs", "+8 Attack Power, +32 Armor", "favor",
        FAVOR_KIT % 60, [("Thick Armor Kit", 8173, 1), ("Vision Dust", 11137, 2), ("Elixir of Ogre Strength", 3391, 2)]),
    kit("Leatherworking", "Mystic Rugged Armor Kit", 235, "Hands, Legs", "+6 Spell Power, +40 Armor", "favor",
        FAVOR_KIT % 90, [("Rugged Armor Kit", 15564, 1), ("Dream Dust", 11176, 2), ("Major Mana Potion", 13444, 2),
                         ("Pristine Scale", 249429, 1), ("Fel Hide", 248824, 1)]),
]

OTHER += [
    kit("Engineering", "Sniper Scope", 240, "Ranged", "+7 damage", "drop",
        "Schematic drops from Thunderstomp Stegodon in Un'Goro Crater and Dreadmaul Ogre Mage in Blasted Lands.",
        [("Mithril Tube", 10559, 1), ("Star Ruby", 7910, 1), ("Truesilver Bar", 6037, 2)]),
    kit("Engineering", "Deadly Scope", 210, "Ranged", "+5 damage", "vendor",
        "Schematic sold by Knaz Blunderflame in Stranglethorn Vale and Yuka Screwspigot in Burning Steppes, limited stock.",
        [("Mithril Tube", 10559, 1), ("Aquamarine", 7909, 2), ("Thick Leather", 4304, 2)]),
]
KITS = {r["name"]: r for r in OTHER}


def recipe(name):
    return KITS[name] if name in KITS else enchant(name)


def group_of(name):
    if name.startswith(E):
        return catalog[name]["group"]
    return "Ranged" if "Scope" in name else "Hands, Legs"


ALWAYS = {"Necklace", "Cloak", "Chest", "Bracer", "Gloves", "Hands, Legs", "Boots"}


def stats(eff):
    """{"agility": 5} from "+5 Agility", "Agility +5" or "Agility +5, ..."."""
    out = {}
    for part in eff.replace(" and ", ", ").split(","):
        number = "".join(c for c in part if c.isdigit())
        word = " ".join(w for w in part.split() if w.isalpha())
        if number and word:
            out[word.lower()] = int(number)
    return out


def stronger(a, b):
    """True when a gives everything b gives, in the same stats, and more of at least one."""
    x, y = stats(a), stats(b)
    return bool(y) and all(k in x and x[k] >= v for k, v in y.items()) and any(x[k] > v for k, v in y.items())


ORDER = ["Necklace", "Cloak", "Chest", "Bracer", "Gloves", "Hands, Legs", "Boots", "Weapon", "2H Weapon",
         "Off-Hand", "Shield", "Ranged"]
recipes, spec_rows, firsts = {}, [], {}
for key, cls, spec, role, school in SPECS:
    first = {}
    for heading, name, _ in picks[key]:
        # Weapons go by the page's heading, not the enchant's name: Crusader is an "Enchant Weapon" but also
        # the two-hander pick for Retribution, Arms/Fury and Enhancement.
        hands = [g for word, g in (("Two-hand", "2H Weapon"), ("Main hand", "Weapon")) if word in heading]
        for group in hands or [group_of(name)]:
            first[group] = name
    slots = []
    for group in ORDER:
        dual = group == "Weapon" and (cls == "Hunter" or (cls == "Warrior" and role == "str"))  # they can dual-wield; no pick listed
        if group not in first and group not in ALWAYS and not dual:
            continue
        ranked = RANK[role].get(group, [])
        if group == "Gloves" and role == "spell":
            ranked = names("Gloves", school + " Power")
        if cls == "Hunter" and group == "Weapon":
            ranked = names("Weapon", "Agility")  # stat only: melee procs do little for a ranged class
        # Only enchants somebody can actually learn are ranked. A recipe with no confirmed source is still
        # shown, after the numbered places and marked as not confirmed.
        unconfirmed = [n for n in ranked if n in catalog and recipe(n)["src"] == "unknown" and n != first.get(group)]
        known = [n for n in ranked if (n in KITS or n in catalog) and (recipe(n)["src"] != "unknown" or n == first.get(group))]
        top = first.get(group) or (known[0] if known else None)
        if not top:
            continue
        # Owner's rule: when something beats the published pick in the same stats, it goes first and
        # the published pick second. Procs and speed have no numbers to compare, so theirs stays first.
        published = first.get(group)
        better = []
        if published:
            eff = recipe(published)["eff"]
            # A raid-only formula is never put above the published pick.
            better = [n for n in known if stronger(recipe(n)["eff"], eff) and not recipe(n).get("raid")]
            better.sort(key=lambda n: -sum(stats(recipe(n)["eff"]).get(k, 0) for k in stats(eff)))
        order = better[:1] + [top] + better[1:] + [n for n in known if n != top and n not in better]
        chosen = order[:4]
        extra = [n for n in optional(role, cls, group) if n in catalog and n not in chosen and n not in unconfirmed]
        # An enchant nobody can learn yet is "not confirmed", even when it would otherwise be "your call".
        unconfirmed += [n for n in extra if recipe(n)["src"] == "unknown"]
        extra = [n for n in extra if n not in unconfirmed]
        for n in chosen + extra + unconfirmed:
            recipes[n] = recipe(n)
        # The row we recommend: the first one, except on boots, where the owner always wants movement
        # speed. The stronger Speed takes over by itself once its recipe source is known.
        recommend = chosen[0]
        if group == "Boots":
            speed = [n for n in names("Boots", "Speed", "Minor Speed") if n in chosen + extra]
            recommend = speed[0] if speed else recommend
        if group in first:
            firsts.setdefault(chosen[0], []).append(cls + " " + spec)
        slots.append({"slot": GROUP_SLOT.get(group, recipes[top]["slot"]), "picks": chosen, "optional": extra, "unconfirmed": unconfirmed, "ours": group not in first,
                      "published": published, "recommend": recommend, "stronger": [n for n in chosen if n in better]})
    spec_rows.append({"cls": cls, "spec": spec, "slots": slots})

for name, specs in firsts.items():
    recipes[name]["specs"] = specs
used_mats = sorted({m for r in recipes.values() for m, _ in r["mats"]})
data = {"recipes": list(recipes.values()), "specs": spec_rows, "mats": [[m, MAT_IDS[m]] for m in used_mats]}
with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write("/* Generated by tools/build_enchants60.py. Do not edit by hand.\n"
            "   ForeverChanges' level 60 pick per slot (second when something is stronger in the same stats); the rest is our ranking. */\n")
    f.write("window.ENCH60 = " + json.dumps(data, ensure_ascii=False, separators=(",", ":")) + ";\n")
print("%d specs, %d recipes, %d materials, %d bytes" % (len(spec_rows), len(recipes), len(used_mats), os.path.getsize(OUT)))
