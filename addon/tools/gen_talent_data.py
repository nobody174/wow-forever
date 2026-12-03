#!/usr/bin/env python3
"""Writes addon/RoadToForever/TalentData.lua: every class's three talent trees (for the Talents tab's
sandbox calculator) plus our recommended builds (the ones builds.html shows).

The trees come from the same public Wowhead Forever script the site's talent calculator loads
(https://nether.wowhead.com/forever/data/talents-classic), so the addon shows the same talents,
descriptions and link digits as talents.html. The addon itself can't reach the internet, so the data is
a snapshot: rerun this script when Wowhead changes the trees or the site's builds change.

    python addon/tools/gen_talent_data.py            # fetch + write
    python addon/tools/gen_talent_data.py --check    # exit 1 if builds.html's builds changed since the file was written
    python addon/tools/gen_talent_data.py --drift    # exit 1 if Wowhead's live trees differ from the snapshot (run before a release)

Never hand-edit TalentData.lua.
"""
import json
import re
import sys
import urllib.request
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "addon" / "RoadToForever" / "TalentData.lua"
URL = "https://nether.wowhead.com/forever/data/talents-classic"

# Same ids, tree ids and tab order as talentcalc.js CLASSES (the site's armor-type roster order).
CLASSES = [
    ("priest", "PRIEST", [(201, "Discipline"), (202, "Holy"), (203, "Shadow")]),
    ("warlock", "WARLOCK", [(302, "Affliction"), (303, "Demonology"), (301, "Destruction")]),
    ("mage", "MAGE", [(81, "Arcane"), (41, "Fire"), (61, "Frost")]),
    ("rogue", "ROGUE", [(182, "Assassination"), (181, "Combat"), (183, "Subtlety")]),
    ("druid", "DRUID", [(283, "Balance"), (281, "Feral Combat"), (282, "Restoration")]),
    ("shaman", "SHAMAN", [(261, "Elemental"), (263, "Enhancement"), (262, "Restoration")]),
    ("hunter", "HUNTER", [(361, "Beast Mastery"), (363, "Marksmanship"), (362, "Survival")]),
    ("paladin", "PALADIN", [(382, "Holy"), (383, "Protection"), (381, "Retribution")]),
    ("warrior", "WARRIOR", [(161, "Arms"), (164, "Fury"), (163, "Protection")]),
]


def lua_str(s):
    return '"' + s.replace("\\", "\\\\").replace('"', '\\"').replace("\n", " ").replace("\r", "") + '"'


def clean(text):
    text = re.sub(r"<!--.*?-->", "", text)
    text = re.sub(r"<[^>]+>", "", text)
    return re.sub(r"\s+", " ", text).strip()


def fetch():
    req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
    text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
    start = text.index('{"glyphs"')
    data, _ = json.JSONDecoder().raw_decode(text[start:])
    return data["talents"]


def js_value(text, start):
    """The JSON value that follows `start` in a site script."""
    return json.JSONDecoder().raw_decode(text, text.index(start) + len(start))[0]


def builds():
    """The builds builds.html shows: (class id, level, role, "Spec - title", code)."""
    guides = js_value((ROOT / "class-guides.js").read_text(encoding="utf-8"), "window.CLASS_GUIDES = ")
    notes = js_value((ROOT / "class-notes.js").read_text(encoding="utf-8"), "window.CLASS_NOTES = ")
    shaman = (ROOT / "shaman.js").read_text(encoding="utf-8").replace("\r\n", "\n")
    block = shaman[shaman.index("var BUILDS = ["):]
    rows = [json.loads(line.strip().rstrip(",")) for line in block[:block.index("\n  ];")].split("\n")[1:]
            if line.strip().startswith("[")]
    per_class = {"shaman": [(r[0], {"ele": "Elemental", "enh": "Enhancement", "res": "Restoration"}[r[0]],
                             "Healer" if r[0] == "res" else "DPS", r[1], r[6]) for r in rows]}
    role_of = {"Healing": "Healer", "Tanking": "Tank", "Damage": "DPS"}
    for name, g in guides.items():
        specs = {s[0]: s[1] for s in g["specs"]}
        hand = notes.get(name, {}).get("builds", {})
        per_class[name.lower()] = [(b[0], specs[b[0]], role_of[g["sheets"][b[0]]["role"]],
                                    hand[b[6]][0] if b[6] in hand else b[1], b[6]) for b in g["builds"]]
    out, seen = [], set()
    for cid, _, _ in CLASSES:
        codes = [r[4] for r in per_class[cid]]
        for _, spec, role, title, code in per_class[cid]:
            if (cid, role, code) in seen:
                continue
            seen.add((cid, role, code))
            shared = codes.count(code) > 1   # one build listed under several specs keeps no spec name
            out.append((cid, 60, role, title if shared else "%s - %s" % (spec.split(" (")[0], title), code))
    return out


def group_picks():
    """The owner's Group picks (group-builds.json, published from the site): (class id, name, by, code)."""
    path = ROOT / "group-builds.json"
    if not path.exists():
        return []
    out = []
    for p in json.loads(path.read_text(encoding="utf-8")).get("picks", []):
        cls, _, code = str(p.get("code", "")).partition("/")
        if cls in [c[0] for c in CLASSES] and re.fullmatch(r"[0-9-]*", code) and p.get("name"):
            out.append((cls, str(p["name"]), str(p.get("by") or ""), code))
    return out


def orders():
    """Wowhead's point order for the builds that have one (talent-orders.js, tools/class_guides/orders.py):
    [(code, pairs of tree digit + talent letter, one pair per point)]. Keyed by code alone, which no two classes share."""
    all_ = js_value((ROOT / "talent-orders.js").read_text(encoding="utf-8"), "window.TALENT_ORDERS = ")
    out = {}
    for cls, _, _, _, code in builds():
        entry = all_.get(cls, {}).get(code)
        if entry:
            assert out.get(code, entry[1]) == entry[1], "two classes share the code " + code
            out[code] = entry[1]
    return sorted(out.items())


def trees_lua(raw, trees):
    """Lua lines for one class's trees: `trees` = [(tree id, name)], `raw` = Wowhead's {tree id: {talent id: talent}}.
    Also used by the tests to feed the addon a small fixture in the same format."""
    lines = []
    for tid, tname in trees:
        src = raw.get(str(tid), {})
        lst = sorted(src.values(), key=lambda x: (x["row"], x["col"]))
        index = {x["id"]: k + 1 for k, x in enumerate(lst)}
        lines.append("      { name = %s, talents = {" % lua_str(tname))
        for x in lst:
            q = ",".join("{%d,%d}" % (index[r["id"]], r["qty"]) for r in x.get("requires", []))
            descs = x.get("descriptions", {})
            d = ",".join(lua_str(clean(descs.get(str(i), ""))) for i in range(1, len(x["ranks"]) + 1))
            p = x.get("requiredPoints", x["row"] * 5)
            lines.append("        {n=%s,i=%s,r=%d,c=%d,m=%d,p=%d,q={%s},d={%s}}," % (
                lua_str(x["name"]), lua_str(x["icon"]), x["row"], x["col"], len(x["ranks"]), p, q, d))
        lines.append("      } },")
    return lines


def build_text(raw):
    lines = [
        "-- TalentData.lua: GENERATED by addon/tools/gen_talent_data.py. Never hand-edit.",
        "-- Every class's three talent trees (the same data the site's talent calculator uses, from Wowhead's",
        "-- Forever calculator script, snapshot %s) and our recommended builds (from builds.html)." % date.today().isoformat(),
        "-- Talents are in link order: sorted by row, then column, so digit k of a share code is talent k.",
        "-- n name, i icon file, r row (0-based), c column (0-based), m max rank, p points needed in the tree",
        "-- below it, q prerequisites {talent number in the same tree, ranks needed}, d one description per rank.",
        "",
        "local _, R2F = ...",
        "",
        "R2F.TalentData = {",
        "  classes = {",
    ]
    for cid, token, trees in CLASSES:
        lines.append("    %s = { token = %s, trees = {" % (cid, lua_str(token)))
        lines.extend(trees_lua(raw, trees))
        lines.append("    } },")
    lines.append("  },")
    lines.append("  -- Recommended builds: { class, level, role (Tank / DPS / Healer), name, code } (builds.html).")
    lines.append("  builds = {")
    for cls, lvl, role, name, code in builds():
        lines.append("    {%s,%d,%s,%s,%s}," % (lua_str(cls), lvl, lua_str(role), lua_str(name), lua_str(code)))
    lines.append("  },")
    lines.append("  -- Wowhead's point order per build code (talent-orders.js): tree digit + talent letter, one pair per point.")
    lines.append("  orders = {")
    for code, order in orders():
        lines.append("    [%s]=%s," % (lua_str(code), lua_str(order)))
    lines.append("  },")
    lines.append("  -- Group picks: { class, name, by, code } (group-builds.json, the owner's picks from the site).")
    lines.append("  groupBuilds = {")
    for cls, name, by, code in group_picks():
        lines.append("    {%s,%s,%s,%s}," % (lua_str(cls), lua_str(name), lua_str(by), lua_str(code)))
    lines.append("  },")
    lines.append("}")
    return "\n".join(lines) + "\n"


def main():
    if "--check" in sys.argv:
        have = OUT.read_text(encoding="utf-8") if OUT.exists() else ""
        want = [("%s,%d,%s,%s,%s" % (c, l, r, n, k)) for c, l, r, n, k in builds()]
        got = re.findall(r'\{"(\w+)",(\d+),"(\w+)","(.*?)","(.*?)"\},', have)
        got = ["%s,%s,%s,%s,%s" % g for g in got]
        if want != got:
            print("TalentData.lua is out of date with builds.html: run python addon/tools/gen_talent_data.py")
            return 1
        if orders() != sorted(re.findall(r'\["([0-9-]+)"\]="(.*?)",', have)):
            print("TalentData.lua is out of date with talent-orders.js: run python addon/tools/gen_talent_data.py")
            return 1
        wantg = ["%s,%s,%s,%s" % g for g in group_picks()]
        gotg = ["%s,%s,%s,%s" % g for g in re.findall(r'\{"(\w+)","(.*?)","(.*?)","(.*?)"\},', have.split("groupBuilds = {")[-1])]
        if wantg != gotg:
            print("TalentData.lua is out of date with group-builds.json: run python addon/tools/gen_talent_data.py")
            return 1
        return 0
    if "--drift" in sys.argv:
        def strip(t):
            return "\n".join(l for l in t.split("\n") if "snapshot" not in l)
        have = OUT.read_text(encoding="utf-8").replace("\r\n", "\n") if OUT.exists() else ""
        if strip(have) != strip(build_text(fetch())):
            print("Wowhead's live talent trees differ from TalentData.lua: the site's builds read the live data, so re-validate "
                  "every build (see BACKLOG / the library's ledger D12), then run python addon/tools/gen_talent_data.py")
            return 1
        print("talent trees match the snapshot")
        return 0
    raw = fetch()
    with open(OUT, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(build_text(raw))
    print("wrote %s (%d bytes)" % (OUT, OUT.stat().st_size))
    return 0


if __name__ == "__main__":
    sys.exit(main())
