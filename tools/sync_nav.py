#!/usr/bin/env python3
"""One source for the top bar links (with the Classes menu) and the class tab strip.

  python tools/sync_nav.py           rewrite <nav id="site-nav"> and the nav.js ?v= on every page, and the class tab strips
  python tools/sync_nav.py --check   exit 1 if any page differs (CI)

The top bar CSS is tools/sync_topbar.py; the menu behaviour is nav.js. The Classes menu is plain links, so it works without JS.
Menu and tab data come from tools/quickstart/*.json (hubs and portals) and data/pvp/*.json (PvP gear pages).
Each page keeps its own aria-current / placeholder attributes on the fixed links (a[href] -> attribute text).
"""
import glob
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, "tools"))
NAV_JS_V = 16
ICON_BASE = "https://wow.zamimg.com/images/wow/icons/large/"
CLASS_ORDER = ["druid", "hunter", "mage", "paladin", "priest", "rogue", "shaman", "warlock", "warrior"]  # alphabetical, same order everywhere on the site
TOOLS = [("talents.html", "Talent / Legacy Calc"), ("professions.html", "Professions"), ("auction-house.html", "Auction House"),
         ("macros.html", "Macros")]
FIXED = ["index.html", "builds.html", "talents.html", "professions.html", "auction-house.html", "macros.html", "addons.html",
         "library-books.html", "news.html"]
TABS_BEGIN, TABS_END = "<!-- class-tabs:begin -->", "<!-- class-tabs:end -->"


def esc(s):
    return s.replace("&", "&amp;").replace('"', "&quot;").replace("<", "&lt;")


LABELS = {}   # pvp page -> tab label, filled by classes()


def classes():
    """{class: {"hub": href, "specs": [{"name", "href", "pvp": href or None}]}} from the quick start data."""
    pvp = {}
    for p in glob.glob(os.path.join(ROOT, "data", "pvp", "*.json")):
        d = json.load(open(p, encoding="utf-8"))
        if "specKey" not in d:   # backgrounds.json, prices.json: not a gear page
            continue
        page = "guides/%s-pvp.html" % d["specKey"]
        if os.path.exists(os.path.join(ROOT, page)):
            # "covers": spec keys that share this set (default: just the spec itself); "tabLabel": tab text
            for k in d.get("covers") or [d["specKey"]]:
                pvp[k] = page
            LABELS[page] = d.get("tabLabel") or d["specName"] + " PvP gear"
    out = {}
    for p in glob.glob(os.path.join(ROOT, "tools", "quickstart", "*.json")):
        d = json.load(open(p, encoding="utf-8"))
        if d.get("kind") != "hub":
            continue
        out[d["class"]] = {"hub": "guides/%s.html" % d["class"], "specs": [
            {"name": s["name"], "href": s["href"], "pvp": pvp.get(s["spec"])} for s in d["portals"]]}
    out.setdefault("hunter", {"hub": "guides/hunter.html", "specs": [  # hand-written hub, no quick start data for the hub itself
        {"name": n, "href": "guides/hunter-%s.html" % k, "pvp": pvp.get("hunter-" + k)}
        for n, k in (("Beast Mastery", "beast-mastery"), ("Marksmanship", "marksmanship"), ("Survival", "survival"))]})
    return out


def menu_html():
    c = classes()
    o = ['    <div class="nav-classes">',
         '      <button type="button" class="nav-classes-btn" aria-expanded="false" aria-controls="classes-menu">Classes</button>',
         '      <div class="classes-menu" id="classes-menu">']
    for cls in CLASS_ORDER:
        d = c[cls]
        name = cls.capitalize()
        o.append('        <div class="cm-class" style="--own:%s">' % class_color(cls))
        o.append('          <a class="cm-hub" href="%s"><img src="%sclassicon_%s.jpg" alt="" width="24" height="24" loading="lazy">%s</a>' % (d["hub"], ICON_BASE, cls, name))
        pages = {}
        for s_ in d["specs"]:
            if s_["pvp"]:
                pages.setdefault(s_["pvp"], []).append(s_["name"])
        one = len(pages) == 1
        chips = '<a class="cm-chip" href="builds.html?class=%s">Builds</a><a class="cm-chip" href="macros.html?class=%s">Macros</a>' % (name, name)
        if one:
            chips += '<a class="cm-chip" href="%s">PvP gear</a>' % next(iter(pages))
        o.append('          <span class="cm-chips">%s</span>' % chips)
        for s in d["specs"]:
            row = '<a href="%s">%s</a>' % (s["href"], esc(s["name"]))
            if s["pvp"] and not one and len(pages[s["pvp"]]) == 1:
                row += '<a class="cm-pvp" href="%s">PvP gear</a>' % s["pvp"]
            o.append('          <span class="cm-spec">%s</span>' % row)
        if not one:
            for href, names in pages.items():
                if len(names) > 1:
                    o.append('          <span class="cm-spec"><a class="cm-pvp" href="%s">PvP gear: %s</a></span>' % (href, esc(" + ".join(names))))
        o.append("        </div>")
    o.append('        <a class="cm-all" href="builds.html">All builds: compare every class</a>')
    o.append('        <a class="cm-all" href="guides/pvp-gear.html">All PvP gear: every set at a glance</a>')
    o += ["      </div>", "    </div>"]
    return "\n".join(o)


def drop_html(cls, ident, label, links):
    """Desktop dropdown (Tools, More). On phones the drawer shows the same links as a flat group instead."""
    return "\n".join([
        '    <div class="nav-moredrop%s">' % cls,
        '      <button type="button" class="nav-more-btn" aria-expanded="false" aria-controls="%s">%s</button>' % (ident, label),
        '      <div class="more-menu%s" id="%s">' % (cls.replace("nav-", "").replace("drop", "-menu") if cls else "", ident)]
        + ['        <a href="%s">%s</a>' % l for l in links]
        + ['      </div>', '    </div>'])


def more_html():
    return drop_html("", "more-menu", "More", [("news.html", "News"), ("library-books.html", "Library Books")])


def tools_html(link=None):
    return drop_html(" nav-toolsdrop", "tools-menu", "Tools", TOOLS)


def class_color(cls):
    src = open(os.path.join(ROOT, "nav.js"), encoding="utf-8").read()
    return dict(re.findall(r'(\w+): "(#[0-9A-Fa-f]{6})"', re.search(r"var COL = \{(.*?)\};", src, re.S).group(1)))[cls]


def nav_html(attrs=None):
    """The whole <nav>. attrs: {href: attribute text} kept from the page (aria-current, build placeholders)."""
    a = attrs or {}

    def link(href, text, cls=""):
        return '    <a%s href="%s"%s>%s</a>' % (' class="%s"' % cls if cls else "", href, a.get(href, ""), text)
    return "\n".join([
        '  <nav id="site-nav" aria-label="Site">',
        '    <button type="button" class="menu-close" aria-label="Close menu">&times;</button>',
        link("index.html", "Home", "nav-home"),
        '    <span class="nav-group nav-classes-group">Classes</span>',
        menu_html(),
        tools_html(),
        '    <span class="nav-group nav-more">Tools</span>',
    ] + [link(h, t, "nav-more") for h, t in TOOLS] + [
        link("addons.html", "Addons"),
        more_html(),
        '    <span class="nav-group nav-more">More</span>',
        link("news.html", "News", "nav-more"), link("library-books.html", "Library Books", "nav-more"),
        "  </nav>"])


NAV_RE = re.compile(r'  <nav id="site-nav" aria-label="Site">.*?\n  </nav>', re.S)


def kept_attrs(html):
    m = NAV_RE.search(html)
    out = {}
    if m:
        for href, attr in re.findall(r'<a(?: class="[^"]*")? href="([^"]+)"([^>]*)>', m.group(0)):
            if href in FIXED:
                out[href] = attr
    return out


def tabs_html(page):
    """The tab strip for guides/<page>.html, or None if the page is not part of a class."""
    c = classes()
    base = os.path.basename(page)
    for cls in CLASS_ORDER:
        d = c[cls]
        names = {d["hub"]: "Overview"}
        extra = []
        for s in d["specs"]:
            names[s["href"]] = s["name"]
            if s["pvp"] and all(s["pvp"] != h for h, _ in extra):
                extra.append((s["pvp"], LABELS.get(s["pvp"], s["name"] + " PvP gear")))
        extra.extend((h, t) for h, t in CLASS_EXTRA.get(cls, []))
        entries = [(h, t) for h, t in names.items()] + extra
        if any(h.endswith("/" + base) for h, _ in entries):
            o = ['  <nav class="class-tabs" aria-label="%s pages">' % cls.capitalize()]
            for h, t in entries:
                cur = ' aria-current="page"' if h.endswith("/" + base) else ""
                o.append('    <a href="%s"%s>%s</a>' % (h, cur, esc(t)))
            o.append("  </nav>")
            return "\n".join(o)
    return None


CLASS_EXTRA = {"shaman": [("guides/shaman-resto-guide.html", "Resto guide")]}


def tabs_block(page):
    t = tabs_html(page)
    return None if t is None else "  " + TABS_BEGIN + "\n" + t + "\n  " + TABS_END


def sync_text(html, page):
    """html with the nav, the nav.js version and (guides) the tab strip brought in step."""
    html = NAV_RE.sub(lambda m: nav_html(kept_attrs(html)), html, count=1)
    html = re.sub(r'nav\.js\?v=\d+', "nav.js?v=%d" % NAV_JS_V, html)
    blk = tabs_block(page) if page.startswith("guides/") else None
    if blk:
        if TABS_BEGIN in html:
            html = re.sub(re.escape("  " + TABS_BEGIN) + r".*?" + re.escape(TABS_END), lambda m: blk, html, count=1, flags=re.S)
        else:
            anchor = re.search(r'(  </header>\n)', html)
            if anchor:
                html = html[:anchor.end()] + blk + "\n" + html[anchor.end():]
    return html


def pages():
    out = []
    for p in sorted(glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "guides", "*.html"))):
        rel = os.path.relpath(p, ROOT).replace("\\", "/")
        if rel != "404.html" and '<nav id="site-nav"' in open(p, encoding="utf-8").read():
            out.append(rel)
    return out


def main():
    check = "--check" in sys.argv
    bad = []
    for rel in pages():
        path = os.path.join(ROOT, rel)
        raw = open(path, encoding="utf-8", newline="").read()
        crlf = "\r\n" in raw
        html = raw.replace("\r\n", "\n")
        new = sync_text(html, rel)
        if new != html:
            bad.append(rel)
            if not check:
                open(path, "w", encoding="utf-8", newline="").write(new.replace("\n", "\r\n") if crlf else new)
    print(("out of date: " if check else "rewrote: ") + (", ".join(bad) or "nothing, already in sync"))
    if check and bad:
        sys.exit(1)


if __name__ == "__main__":
    main()
