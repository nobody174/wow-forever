#!/usr/bin/env python3
"""Writes guides/pvp-gear.html: one page that lists every PvP gear page (all classes, both factions) with its sets and costs.

  python tools/make_pvp_index.py            write the page
  python tools/make_pvp_index.py --check    exit 1 if the page on disk differs (CI)

Built from data/pvp/*.json (set names, armor, which specs share a set) and data/pvp/prices.json, using the shell of
tools/pvp_page_template.html. Run after adding a PvP page; sync_nav.py then puts the nav in.
"""
import glob
import html
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
from sync_topbar import CSS as TOPBAR_CSS  # noqa: E402
import sync_nav  # noqa: E402
import make_pvp_page  # noqa: E402

OUT = os.path.join(ROOT, "guides", "pvp-gear.html")
e = lambda x: html.escape(x, quote=True)  # noqa: E731


def num(n):
    return "{:,}".format(n)


def main_html(pages, prices):
    blue = prices["blue"]
    epic = prices["epic"]
    bh = sum(x["honor"] for x in blue.values())
    bm = sum(x["marks"] for x in blue.values())
    eh = sum(x["honor"] for x in epic.values())
    o = ['<main class="wrap" style="--c:#C79C6E">',
         '  <nav class="pvp-crumbs" aria-label="Breadcrumb"><a href="index.html">Home</a> &rsaquo; PvP gear</nav>',
         '  <header class="banner pvp-art" style="--c:#C79C6E;--pvp-art:url(assets/bg/pvp-default.webp)">',
         '    <div class="banner-art" aria-hidden="true"><i></i></div>',
         '    <div class="banner-text"><div><h1>PvP gear: every class</h1><p>One page for each set, with Alliance and Horde names, Honor, Marks and rank costs, and a tracker for what you have bought.</p></div></div>',
         '  </header>',
         '  <section class="pn pvp-idx-how" style="--c:#C79C6E">',
         '    <h2>How the gear works</h2>',
         '    <ol>',
         '      <li><b>Step 1, the blue set.</b> Level 55, no rank needed. You pay Honor and Marks of Honor, one battleground per piece. A full set is <b>%s Honor and %s Marks</b>.</li>' % (num(bh), bm),
         '      <li><b>Step 2, the epic set.</b> At level 60 each blue piece is upgraded to epic with Honor, a PvP rank and one &ldquo;%s&rdquo; per slot. The whole upgrade is <b>%s Honor</b>.</li>' % (e(prices.get("sealName", "Emboldened Seal")), num(eh)),
         '      <li><b>Prices are the same for every class and both factions</b>, so only the names and stats differ. You can hold at most %s Honor at once.</li>' % num(prices["honorCap"]),
         '    </ol>',
         '  </section>']
    by_class = {}
    for d in pages:
        by_class.setdefault(d["classKey"], []).append(d)
    for cls in sync_nav.CLASS_ORDER:
        ds = sorted(by_class.get(cls, []), key=lambda d: d["specKey"])
        if not ds:
            continue
        name = cls.capitalize()
        o.append('  <section class="pn pvp-idx-class" style="--c:%s">' % ds[0]["color"])
        o.append('    <h2><img src="https://wow.zamimg.com/images/wow/icons/large/classicon_%s.jpg" alt="" width="32" height="32"><a href="%s">%s</a></h2>' % (cls, ds[0]["classHub"], name))
        o.append('    <ul class="pvp-idx-sets">')
        for d in ds:
            for_who = "all %s specs" % d["class"] if d["specName"] == d["class"] else d["specName"]
            o.append('      <li><a class="pvp-idx-link" href="guides/%s-pvp.html"><b>%s</b><span>For %s · %s armor</span><span class="pvp-idx-names">Alliance: %s · Horde: %s</span></a></li>'
                     % (d["specKey"], e(d["setName"]), e(for_who), e(d["armorType"]), e(d["setName"]), e(d["horde"]["setName"])))
        o.append("    </ul>")
        o.append("  </section>")
    o.append('  <p class="foot">Set names and stats checked %s against the Metaforge Forever database and Mobalytics. Verify in game: items can change with Blizzard patches.</p>' % max(d["dataCheckedAt"] for d in pages))
    o.append("</main>")
    return "\n".join(o)


def render():
    pages = []
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "pvp", "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        if "specKey" in d:
            pages.append(d)
    prices = json.load(open(os.path.join(ROOT, "data", "pvp", "prices.json"), encoding="utf-8"))
    t = open(os.path.join(ROOT, "tools", "pvp_page_template.html"), encoding="utf-8").read()
    a = t.index('<main class="wrap"')
    b = t.index("</main>") + len("</main>")
    t = t[:a] + main_html(pages, prices) + t[b:]
    t = re.sub(r'<script src="pvpgear\.js[^>]*></script>\n', "", t)
    desc = "Every PvP gear set in WoW Forever, class by class: Alliance and Horde names, Honor, Marks and rank costs."
    rep = {"@TITLE@": "PvP gear: every class", "@DESC@": desc, "@FILE@": "pvp-gear", "@CSSV@": str(make_pvp_page.CSS_V),
           "@TOPBARCSS@": TOPBAR_CSS.rstrip("\n")}
    for k, v in rep.items():
        t = t.replace(k, v)
    t = t.replace('<body class="pg-shq pvp">', '<body class="pg-shq pvp pvp-index">')
    return sync_nav.sync_text(t, "guides/pvp-gear.html")


def main():
    new = render()
    old = open(OUT, encoding="utf-8", newline="").read().replace("\r\n", "\n") if os.path.exists(OUT) else None
    if old != new:
        if "--check" in sys.argv:
            print("out of date: pvp-gear")
            sys.exit(1)
        open(OUT, "w", encoding="utf-8", newline="").write(new)
        print("wrote guides/pvp-gear.html")
    else:
        print("out of date: nothing, already up to date" if "--check" in sys.argv else "already up to date")


if __name__ == "__main__":
    main()
