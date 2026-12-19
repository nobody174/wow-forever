#!/usr/bin/env python3
"""Writes guides/<specKey>-pvp.html from data/pvp/<specKey>.json and tools/pvp_page_template.html.

  python tools/make_pvp_page.py shaman-enhancement     one page
  python tools/make_pvp_page.py --all                  every data/pvp/*.json that has a specKey
  python tools/make_pvp_page.py --check                exit 1 if a page on disk differs (CI)

The page shell holds no gear data: pvpgear.js builds the cards from the JSON, prices come from data/pvp/prices.json.
Nav, topbar CSS and the class tab strip are written by sync_topbar.py / sync_nav.py (this tool runs sync_nav.sync_text on its output).
New class or spec: add data/pvp/<specKey>.json, run this tool, then python tools/sync_nav.py and python tools/gen_quickstart.py.
"""
import glob
import html
import json
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from sync_topbar import CSS as TOPBAR_CSS  # noqa: E402
import sync_nav  # noqa: E402

JS_V = 13   # ?v= of pvpgear.js; bump with a change to pvpgear.js (every generated page gets the same one)
CSS_V = 14


def banner_art(class_key):
    """The class picture (or the default) if data/pvp/backgrounds.json lists it, written into the page so it is there on first paint."""
    try:
        have = json.load(open(os.path.join(ROOT, "data", "pvp", "backgrounds.json"), encoding="utf-8")).get("files", [])
    except (OSError, ValueError):
        have = []
    for f in ("pvp-%s.webp" % class_key, "pvp-default.webp"):
        if f in have and os.path.exists(os.path.join(ROOT, "assets", "bg", f)):
            return f
    return None


def render(d):
    t = open(os.path.join(ROOT, "tools", "pvp_page_template.html"), encoding="utf-8").read()
    e = lambda x: html.escape(x, quote=True)  # noqa: E731
    desc = "%s for WoW Forever: the blue and epic %s sets with Honor, Marks and rank costs." % (d["title"], d["setName"])
    rep = {"@TITLE@": e(d["title"]), "@DESC@": e(desc), "@FILE@": d["specKey"] + "-pvp", "@COLOR@": d["color"], "@CLASSHUB@": d["classHub"],
           "@CLASS@": e(d["class"]), "@SPECPAGE@": d["specPage"], "@SPECCRUMB@": "" if d["specPage"] == d["classHub"] else ' &rsaquo; <a href="%s">%s</a>' % (d["specPage"], e(d["specName"])), "@SPEC@": e(d["specName"]), "@SPECKEY@": d["specKey"],
           "@CLASSKEY@": d["classKey"], "@JSV@": str(JS_V), "@CSSV@": str(CSS_V), "@TOPBARCSS@": TOPBAR_CSS.rstrip("\n")}
    art = banner_art(d["classKey"])
    rep["@BANNERCLS@"] = " pvp-art" if art else ""
    rep["@BANNERVAR@"] = ";--pvp-art:url(assets/bg/%s)" % art if art else ""
    for k, v in rep.items():
        t = t.replace(k, v)
    return sync_nav.sync_text(t, "guides/%s-pvp.html" % d["specKey"])


def main():
    check = "--check" in sys.argv
    keys = [a for a in sys.argv[1:] if not a.startswith("--")]
    files = sorted(glob.glob(os.path.join(ROOT, "data", "pvp", "*.json")))
    bad = []
    for p in files:
        d = json.load(open(p, encoding="utf-8"))
        if "specKey" not in d or (keys and d["specKey"] not in keys and "--all" not in sys.argv):
            continue
        out = os.path.join(ROOT, "guides", d["specKey"] + "-pvp.html")
        new = render(d)
        old = open(out, encoding="utf-8", newline="").read().replace("\r\n", "\n") if os.path.exists(out) else None
        if old != new:
            bad.append(d["specKey"])
            if not check:
                open(out, "w", encoding="utf-8", newline="").write(new)
    print(("out of date: " if check else "wrote: ") + (", ".join(bad) or "nothing, already up to date"))
    if check and bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
