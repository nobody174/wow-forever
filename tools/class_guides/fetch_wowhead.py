"""Fetch Wowhead's Forever build / stat / rotation guides for every non-Shaman spec and digest them."""
import json, os, re, time, urllib.request

SPECS = {
    "priest": [("discipline", "healer"), ("holy", "healer"), ("shadow", "dps")],
    "warlock": [("affliction", "dps"), ("demonology", "dps"), ("destruction", "dps")],
    "mage": [("arcane", "dps"), ("fire", "dps"), ("frost", "dps")],
    "rogue": [("assassination", "dps"), ("combat", "dps"), ("subtlety", "dps")],
    "druid": [("balance", "dps"), ("feral", "dps"), ("feral", "tank"), ("restoration", "healer")],
    "hunter": [("beast-mastery", "dps"), ("marksmanship", "dps"), ("survival", "dps")],
    "paladin": [("holy", "healer"), ("protection", "tank"), ("retribution", "dps")],
    "warrior": [("arms", "dps"), ("fury", "dps"), ("protection", "tank")],
}
os.makedirs("all", exist_ok=True)


def get(url):
    return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"}), timeout=30).read().decode("utf-8", "replace")


def markup(page):
    out = []
    for m in re.finditer(r'WH\.markup\.printHtml\(\s*("(?:[^"\\]|\\.)*")', page):
        t = json.loads(m.group(1).replace("\\x", "\\u00"), strict=False)
        if len(t) > 500:
            out.append(t)
    return "\n".join(out).replace("\r", "")


result = {}
for cls, specs in SPECS.items():
    for spec, role in specs:
        key = "%s/%s/%s" % (cls, spec, role)
        entry = result[key] = {}
        for kind, slug in (("builds", "talent-builds-pve-"), ("stats", "stat-priority-pve-"), ("rotation", "rotation-cooldowns-pve-")):
            url = "https://www.wowhead.com/forever/guide/classes/%s/%s/%s%s" % (cls, spec, slug, role)
            try:
                t = markup(get(url))
            except Exception as e:
                entry[kind] = {"url": url, "error": str(e)}
                print(key, kind, "ERR", e)
                time.sleep(5)
                continue
            entry[kind] = {"url": url, "text": t}
            time.sleep(1.2)
        b = entry["builds"].get("text", "")
        print(key, "talents:", len(re.findall(r"\[talent=", b)), "chars:", [len(entry[k].get("text", "")) for k in entry], flush=True)
        json.dump(result, open("all/raw.json", "w", encoding="utf-8"))
