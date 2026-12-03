"""Build talent-orders.js: the point-by-point talent order of every Wowhead build shown on builds.html.

    python tools/class_guides/orders.py

Wowhead puts the order in its build links ([talent=class/<version><code>_.../<order>]). Older links use older tree
layouts, which Wowhead's talent data still carries; every pick is translated to today's trees by talent name.
Builds without a Wowhead order get the site's own order in the browser (shaman.js).
"""
import json
import re
import time
import urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
UA = {"User-Agent": "Mozilla/5.0"}
# class -> [(spec, role)] of Wowhead's talent build pages
PAGES = {
    "priest": [("discipline", "healer"), ("holy", "healer"), ("shadow", "dps")],
    "warlock": [("affliction", "dps"), ("demonology", "dps"), ("destruction", "dps")],
    "mage": [("arcane", "dps"), ("fire", "dps"), ("frost", "dps")],
    "rogue": [("assassination", "dps"), ("combat", "dps"), ("subtlety", "dps")],
    "druid": [("balance", "dps"), ("feral", "dps"), ("feral", "tank"), ("restoration", "healer")],
    "shaman": [("elemental", "dps"), ("enhancement", "dps"), ("restoration", "healer")],
    "hunter": [("beast-mastery", "dps"), ("marksmanship", "dps"), ("survival", "dps")],
    "paladin": [("holy", "healer"), ("protection", "tank"), ("retribution", "dps")],
    "warrior": [("arms", "dps"), ("fury", "dps"), ("protection", "tank")],
}
# Wowhead's order alphabet: position = talent index in the tree; lower row adds one point, upper row fills the talent.
ONE = "abcdefghjkmnpqrstvwzxyilou468-~!"
FILL = "ABCDEFGHJKMNPQRSTVWZXYILOU579_^."


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60).read().decode("utf-8", "replace")


def talent_data():
    text = get("https://nether.wowhead.com/forever/data/talents-classic")
    start = text.index("{", text.index('"wow.talentCalcClassic.classicplus.data"'))
    return json.JSONDecoder().raw_decode(text[start:])[0]


def trees_of():
    calc = (REPO / "talentcalc.js").read_text(encoding="utf-8")
    found = re.finditer(r'id: "(\w+)",\s+name: "\w+",\s+color: "#\w+", trees: \[(.*?)\] \}', calc)
    return {m.group(1): re.findall(r'\[(\d+), "', m.group(2)) for m in found}


DATA = talent_data()
TREES = trees_of()


def current(tree):
    return sorted(DATA["talents"][tree].values(), key=lambda x: (x["row"], x["col"]))


def old_layout(tree, layout):
    """[(row, col, max ranks, first spell, name, points needed, [(index, ranks) needed])] for one tree, in code order."""
    if layout is None:
        now = current(tree)
        ids = [x["id"] for x in now]
        return [(x["row"], x["col"], len(x["ranks"]), x["ranks"][0], x["name"], x.get("requiredPoints", x["row"] * 5),
                 [(ids.index(q["id"]), q["qty"]) for q in x.get("requires", [])]) for x in now]
    return [tuple(e[:7]) for e in layout.get(tree, [])]


def legal(tree, digits):
    """True when one tree's digits are a possible build in that layout."""
    have = [int(d) for d in digits]
    if len(have) > len(tree) or any(n > tree[k][2] for k, n in enumerate(have)):
        return False
    for k, n in enumerate(have):
        if n and (sum(m for j, m in enumerate(have) if tree[j][0] < tree[k][0]) < tree[k][5]
                  or any(i >= len(have) or have[i] < qty for i, qty in tree[k][6])):
            return False
    return True


def decode(cls, hash_, order):
    """(today's code, [(tree, index)] one per point or [] if the order can't be replayed) for one Wowhead link."""
    keys = sorted([DATA["hashVersion"]] + list(DATA["hashLayouts"]), key=len, reverse=True)
    body = hash_.split("_")[0]
    version = next((k for k in keys if body.startswith(k) and re.match(r"[0-9-]", body[len(k):])), None)
    if version:
        body = body[len(version):]
    layouts = DATA["hashLayouts"].get(version) or [None]
    parts = body.split("-")
    for layout in layouts:  # one version can hold several layouts: the first in which the code is a legal build
        old = [old_layout(t, layout) for t in TREES[cls]]
        if len(parts) <= 3 and all(legal(old[i], d) for i, d in enumerate(parts)):
            break
    else:
        return None, []
    move = {}  # old (tree, index) -> today's
    for t, tree in enumerate(TREES[cls]):
        now = current(tree)
        for k, (row, col, _max, spell, name, _pts, _req) in enumerate(old[t]):
            hit = [i for i, x in enumerate(now) if x["name"] == name] or \
                  [i for i, x in enumerate(now) if (x["row"], x["col"]) == (row, col) and x["ranks"][0] == spell]
            if hit:
                move[(t, k)] = (t, hit[0])
    ranks = [[0] * len(current(t)) for t in TREES[cls]]
    for t, digits in enumerate(parts):
        for k, d in enumerate(digits):
            if int(d) and (t, k) in move:
                a, b = move[(t, k)]
                ranks[a][b] = min(int(d), len(current(TREES[cls][a])[b]["ranks"]))
    code = "-".join("".join(map(str, r)).rstrip("0") for r in ranks).rstrip("-")
    picks, tree = [], None
    for ch in order:
        if ch in "012":
            tree = int(ch)
            continue
        if tree is None:
            continue
        if ch in ONE:
            k, n = ONE.index(ch), 1
        elif ch in FILL:
            k = FILL.index(ch)
            n = old[tree][k][2] if k < len(old[tree]) else 0
        else:
            continue
        picks += [(tree, k)] * n
    have, out = {}, []
    for pick in picks:
        if pick in move:
            a, b = move[pick]
            if have.get((a, b), 0) < ranks[a][b]:
                have[(a, b)] = have.get((a, b), 0) + 1
                out.append((a, b))
    return code, out if replay(cls, ranks, out) else []


def replay(cls, ranks, order):
    """True when `order` takes exactly the build's points and every point is legal at the moment it is taken."""
    if len(order) != sum(map(sum, ranks)):
        return False
    now = [current(t) for t in TREES[cls]]
    have = [[0] * len(t) for t in now]
    for t, k in order:
        x = now[t][k]
        below = sum(have[t][i] for i, y in enumerate(now[t]) if y["row"] < x["row"])
        if below < x.get("requiredPoints", x["row"] * 5):
            return False
        for q in x.get("requires", []):
            if sum(have[t][i] for i, y in enumerate(now[t]) if y["id"] == q["id"]) < q["qty"]:
                return False
        have[t][k] += 1
    return True


def main():
    out, moved = {}, []
    for cls, specs in PAGES.items():
        for spec, role in specs:
            url = "https://www.wowhead.com/forever/guide/classes/%s/%s/talent-builds-pve-%s" % (cls, spec, role)
            page = get(url)
            text = "\n".join(json.loads(m.group(1).replace("\\x", "\\u00"), strict=False)
                             for m in re.finditer(r'WH\.markup\.printHtml\(\s*("(?:[^"\\]|\\.)*")', page))
            links = re.findall(r"\[talent=%s/([^\]\s/]+)(?:/([^\]\s]+))?" % cls, text)
            good = 0
            for hash_, order in links:
                code, picks = decode(cls, hash_, order)
                raw = re.sub(r"^(v[a-z]{5}|v2)", "", hash_.split("_")[0])
                if code and code != raw:
                    moved.append((cls, spec, raw, code))
                if code and picks:
                    good += 1
                    out.setdefault(cls, {}).setdefault(code, [url, "".join("%d%s" % (t, ONE[k]) for t, k in picks)])
            print(cls, spec, "links", len(links), "with a usable order", good)
            time.sleep(1.2)
    body = json.dumps(out, separators=(",", ":"), sort_keys=True)
    with open(str(REPO / "talent-orders.js"), "w", encoding="utf-8", newline="") as f:
        f.write("// Generated by tools/class_guides/orders.py from Wowhead's Forever talent guides. Do not edit by hand.\n"
        "// class -> build code -> [guide url, order: pairs of tree digit + talent letter, one pair per point]\n"
        "window.TALENT_ORDERS = " + body + ";\n")
    for m in moved:
        print("layout changed: %s %s  link %s  ->  today %s" % m)
    print("builds with an order:", sum(map(len, out.values())))


if __name__ == "__main__":
    main()
