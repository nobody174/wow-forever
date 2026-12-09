#!/usr/bin/env python3
"""Talent rules for the quick-start checks: the same rules as talentcalc.js (tier points, prerequisites, 51 points).

Needs Wowhead's talent data (network, cached in tools/cache/talents-classic.json, which is git-ignored).
  python tools/qs_talents.py <class> "<talent>:<points>,<talent>:<points>,..."   prints the share code
"""
import json
import os
import re
import sys
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "tools", "cache", "talents-classic.json")
URL = "https://nether.wowhead.com/forever/data/talents-classic"
MAX_POINTS = 51


def load(refresh=False):
    if refresh or not os.path.exists(CACHE):
        req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
        text = urllib.request.urlopen(req, timeout=60).read().decode("utf-8")
        i = text.index('"talents":') + len('"talents":')
        data, _ = json.JSONDecoder().raw_decode(text[i:])
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        json.dump(data, open(CACHE, "w", encoding="utf-8"))
    return json.load(open(CACHE, encoding="utf-8"))


def class_trees(cls):
    src = open(os.path.join(ROOT, "talentcalc.js"), encoding="utf-8").read()
    m = re.search(r'id: "%s",.*?trees: \[(.*?)\] \}' % cls, src)
    return [int(x) for x in re.findall(r"\[(\d+),", m.group(1))]


class Build:
    """One class's three trees; add() enforces the game's rules point by point."""

    def __init__(self, cls, data=None):
        data = data or load()
        self.trees = []
        for tid in class_trees(cls):
            ts = sorted(data[str(tid)].values(), key=lambda x: (x["row"], x["col"]))
            for x in ts:
                x["_tree"] = len(self.trees)
            self.trees.append(ts)
        self.by_id = {x["id"]: x for ts in self.trees for x in ts}
        self.by_name = {}
        for ts in self.trees:
            for x in ts:
                self.by_name.setdefault(x["name"].lower(), x)
        self.ranks = {}

    def rank(self, x):
        return self.ranks.get(x["id"], 0)

    def total(self):
        return sum(self.ranks.values())

    def below(self, x):
        return sum(self.rank(y) for y in self.trees[x["_tree"]] if y["row"] < x["row"])

    def why_not(self, x):
        if self.total() >= MAX_POINTS:
            return "already %d points" % MAX_POINTS
        if self.rank(x) >= len(x["ranks"]):
            return "already at max rank"
        need = x.get("requiredPoints") or x["row"] * 5
        if self.below(x) < need:
            return "needs %d points in %s first, has %d" % (need, "its tree", self.below(x))
        for q in x.get("requires") or []:
            p = self.by_id.get(q["id"])
            if not p or self.rank(p) < q["qty"]:
                return "needs %d in %s first" % (q["qty"], p["name"] if p else "?")
        return ""

    def add(self, name, points=1):
        x = self.by_name.get(name.lower())
        if not x:
            raise KeyError("no talent named %r" % name)
        for _ in range(points):
            why = self.why_not(x)
            if why:
                raise ValueError("%s: %s (point %d of this step)" % (name, why, self.rank(x) + 1))
            self.ranks[x["id"]] = self.rank(x) + 1

    def code(self):
        parts = ["".join(str(self.rank(x)) for x in ts).rstrip("0") for ts in self.trees]
        return "-".join(parts).rstrip("-")

    def split(self):
        return [sum(self.rank(x) for x in ts) for ts in self.trees]


if __name__ == "__main__":
    b = Build(sys.argv[1])
    for part in sys.argv[2].split(","):
        n, _, p = part.rpartition(":")
        b.add(n.strip(), int(p))
    print(b.code(), b.split())
