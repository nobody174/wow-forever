"""Build class-guides.js (builds.html, every class but Shaman) from the fetched guide pages.

Run from an empty work folder, in this order:
    python <repo>/tools/class_guides/fetch_wowhead.py      -> all/raw.json
    python <repo>/tools/class_guides/fetch_others.py       -> all/cross.json
    python <repo>/tools/class_guides/gen.py                -> <repo>/class-guides.js
Only facts are taken over (talent codes, stat names, spell order); no guide prose.
"""
import json, os, re, sys, time, urllib.request
from pathlib import Path

REPO = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO))
import data  # noqa: E402
import orders  # noqa: E402  (same folder: reads Wowhead's talent links)

UA = {"User-Agent": "Mozilla/5.0"}
raw = json.load(open("all/raw.json", encoding="utf-8"))
cross = json.load(open("all/cross.json", encoding="utf-8"))
cache = json.load(open("all/spellcache.json", encoding="utf-8")) if os.path.exists("all/spellcache.json") else {}
names = json.load(open("all/namecache.json", encoding="utf-8")) if os.path.exists("all/namecache.json") else {}


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30).read().decode("utf-8", "replace")


def spell(i):
    if i not in cache:
        try:
            d = json.loads(get("https://nether.wowhead.com/forever/tooltip/spell/" + i))
            q = re.findall(r'<div class="q">(.*?)</div>', d.get("tooltip", ""), re.S)
            t = re.sub(r"<[^>]+>", "", re.sub(r"<!--.*?-->|<br\s*/?>", " ", q[-1] if q else "", flags=re.S))
            cache[i] = [d.get("name"), d.get("icon"), " ".join(t.replace("&nbsp;", " ").split())]
        except Exception:
            cache[i] = [None, None, ""]
        time.sleep(0.35)
    return cache[i]


# --- talent data (to validate every code) ------------------------------------
talent_js = get("https://nether.wowhead.com/forever/data/talents-classic")
start = talent_js.index('"talents":', talent_js.index("talentCalcClassic")) + len('"talents":')
TALENTS = json.JSONDecoder().raw_decode(talent_js[start:])[0]
calc = (REPO / "talentcalc.js").read_text(encoding="utf-8")
TREES = {}
for m in re.finditer(r'id: "(\w+)",\s+name: "\w+",\s+color: "#\w+", trees: \[(.*?)\] \}', calc):
    TREES[m.group(1)] = [(a, b) for a, b in re.findall(r'\[(\d+), "([^"]+)"\]', m.group(2))]


def split_of(cls, code):
    """Points per tree, or None if the code is not a legal build in today's trees."""
    parts = code.split("-")
    if len(parts) > 3 or not re.fullmatch(r"[0-9-]+", code):
        return None
    out = []
    for k, (tid, _) in enumerate(TREES[cls]):
        lst = sorted(TALENTS[tid].values(), key=lambda x: (x["row"], x["col"]))
        digits = parts[k] if k < len(parts) else ""
        if len(digits) > len(lst):
            return None
        for i, d in enumerate(digits):
            t = lst[i]
            if int(d) > len(t["ranks"]):
                return None
            below = sum(int(x) for j, x in enumerate(digits) if lst[j]["row"] < t["row"])
            if int(d) and below < t.get("requiredPoints", t["row"] * 5):
                return None
        out.append(sum(map(int, digits)))
    return out if 0 < sum(out) <= 51 else None


def plain(s):
    s = re.sub(r"\[spell=(\d+)[^\]]*\]", lambda m: str(spell(m.group(1))[0] or ""), s)
    s = re.sub(r"\[/?[a-z][^\]]*\]|\[", "", s)
    return " ".join(s.replace("�", "-").replace("–", "-").split())


def categories(text):
    """Every use a heading or tab name mentions ("Raid & Dungeon" is both)."""
    t = text.lower()
    words = (("raid", ("raid",)), ("dungeon", ("dungeon", "aoe farm")), ("pvp", ("pvp",)), ("level", ("leveling",)))
    return [key for key, w in words if any(x in t for x in w)]


def builds_of(cls, text):
    found, heading, tab, section = {}, "", "", None
    for m in re.finditer(r"\[h[23][^\]]*\](.*?)\[/h[23]\]|\[tab name=[\"']?([^\"'\]]+)[\"']?[^\]]*\]|(\[/tabs\])|\[talent=%s/([^\]\s/]+)" % cls, text):
        if m.group(1) is not None:
            heading, tab = plain(m.group(1)), ""
            section = categories(heading) or section  # a sub-heading without a word of its own stays in the section
        elif m.group(2):
            tab = plain(m.group(2))
        elif m.group(3):
            tab = ""
        else:
            code = orders.decode(cls, m.group(4), "")[0] or ""  # older tree layouts are translated
            split = split_of(cls, code)
            if not split:
                print("   skipped (not legal today):", cls, heading, tab, code)
                continue
            cats = categories(heading) or categories(tab) or section or ["raid"]
            title = tab or re.sub(r"^Best | Build$|(Assassination|Combat|Subtlety|Beast Mastery|Marksmanship|Survival) ", "", heading)
            if code not in found:
                found[code] = {"code": code, "title": title or "Build", "heading": heading, "split": split, "cats": list(cats)}
            else:
                found[code]["cats"] += [c for c in cats if c not in found[code]["cats"]]
    return list(found.values())


def wowhead_stats(text, role):
    out = []
    for l in re.findall(r"\[ol[^\]]*\](.*?)\[/ol\]", text, re.S):
        items = [plain(x)[:60] for x in re.findall(r"\[li\](.*?)\[/li\]", l, re.S)]
        if len(items) >= 3 and not any("=" in x and "AP" in x for x in items):
            out.append(items)
    if not out:
        return []
    if role == "tank" and len(out) > 1:
        return [["Stat order, survival first", out[0]], ["Stat order, threat first", out[1]]]
    return [["Stat order", out[0]]]


def other_stats(pages, match):
    """First short numbered list on a Method / Icy Veins stat page."""
    for name, p in pages.items():
        if not match(name):
            continue
        for line in p.get("text", "").split("\n"):
            parts = [x.strip(" .;") for x in line.split(">")]
            if len(parts) >= 4 and all(0 < len(x) <= 45 for x in parts):
                return {"url": p["url"], "stats": parts[:14]}
        run = []
        for line in p.get("text", "").split("\n") + [""]:
            m = re.match(r"(\d+)\. (.*)", line)
            if m and int(m.group(1)) == len(run) + 1 and len(m.group(2)) <= 70:
                run.append(m.group(2).strip(" ;."))
                continue
            if len(run) >= 3 and re.search(r"(?i)hit|stamina|power|intellect|strength|agility|crit|healing|spirit", " ".join(run)):
                return {"url": p["url"], "stats": [x.replace("Stat Prio: ", "") for x in run[:14]]}
            run = [m.group(2)] if m and m.group(1) == "1" and len(m.group(2)) <= 70 else []
    return None


def rotations(text):
    tabs = re.findall(r"\[tab name=[\"']?([^\"'\]]+)[\"']?[^\]]*\](.*?)\[/tab\]", text, re.S)
    blocks = [(n, re.findall(r"\[(?:ol|ul)[^\]]*\](.*?)\[/(?:ol|ul)\]", b, re.S)) for n, b in tabs]
    if not any(l for _, l in blocks):
        blocks = [("Priority %d" % (k + 1), [l]) for k, l in enumerate(re.findall(r"\[ol[^\]]*\](.*?)\[/ol\]", text, re.S)[:2])]
    out, seen_names = [], set()
    for name, lists in blocks:
        steps = []
        for l in lists:
            for li in re.findall(r"\[li\](.*?)\[/li\]", l, re.S):
                m = re.search(r"\[spell=(\d+)", li)
                if m:
                    n = spell(m.group(1))[0]
                    if n and n not in steps:
                        steps.append(n)
        label = plain(name)
        if len(steps) > 1 and label not in seen_names:
            seen_names.add(label)
            out.append([label, steps])
    return out[:4]


# --- icons for spell names in macros -----------------------------------------
def icon_for(name):
    for v in cache.values():
        if v[0] == name and v[1]:
            return [v[1], v[2]]
    if name not in names:
        names[name] = None
        for t in TALENTS.values():
            for x in t.values():
                if x["name"] == name:
                    names[name] = [x["icon"], re.sub(r"<[^>]+>", "", x.get("descriptions", {}).get("1", ""))]
        if not names[name]:
            try:
                import urllib.parse
                s = json.loads(get("https://www.wowhead.com/forever/search/suggestions-template?q=" + urllib.parse.quote(name)))
                hit = next((x for x in s["results"] if x.get("name") == name and x.get("typeName") in ("Spell", "Talent") and x.get("icon") != "spell_unused"), None)
                if hit:
                    v = spell(str(hit["id"]))
                    names[name] = [hit["icon"], v[2]]
            except Exception:
                pass
            time.sleep(0.4)
    return names[name]


def macro_spells(code):
    out = []
    for line in code.split("\n"):
        m = re.match(r"/(cast|castsequence|use)\s+(.*)", line)
        if not m:
            continue
        for part in re.split(r"[;,]", re.sub(r"\[[^\]]*\]|reset=\S+", "", m.group(2))):
            n = re.sub(r"\(Rank \d+\)", "", part).strip().lstrip("!")
            if n and not n[0].isdigit() and n not in out:
                out.append(n)
    return out[:6]


ROLE = {"healer": "Healing", "tank": "Tanking", "dps": "Damage"}
result, spells = {}, {}
for cname in ["Priest", "Warlock", "Mage", "Rogue", "Druid", "Hunter", "Paladin", "Warrior"]:
    cls = cname.lower()
    keys = [k for k in raw if k.startswith(cls + "/")]
    slugs = [k.split("/")[1] for k in keys]
    d = result[cname] = {"icon": "classicon_" + cls, "specs": [], "builds": [], "sheets": {}, "src": {}}
    order = [n.lower().replace(" ", "-").replace("-combat", "") for _, n in TREES[cls]]
    keys.sort(key=lambda k: (order.index(k.split("/")[1]) if k.split("/")[1] in order else 9, k.split("/")[2]))
    for key in keys:
        _, slug, role = key.split("/")
        sid = slug if slugs.count(slug) == 1 else slug + "-" + role
        label = slug.replace("-", " ").title() + ("" if slugs.count(slug) == 1 else " (%s)" % ("Tank" if role == "tank" else "DPS"))
        e = raw[key]
        found = builds_of(cls, e["builds"].get("text", ""))
        icon = next((x["icon"] for tid, n in TREES[cls] if n.lower().startswith(slug.split("-")[0]) for x in sorted(TALENTS[tid].values(), key=lambda x: -x["row"])), d["icon"])
        d["specs"].append([sid, label, icon])
        wh = "wh-%s" % sid
        d["src"][wh] = ["Wowhead: %s talent builds" % label, e["builds"]["url"]]
        for b in found:
            d["builds"].append([sid, b["title"], " / ".join(map(str, b["split"])), "Wowhead: " + (b["heading"] or b["title"]) + ".", "", "", b["code"], [wh], b["cats"]])
        pages = cross.get(cls + "/" + slug, {})
        method = other_stats(pages, lambda n: n == "method_stats")
        icy = other_stats(pages, lambda n: n.endswith("stat-priority"))
        sheet = {"role": ROLE[role], "stats": wowhead_stats(e["stats"].get("text", ""), role), "others": [], "rot": rotations(e["rotation"].get("text", "")), "links": []}
        for who, o in (("Method", method), ("Icy Veins", icy)):
            if o:
                sheet["others"].append([who, o["stats"]])
        if sid == "balance" and not sheet["rot"]:
            # Wowhead writes this one as prose: keep the dots up, weave Wrath into Starfire.
            sheet["rot"] = [["Single target", ["Moonfire", "Insect Swarm", "Wrath", "Starfire"]]]
        sheet["links"] = [["Wowhead stat priority", e["stats"]["url"]], ["Wowhead rotation", e["rotation"]["url"]]]
        for n, p in pages.items():
            if p.get("text"):
                who = "Method" if n.startswith("method") else "Icy Veins"
                if n in ("method_rotation",) or n.endswith("pve-guide"):
                    sheet["links"].append([who + (" rotation" if n == "method_rotation" else " guide"), p["url"]])
                d["src"]["%s-%s" % (sid, n)] = ["%s: %s %s" % (who, label, n.replace("method_", "").replace(slug + "-" + cls + "-", "").replace("-", " ")), p["url"]]
        d["sheets"][sid] = sheet
        print(cname, sid, "builds", len(found), "stats", [len(s[1]) for s in sheet["stats"]], "others", [o[0] for o in sheet["others"]], "rot", len(sheet["rot"]), flush=True)
        for _, steps in sheet["rot"]:
            for n in steps:
                v = icon_for(n)
                if v:
                    spells[n] = v
    d["specs"].append(["all", "General", d["icon"]])
    entry = next(c for c in data.CLASSES if c["name"] == cname)
    for sec in entry["sections"]:
        for g in sec["groups"]:
            for m in g["macros"]:
                code = m["code"]
                for n in macro_spells(code):  # icons only: the macros themselves come from build.py
                    v = icon_for(n)
                    if v:
                        spells[n] = v
    json.dump(cache, open("all/spellcache.json", "w", encoding="utf-8"))
    json.dump(names, open("all/namecache.json", "w", encoding="utf-8"))

for d in result.values():
    for sheet in d["sheets"].values():
        sheet["rot"] = [[n, [s for s in steps if s in spells]] for n, steps in sheet["rot"]]
text = ("// Generated by tools/class_guides/gen.py (guides fetched %s). Do not edit.\n" % time.strftime("%Y-%m-%d")
        + "window.CLASS_GUIDES = " + json.dumps(result, ensure_ascii=False, separators=(",", ":")) + ";\n"
        + "window.CLASS_SPELLS = " + json.dumps(spells, ensure_ascii=False, separators=(",", ":")) + ";\n")
(REPO / "class-guides.js").write_bytes(text.encode("utf-8"))
print("class-guides.js", len(text), "spells", len(spells))
