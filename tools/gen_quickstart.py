#!/usr/bin/env python3
"""Generates the class quick-start pages from one data file per spec.

  python tools/gen_quickstart.py           write <class>-<spec>.html for every tools/quickstart/*.json
  python tools/gen_quickstart.py --check   exit 1 if a page on disk differs from what the data would give

Data format and section types: docs/site-pages.md ("Class quick starts"). Macro text is never in the data: the page
reads each macro by name from class-macros.js (generated from data.py). Shared look: quickstart.css.
The page's top bar CSS comes from tools/sync_topbar.py, so hard rule 3 holds.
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

ICON_BASE = "https://wow.zamimg.com/images/wow/icons/large/"   # one place to change if icons are ever cached locally
QS_VERSION = "20261210b"          # ?v= of quickstart.css and quickstart.js; every generated page gets the same one (bump here, regenerate)
# quickstart.css comes first on purpose: its rules used to be inline in <style>, i.e. before every linked sheet
LINKS = ('<link rel="stylesheet" href="quickstart.css?v=%s">\n<link rel="stylesheet" href="talentcalc.css?v=20261210b">\n'
         '<link rel="stylesheet" href="specs.css?v=2">\n<link rel="stylesheet" href="theme.css?v=4">\n'
         '<link rel="stylesheet" href="pages.css?v=22">') % QS_VERSION
SCRIPTS = ["talentcalc.js?v=20261210b", "class-macros.js?v=3"]
ARROW = '<span class="ar" aria-hidden="true">&rarr;</span>'


def esc(s):
    return html.escape(s, quote=True)


def class_colors():
    src = open(os.path.join(ROOT, "nav.js"), encoding="utf-8").read()
    m = re.search(r"var COL = \{(.*?)\};", src, re.S)
    return dict(re.findall(r'(\w+): "(#[0-9A-Fa-f]{6})"', m.group(1)))


HEAD = """<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<base href="../">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>@TITLE@@SUFFIX@ — WoW Forever</title>
<meta name="description" content="@DESC@">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Road to Forever">
<meta property="og:title" content="@TITLE@@SUFFIX@ — Road to Forever">
<meta property="og:description" content="@DESC@">
<meta property="og:url" content="https://nobody174.github.io/wow-forever/guides/@FILE@.html">
<meta property="og:image" content="https://nobody174.github.io/wow-forever/assets/og.jpg?v=2">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#0F0E0D">
<link rel="icon" type="image/png" href="assets/favicon.png?v=2">
<link rel="apple-touch-icon" href="assets/icon-180.png?v=2">
<link rel="manifest" href="manifest.webmanifest">
<meta name="mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-capable" content="yes">
<meta name="apple-mobile-web-app-status-bar-style" content="black">
<meta name="apple-mobile-web-app-title" content="Road to Forever">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Cinzel+Decorative:wght@700&family=Cinzel:wght@600;700&family=Marcellus+SC&family=Alegreya+Sans:ital,wght@0,400;0,500;0,700;1,400&family=Alegreya:ital@1&family=IBM+Plex+Mono:wght@400;500&display=swap" rel="stylesheet">
<style>
@TOPBARCSS@
</style>
@LINKS@
</head>
<body class="@BODY@">
@TOPBAR@
"""

TOPBAR = r"""<div class="topbar">
  <a class="site-title" href="index.html">Road to Forever</a>
  <nav id="site-nav" aria-label="Site">
    <button type="button" class="menu-close" aria-label="Close menu">&times;</button>
    <a class="nav-home" href="index.html">Home</a>
    <span class="nav-group">Character</span>
    <a href="builds.html">Builds</a>
    <a href="talents.html">Talent / Legacy Calc</a>
    <a href="professions.html">Professions</a>
    <a href="auction-house.html">Auction House</a>
    <span class="nav-group">Interface</span>
    <a href="macros.html">Macros</a>
    <a href="addons.html">Addons</a>
    <span class="nav-group nav-more">More</span>
    <a class="nav-more" href="library-books.html">Library Books</a>
    <a class="nav-more" href="news.html">News</a>
  </nav>
  <button type="button" class="menu-btn" aria-label="Menu" aria-expanded="false" aria-controls="site-nav"><span></span><span></span><span></span></button>
  <div class="menu-shade"></div>
</div>
<script src="nav.js?v=12" defer></script>"""



def ab(it, size_attr='width="56" height="56"'):
    cap = '<span class="cap">%s</span>' % esc(it["c"]) if it.get("c") else ""
    return ('<span class="ab"><img src="%s%s.jpg" %s alt="" loading="lazy"><b>%s</b>%s</span>'
            % (ICON_BASE, it["i"], size_attr, esc(it["n"]), cap))


def links(ls):
    return '<div class="more">%s</div>' % "".join('<a href="%s">%s</a>' % (esc(h), esc(t)) for t, h in ls)


def section(s):
    sid = s["id"]
    o = ['  <section class="pn" aria-labelledby="h-%s">' % sid, '    <h2 id="h-%s">%s</h2>' % (sid, esc(s["title"]))]
    if s.get("sub"):
        o.append('    <p class="sub">%s</p>' % s["sub"])
    t = s["type"]
    if t == "press":
        rows = []
        for r in s["rows"]:
            seq = ARROW.join(ab(i) for i in r["seq"])
            if r.get("note"):
                seq += '<span class="note">%s</span>' % r["note"]
            rows.append('<div class="sit"><span class="lab">%s</span><div class="seq">%s</div></div>' % (esc(r["label"]), seq))
        o.append("    " + "".join(rows))
    elif t in ("icons", "big"):
        seen_plain = False
        for g in s["groups"]:
            its = "".join(ab(i) for i in g["items"])
            if g.get("tag"):
                first = seen_plain
                seen_plain = False
                st = ' style="margin-top:14px"' if first else ""
                o.append('    <div class="row"%s><div><span class="tag">%s</span><div class="row">%s</div></div></div>' % (st, esc(g["tag"]), its))
            else:
                seen_plain = True
                o.append('    <div class="row">%s</div>' % its)
    elif t == "talents":
        o.append('    <div id="calc" class="calc">Loading talents&hellip;</div>')
        o.append("    " + links(s["links"]))
    elif t == "macros":
        arts = []
        for m in s["items"]:
            arts.append('<article class="mac" data-name="%s"><div class="mh"><img src="%s%s.jpg" width="44" height="44" alt="" loading="lazy">'
                        '<div><h3>%s</h3><p>%s</p></div></div><pre><code></code></pre><button type="button" class="copy btn-secondary">Copy</button></article>'
                        % (esc(m["name"]), ICON_BASE, m["i"], esc(m["name"]), esc(m["when"])))
        o.append('    <div class="macs">%s</div>' % "".join(arts))
        o.append("    " + links(s["links"]))
    elif t == "links":
        o.append("    " + links(s["links"]))
    else:
        raise SystemExit("unknown section type " + t)
    if t == "press" or t in ("icons", "big"):
        if s.get("after"):
            o.append('    <p class="sub" style="margin:12px 0 0">%s</p>' % s["after"])
    o.append("  </section>")
    return "\n".join(o)


def wowhead_order(cls, code):
    """(order string, guide url) from talent-orders.js (Wowhead's own point order), or None."""
    src = open(os.path.join(ROOT, "talent-orders.js"), encoding="utf-8").read()
    i = src.index("window.TALENT_ORDERS =") + len("window.TALENT_ORDERS =")
    data, _ = json.JSONDecoder().raw_decode(src[i:].lstrip())
    hit = (data.get(cls) or {}).get(code)
    return (hit[1], hit[0]) if hit else None


def config(d):
    """The window.QS object the page script (quickstart.js) reads."""
    t = next(s for s in d["sections"] if s["type"] == "talents")
    b = {"code": t["code"]}
    if t.get("steps"):
        b["steps"] = t["steps"]
        b["order_from"] = t.get("order_from", "Order from our guide.")
    else:
        w = wowhead_order(d["class"], t["code"])
        if w:
            b["order"], b["order_url"] = w
    cfg = {"cls": d["class"], "clsName": d["class"].capitalize(), "key": d["spec_key"], "build": b}
    return json.dumps(cfg, ensure_ascii=False, separators=(",", ":"))


def foot(d):
    if d.get("foot"):
        return d["foot"]
    tail = " and in-game tests. Your tooltip wins." if d["tested"] == "yes" else ". Not all of it is tested in game yet: your tooltip wins."
    return "Numbers from Wowhead&rsquo;s WoW: Forever data (patch %s)%s" % (d["patch"], tail)


def head(d, file, suffix, body):
    title = d["title"]
    desc = d.get("description") or "%s quick start for WoW Forever: what to press, talents and macros to copy." % title
    return (HEAD.replace("@TOPBARCSS@", TOPBAR_CSS.rstrip("\n")).replace("@LINKS@", LINKS).replace("@TOPBAR@", TOPBAR)
            .replace("@TITLE@", esc(title)).replace("@SUFFIX@", suffix).replace("@BODY@", body)
            .replace("@DESC@", esc(desc)).replace("@FILE@", file))


def banner(d, col, arts):
    art = "".join('<i data-spec="%s"></i>' % a for a in sorted(set(arts), key=arts.index))
    return ('  <header class="banner" style="--c:%s">\n    <div class="banner-art" aria-hidden="true">%s</div>\n'
            '    <div class="banner-text"><img src="%sclassicon_%s.jpg" alt="" width="64" height="64"><div><h1>%s</h1><p>%s</p></div></div>\n  </header>\n'
            '  <div id="provenance"></div>\n') % (col, art, ICON_BASE, d["class"], esc(d["title"]), esc(d["tagline"]))


def hub(d, file, col):
    """A class hub: spec portals (to the quick starts) and cards that only link to pages that hold the data."""
    out = head(d, file, "", "pg-shq pg-hub")
    out += '<main class="wrap" style="--c:%s">\n' % col
    out += banner(d, col, [p["spec"] for p in d["portals"]])
    out += '  <p class="lede">%s</p>\n\n' % esc(d["lede"])
    out += '  <nav class="portals%s" aria-label="%s specs">\n' % (" n4" if len(d["portals"]) == 4 else "", esc(d["class"].capitalize()))
    for p in d["portals"]:
        out += ('    <a class="portal" data-spec="%s" href="%s"><span><i class="sig" data-spec="%s" aria-hidden="true"></i>%s</span><small>%s</small></a>\n'
                % (p["spec"], esc(p["href"]), p["spec"], esc(p["name"]), esc(p["small"])))
    out += "  </nav>\n\n  <div class=\"hub\">\n"
    for c in d["cards"]:
        lis = "".join('<li><a%s href="%s"%s>%s%s</a></li>' % (
            ' class="ext"' if l.get("ext") else "", esc(l["href"]), ' target="_blank" rel="noopener"' if l.get("ext") else "",
            esc(l["t"]), "<small>%s</small>" % esc(l["small"]) if l.get("small") else "") for l in c["links"])
        out += ('    <section class="card" aria-labelledby="h-%s">\n      <h2 id="h-%s">%s</h2>\n      <p>%s</p>\n      <ul>%s</ul>\n    </section>\n'
                % (c["id"], c["id"], esc(c["title"]), esc(c["text"]), lis))
    out += "  </div>\n\n  <p class=\"hubnote\">%s</p>\n</main>\n" % esc(d["note"])
    out += '<script src="footer.js" defer></script>\n<script src="provenance.js" defer></script>\n</body>\n</html>\n'
    return out


def page(d, file, col):
    if d.get("kind") == "hub":
        return hub(d, file, col)
    title = d["title"]
    out = head(d, file, " quick start", "pg-shq")
    art = "".join('<i data-spec="%s"></i>' % d["art"] for _ in range(3))
    out += '<main class="wrap" style="--c:%s">\n' % col
    out += ('  <header class="banner" style="--c:%s">\n    <div class="banner-art" aria-hidden="true">%s</div>\n'
            '    <div class="banner-text"><img src="%sclassicon_%s.jpg" alt="" width="64" height="64"><div><h1>%s</h1><p>%s</p></div></div>\n  </header>\n'
            '  <div id="provenance"></div>\n\n') % (col, art, ICON_BASE, d["class"], esc(title), esc(d["tagline"]))
    out += "\n\n".join(section(s) for s in d["sections"]) + "\n"
    out += '  <p class="foot">%s</p>\n</main>\n' % foot(d)
    out += "".join('<script src="%s"></script>\n' % s for s in SCRIPTS)
    out += "<script>window.QS=%s;</script>\n" % config(d)
    out += '<script src="quickstart.js?v=%s"></script>\n' % QS_VERSION
    out += '<script src="footer.js" defer></script>\n<script src="provenance.js" defer></script>\n</body>\n</html>\n'
    return out


def main():
    check = "--check" in sys.argv
    colors = class_colors()
    bad = []
    for path in sorted(glob.glob(os.path.join(ROOT, "tools", "quickstart", "*.json"))):
        d = json.load(open(path, encoding="utf-8"))
        file = os.path.splitext(os.path.basename(path))[0]
        new = page(d, file, colors[d["class"]])
        target = os.path.join(ROOT, "guides", file + ".html")
        old = open(target, encoding="utf-8", newline="").read() if os.path.exists(target) else None
        if old != new:
            bad.append(file)
            if not check:
                open(target, "w", encoding="utf-8", newline="").write(new)
    if check:
        if bad:
            print("quick start pages out of date: " + ", ".join(bad) + "\nrun: python tools/gen_quickstart.py")
            sys.exit(1)
        print("quick start pages match their data")
    else:
        print("wrote: " + (", ".join(bad) if bad else "nothing, already up to date"))


if __name__ == "__main__":
    main()
