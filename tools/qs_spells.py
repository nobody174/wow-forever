#!/usr/bin/env python3
"""Spell facts for quick-start pages, straight from Wowhead Forever (never from memory).

  python tools/qs_spells.py <class bitmask> "Spell A" "Spell B" ...
      class bitmask: Warrior 1, Paladin 2, Hunter 4, Rogue 8, Priest 16, Shaman 64, Mage 128, Warlock 256, Druid 1024
Finds each spell with Wowhead's search page (ids, level, rank, class), then reads the tooltip endpoint
(nether.wowhead.com/forever/tooltip/spell/<id>: icon file name and the exact text). Prints the highest rank of each.
Answers are cached in tools/cache/spells.json (git-ignored). No third-party modules, Python 3.7.
"""
import html
import json
import os
import re
import sys
import urllib.parse
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CACHE = os.path.join(ROOT, "tools", "cache", "spells.json")
UA = {"User-Agent": "Mozilla/5.0"}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40).read().decode("utf-8", "replace")


def find(name, mask):
    """Spell entries named exactly `name` for a class mask, best (highest level, highest rank) first."""
    page = get("https://www.wowhead.com/forever/search?q=" + urllib.parse.quote_plus(name))
    out = {}
    dec = json.JSONDecoder()
    for m in re.finditer(r'\{"cat":', page):
        try:
            o, _ = dec.raw_decode(page[m.start():])
        except ValueError:
            continue
        if o.get("name") != name or not (o.get("reqclass", 0) & mask):
            continue
        rank = int(re.sub(r"\D", "", o.get("rank", "") or "0") or 0)
        out[o["id"]] = {"id": o["id"], "level": o.get("level", 0), "rank": rank, "talent": bool(o.get("talentspec"))}
    return sorted(out.values(), key=lambda x: (x["level"], x["rank"]), reverse=True)


def tooltip(spell_id):
    d = json.loads(get("https://nether.wowhead.com/forever/tooltip/spell/%d" % spell_id))
    text = re.sub(r"<br\s*/?>", " | ", d.get("tooltip", ""))
    text = html.unescape(re.sub(r"<[^>]+>", " ", text))
    return {"name": d.get("name"), "icon": d.get("icon"), "text": re.sub(r"\s+", " ", text).strip()}


def lookup(name, mask):
    cache = json.load(open(CACHE, encoding="utf-8")) if os.path.exists(CACHE) else {}
    key = "%d:%s" % (mask, name)
    if key not in cache:
        hits = find(name, mask)
        cache[key] = None
        if hits:
            best = hits[0]
            best.update(tooltip(best["id"]))
            best["ranks"] = len(hits)
            cache[key] = best
        os.makedirs(os.path.dirname(CACHE), exist_ok=True)
        json.dump(cache, open(CACHE, "w", encoding="utf-8"), indent=1)
    return cache[key]


if __name__ == "__main__":
    mask = int(sys.argv[1])
    for n in sys.argv[2:]:
        r = lookup(n, mask)
        if not r:
            print("%-24s NOT FOUND for this class" % n)
        else:
            print("%-24s L%-2d id %-7d icon %-34s %s%s" % (n, r["level"], r["id"], r["icon"], "[talent] " if r["talent"] else "", r["text"][:330]))
