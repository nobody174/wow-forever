#!/usr/bin/env python3
"""Checks the class quick-start pages (tools/quickstart/*.json and the pages made from them).

  python tools/check_quickstart.py            offline checks
  python tools/check_quickstart.py --icons    also asks zamimg for every icon (needs network)
  python tools/check_quickstart.py --talents  also replays each build's level order against Wowhead's talent rules (network, cached)

Offline: every page is what the data would generate (tools/gen_quickstart.py); every macro name exists in
class-macros.js for the spec (or "all"); the talent code is valid and its digits add up to the stated split
(max 51 points); the banner art exists in specs.css; every page that links quickstart.css uses the same ?v=.
"""
import glob
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import gen_quickstart as G  # noqa: E402

errors = []


def err(msg):
    errors.append(msg)


def load_macros():
    src = open(os.path.join(ROOT, "class-macros.js"), encoding="utf-8").read()
    body = src[src.index("window.CLASS_MACROS"):]
    body = body[body.index("=") + 1:].strip().rstrip(";")
    return json.loads(body)


def check_order(name, d, t):
    """Needs the talent data (network or tools/cache): every step is legal and the order ends at the code."""
    import qs_talents as Q
    data = Q.load()
    b = Q.Build(d["class"], data)
    try:
        if t.get("steps"):
            for n, p in t["steps"]:
                b.add(n, p)
            how = "steps"
        else:
            w = G.wowhead_order(d["class"], t["code"])
            how = "Wowhead order" if w else "own order (code only)"
            if w:
                letters = "abcdefghjkmnpqrstvwzxyilou468-~!"
                for tree, letter in re.findall(r"(.)(.)", w[0]):
                    x = b.trees[int(tree)][letters.index(letter)]
                    b.add(x["name"], 1)
            else:
                # no order to replay: the final build itself must be reachable, so replay it greedily
                want = [[int(c) for c in (t["code"].split("-") + ["", ""])[i].ljust(len(ts), "0")] for i, ts in enumerate(b.trees)]
                progress = True
                while progress:
                    progress = False
                    for i, ts in enumerate(b.trees):
                        for k, x in enumerate(ts):
                            if b.rank(x) < want[i][k] and not b.why_not(x):
                                b.add(x["name"], 1)
                                progress = True
    except (ValueError, KeyError) as e:
        err("%s: %s" % (name, e))
        return
    if b.code() != t["code"]:
        err("%s: the %s ends at %s, not %s" % (name, how, b.code(), t["code"]))
    else:
        print("%s: %s legal, ends at the build (%d points)" % (name, how, b.total()))


def main():
    macros = load_macros()
    specs_css = open(os.path.join(ROOT, "specs.css"), encoding="utf-8").read()
    icons = set()
    for p in glob.glob(os.path.join(ROOT, "tools", "quickstart", "*.json")):
        icons.add("classicon_" + json.load(open(p, encoding="utf-8"))["class"])
    for path in sorted(glob.glob(os.path.join(ROOT, "tools", "quickstart", "*.json"))):
        name = os.path.basename(path)
        d = json.load(open(path, encoding="utf-8"))
        if d.get("kind") == "hub":
            for pt in d["portals"]:
                if not os.path.exists(os.path.join(ROOT, pt["href"])):
                    err("%s: portal %s: %s does not exist" % (name, pt["name"], pt["href"]))
                if 'data-spec="%s"' % pt["spec"] not in specs_css:
                    err("%s: portal art %r not in specs.css" % (name, pt["spec"]))
            continue
        cls = d["class"].capitalize()
        have = {m[2] for m in macros.get(cls, []) if m[0] in (d["spec_key"], "all")}
        for s in d["sections"]:
            if s["type"] == "macros":
                for m in s["items"]:
                    icons.add(m["i"])
                    if m["name"] not in have:
                        err("%s: macro %r not in class-macros.js for %s/%s" % (name, m["name"], cls, d["spec_key"]))
            for r in s.get("rows", []):
                icons.update(i["i"] for i in r["seq"])
            for g in s.get("groups", []):
                icons.update(i["i"] for i in g["items"])
        t = next(x for x in d["sections"] if x["type"] == "talents")
        code, split = t["code"], t["split"]
        if not re.match(r"^[0-5]*-?[0-5]*-?[0-5]*$", code) or len(code.split("-")) > 3:
            err("%s: talent code %r is not a share code" % (name, code))
        got = [sum(int(c) for c in p) for p in code.split("-")]
        got += [0] * (3 - len(got))
        if got != split:
            err("%s: talent code adds up to %s, data says %s" % (name, got, split))
        if sum(got) > 51:
            err("%s: %d talent points is more than a level 60 character has" % (name, sum(got)))
        if t.get("steps") and sum(n for _, n in t["steps"]) != sum(got):
            err("%s: the steps spend %d points, the code has %d" % (name, sum(n for _, n in t["steps"]), sum(got)))
        if "--talents" in sys.argv:
            check_order(name, d, t)
        if 'data-spec="%s"' % d["art"] not in specs_css:
            err("%s: banner art %r not in specs.css" % (name, d["art"]))
    r = subprocess.run([sys.executable, os.path.join(ROOT, "tools", "gen_quickstart.py"), "--check"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, universal_newlines=True)
    if r.returncode:
        err(r.stdout.strip())
    vs = set()
    for p in glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "guides", "*.html")):
        vs.update(re.findall(r"quickstart\.css\?v=(\w+)", open(p, encoding="utf-8").read()))
    if len(vs) > 1:
        err("quickstart.css is linked with different ?v= values: %s" % sorted(vs))
    if "--icons" in sys.argv:
        import urllib.request
        for i in sorted(icons):
            url = G.ICON_BASE + i + ".jpg"
            try:
                req = urllib.request.Request(url, method="HEAD", headers={"User-Agent": "Mozilla/5.0"})
                if urllib.request.urlopen(req, timeout=15).status != 200:
                    err("icon not 200: " + url)
            except Exception as e:  # noqa: BLE001
                err("icon %s: %s" % (url, e))
        print("%d icons asked" % len(icons))
    if errors:
        print("\n".join(errors))
        sys.exit(1)
    print("quick start data and pages ok")


if __name__ == "__main__":
    main()
