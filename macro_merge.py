"""Joins data.py's two macro lists (CLASSES and <CLASS>_PAGE_MACROS) and drops the duplicates.

A page macro is a duplicate when macros already kept for the class cast the same spells and, together, have every
feature it has (mouseover, focus, modifier key, sequence, ...). The CLASSES macro wins: it has the stable addon id and
the owner's targeting style. The dropped macro's description moves over to it.
"""
import re

# Sections per class, in talent tree order, after "General".
SPECS = {
    "Priest": ("Discipline", "Holy", "Shadow"), "Warlock": ("Affliction", "Demonology", "Destruction"),
    "Mage": ("Arcane", "Fire", "Frost"), "Rogue": ("Assassination", "Combat", "Subtlety"),
    "Druid": ("Balance", "Feral", "Restoration"), "Shaman": ("Elemental", "Enhancement", "Restoration"),
    "Hunter": ("Beast Mastery", "Marksmanship", "Survival"), "Paladin": ("Holy", "Protection", "Retribution"),
    "Warrior": ("Arms", "Fury", "Protection"),
}
# data.py's own section names that are not spec names.
RENAME = {"Shared": "General", ("Paladin", "Tank"): "Protection", ("Paladin", "Healer"): "Holy",
          ("Paladin", "DPS"): "Retribution", ("Warrior", "Tank"): "Protection"}
# Single macros that belong to one spec although data.py lists them under a wider section.
MOVE = {
    ("Mage", "Ice Block (press again to cancel)"): "Frost", ("Shaman", "Riptide"): "Restoration",
    ("Warrior", "Mortal Strike"): "Arms", ("Warrior", "Sweeping Strikes (to Battle)"): "Arms",
    ("Warrior", "Bloodthirst"): "Fury", ("Warrior", "Whirlwind (to Berserker)"): "Fury",
}
# Section name -> spec id on builds.html where it isn't the lower-cased name ("all" = the General tab).
TAB = {"General": "all", ("Shaman", "Elemental"): "ele", ("Shaman", "Enhancement"): "enh", ("Shaman", "Restoration"): "res",
       ("Druid", "Feral"): "feral-dps", ("Hunter", "Beast Mastery"): "beast-mastery"}
# Feral is one section here but two tabs on the page: these go under Feral (Tank).
BEAR = {"Maul", "Swipe", "Lacerate", "Demoralizing Roar", "Bash", "Growl", "Challenging Roar", "Frenzied Regeneration",
        "Enrage", "Primal Bite"}


def tab_of(cls, section):
    return TAB.get((cls, section)) or TAB.get(section) or section.lower()


def section_of(cls, tab):
    for name in ("General",) + SPECS[cls]:
        if tab_of(cls, name) == tab or (tab == "feral-tank" and name == "Feral"):
            return name
    raise KeyError("macro_merge: %s has no spec tab %s" % (cls, tab))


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


def regroup(cls, own_sections):
    """{section name: {type: [macro]}} for data.py's own macros."""
    out = {}
    for section in own_sections:
        for group in section["groups"]:
            for m in group["macros"]:
                name = MOVE.get((cls, m["name"])) or RENAME.get((cls, section["spec"])) or RENAME.get(section["spec"]) or section["spec"]
                if name not in ("General",) + SPECS[cls]:
                    raise KeyError("macro_merge: %s: unsorted macro %s in %s" % (cls, m["name"], name))
                out.setdefault(name, {}).setdefault(group["type"], []).append(m)
    return out


def merge(cls, own, page_macros):
    """Page tuples for one class: (spec, type, name, line, why, warning, code, sources, spell icons)."""
    kept, by_spells = [], {}
    for section, groups in own.items():
        for group, macros in groups.items():
            for m in macros:
                if not m.get("code"):
                    continue
                tab = tab_of(cls, section)
                if tab == "feral-dps" and (spells(m["code"]) & BEAR or "Bear" in m["name"]):
                    tab = "feral-tank"
                item = {"own": True, "t": [tab, group, m["name"], "", "", m.get("note") or "", m["code"], [],
                                           sorted(s for s in spells(m["code"]) if s[0] != "/")]}
                kept.append(item)
                by_spells.setdefault(spells(m["code"]), []).append(item)
    dropped = []
    for full in page_macros:
        t, short = list(full[:9]), full[9]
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
        item = {"own": False, "t": t, "short": short}
        kept.append(item)
        by_spells.setdefault(key, []).append(item)
    return sorted(kept, key=lambda x: ORDER.index(x["t"][1])), dropped


# ---------------------------------------------------------------------------------------------------------------------
# No modifier keys (owner, 2026-12-10): a macro that picks a spell with Shift, Ctrl or Alt becomes one macro per
# spell (tools/nomod.py). A new macro that repeats one the class already has (same name or same spells) is left out.
# ---------------------------------------------------------------------------------------------------------------------
MODTEXT = re.compile(r"[^.]*(Shift|Ctrl|Alt\b|modifier|-click)[^.]*\.?\s*")
LETTER = {"": "", "shift": "S", "ctrl": "C", "alt": "A"}


def _clean(text):
    return MODTEXT.sub("", text or "").strip()


def _unmod(cls, c, page):
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "tools"))
    import nomod
    names, sets = set(), set()
    for section in c["sections"]:
        for group in section["groups"]:
            for m in group["macros"]:
                if m.get("code") and not nomod.has_mod(m["code"]):
                    names.add(m["name"]); sets.add(spells(m["code"]))
    for t in page:
        if not nomod.has_mod(t[6]):
            names.add(t[2]); sets.add(spells(t[6]))

    made = set()

    def new(name, code):
        # Left out when a macro of the class already casts the same spells, or another split made the same macro.
        if name in names or spells(code) in sets or code in made or (name, spells(code)) in made:
            return False
        made.update((code, (name, spells(code))))
        return True

    for section in c["sections"]:
        for group in section["groups"]:
            out = []
            for m in group["macros"]:
                if not m.get("code") or not nomod.has_mod(m["code"]):
                    out.append(m)
                    continue
                for i, (name, code, state) in enumerate(nomod.split(cls, m["name"], m["code"])):
                    if name == m["name"] and code == m["code"]:
                        out.append(m)
                        continue
                    if not new(name, code):
                        continue
                    short = (m.get("short") or m["name"])[:16] if not state else (m.get("short") or m["name"])[:15] + LETTER[state]
                    out.append(dict(m, name=name, code=code, short=short,
                                    note=_clean(m.get("note")) if name == m["name"] else ""))
            group["macros"] = out
    result = []
    for t in page:
        if not nomod.has_mod(t[6]):
            result.append(t)
            continue
        for name, code, state in nomod.split(cls, t[2], t[6]):
            if name == t[2] and code == t[6]:
                result.append(t)
                continue
            if not new(name, code):
                continue
            same = name == t[2]
            have = spells(code)
            icons = [i for i in t[8] if i.split("|")[0] in have]
            result.append((t[0], t[1], name, _clean(t[3]) if same else "", _clean(t[4]) if same else "", _clean(t[5]), code,
                           t[7], [i.split("|")[0] for i in icons], (t[9][:15] + LETTER[state]) if state else t[9]))
    return result


def apply(classes, pages, M, G):
    """Rewrites every class's sections in place (our macros + the new page macros); returns builds.html's tuples."""
    result = {}
    for c in classes:
        cls = c["name"]
        pages = dict(pages, **{cls: _unmod(cls, c, pages[cls])})
        own = regroup(cls, c["sections"])
        items = merge(cls, own, pages[cls])[0]
        for x in items:
            if x["own"]:
                continue
            tab, kind_, name, line, _why, warning, code, _src, icons = x["t"]
            icon = None
            if not code.startswith("#show"):
                icon = "Ability_GhoulFrenzy" if "/pet" in code else "INV_Misc_Gear_01"
            note = (line + " " + warning).strip()
            own.setdefault(section_of(cls, tab), {}).setdefault(kind_, []).append(M(name, code, note, short=x["short"], icon=icon))
        c["sections"] = [{"spec": s, "groups": [G(k, own[s][k]) for k in ORDER if k in own[s]]}
                         for s in ("General",) + SPECS[cls] if s in own]
        result[cls] = [x["t"] for x in items]
    return result
