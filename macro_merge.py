"""Joins data.py's two macro lists (CLASSES and <CLASS>_PAGE_MACROS) and drops the duplicates.

A page macro is a duplicate when macros already kept for the class cast the same spells and, together, have every
feature it has (mouseover, focus, modifier key, sequence, ...). The CLASSES macro wins: it has the stable addon id and
the owner's targeting style. The dropped macro's description moves over to it.
"""
import re

# data.py section name -> spec ids on builds.html ("all" = the General tab).
SECTION_SPEC = {
    "Shaman": {"Elemental": "ele", "Enhancement": "enh", "Restoration": "res"},
    "Druid": {"Feral": "feral-dps"},
    "Hunter": {"Beast Mastery": "beast-mastery"},
    "Paladin": {"Tank": "protection", "Healer": "holy", "DPS": "retribution"},
    "Warrior": {"Tank": "protection", "DPS": "all"},
}
# Feral is one section in data.py but two tabs on the page: these go under Feral (Tank).
BEAR = {"Maul", "Swipe", "Lacerate", "Demoralizing Roar", "Bash", "Growl", "Challenging Roar", "Frenzied Regeneration", "Enrage",
        "Primal Bite"}

COMMAND = re.compile(r"/(cast|castsequence|use|equip|equipslot|target\w*|pet\w+|cancelaura|cancelform)\b\s*(.*)")


def spells(code):
    out = set()
    for line in code.split("\n"):
        m = re.match(r"/(cast|castsequence|use)\s+(.*)", line)
        if not m:
            continue
        for part in re.split(r"[;,]", re.sub(r"\[[^\]]*\]|reset=\S+", "", m.group(2))):
            name = re.sub(r"\(Rank \d+\)", "", part).strip().lstrip("!")
            if name and not name.isdigit():
                out.add(name)
    if not out:  # pet and targeting macros: compare by the commands they run
        out = {"/" + m.group(1) for m in (COMMAND.match(line) for line in code.split("\n")) if m}
    return frozenset(out)


def features(code):
    marks = (("mouseover", "@mouseover"), ("focus", "@focus"), ("focus", "\n/focus"), ("mod", "mod:"), ("seq", "/castsequence"),
             ("cursor", "@cursor"), ("cancel", "/cancel"), ("trinket", "/use 13"), ("trinket", "/use [mod:shift] 13"),
             ("pet", "/pet"), ("stance", "stance:"), ("stop", "/stopmacro"), ("rank", "(Rank "), ("button", "button:"))
    return {key for key, text in marks if text in code}


# <CLASS>_PAGE_MACROS group label -> macro type (data.py's labels), so both lists share one set of groups.
TYPES = (
    ("Damage / offensive", "Area Bear Cat Channels Cooldowns Curses Damage Dots Finishers Melee Opener Opening Threat"),
    ("Mouseover healing / utility", "Healing Support"),
    ("Cleanse / dispel", "Dispel|Dispel and rescue"),
    ("Buffs", "Buffs|Blessings and auras|Shouts and rage|Totems|Totems and movement|Totems and shields|Weapons and totems"),
    ("Panic / defensive", "Defence Survival"),
    ("Class QoL", "Conjuring Control Demon Form Forms Movement Pet Stones Traps Utility Weapons|Interrupt and control|Interrupt and PvP"),
)
ORDER = ("Damage / offensive", "Mouseover healing / utility", "Cleanse / dispel", "Wand / auto-attack", "Buffs",
         "Panic / defensive", "Targeting helpers", "Class QoL", "Focus", "Misc / UI")


def kind(label):
    for name, labels in TYPES:
        parts = labels.split("|")
        if label in parts or label in parts[0].split():
            return name
    if label in ORDER:
        return label
    raise KeyError("macro_merge: unknown macro group " + label)


def merge(cls, own_sections, page_macros):
    """Page tuples for one class: (spec, type, name, line, why, warning, code, sources, spell icons)."""
    kept, by_spells = [], {}
    for section in own_sections:
        spec = SECTION_SPEC.get(cls, {}).get(section["spec"], section["spec"].lower())
        if section["spec"] in ("Shared", "General"):
            spec = "all"
        for group in section["groups"]:
            for m in group["macros"]:
                if not m.get("code"):
                    continue
                tab = "feral-tank" if spec == "feral-dps" and (spells(m["code"]) & BEAR or "Bear" in m["name"]) else spec
                item = {"own": True, "t": [tab, group["type"], m["name"], "", "", m.get("note") or "", m["code"], [],
                                           sorted(spells(m["code"]) - {s for s in spells(m["code"]) if s[0] == "/"})]}
                kept.append(item)
                by_spells.setdefault(spells(m["code"]), []).append(item)
    dropped = []
    for t in page_macros:
        t = list(t[:9])
        t[1] = kind(t[1])
        key = spells(t[6])
        same = by_spells.get(key, [])
        if same and features(t[6]) <= set().union(*(features(x["t"][6]) for x in same)):
            best = max(same, key=lambda x: len(features(x["t"][6]) & features(t[6])))
            dropped.append((t[2], best["t"][2]))
            if not best["t"][3]:
                best["t"][3], best["t"][4] = t[3], t[4]
                best["t"][8] = t[8] or best["t"][8]
            continue
        item = {"own": False, "t": t}
        kept.append(item)
        by_spells.setdefault(key, []).append(item)
    return sorted((x["t"] for x in kept), key=lambda t: ORDER.index(t[1])), dropped
