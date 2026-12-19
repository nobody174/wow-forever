#!/usr/bin/env python3
"""Link checker for the static site: every internal link, anchor, query value and referenced file must resolve.

    python tools/check_links.py             # offline checks (what CI runs); exit 1 on any problem
    python tools/check_links.py --external  # also asks every external URL once (slow, needs a network, warnings only)

What it checks, per page (*.html):
  * href / src / content / fetch() targets that are local files: the file exists (query strings ignored).
  * "#id" links: the id exists on that page, or the fragment is a route the page itself understands (professions.html#bis/hunter, talents.html#legacy ...); routes are validated against the data behind them.
  * only builds.html reads a query string (?class=<Class>, with an optional <spec>/<view>/<kind> route); any other is reported.
  * duplicate ids within one page, and manifest.webmanifest icon files.
Standard library only.
"""
import glob
import json
import os
import re
import sys
from urllib.parse import unquote, urlsplit, parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CLASSES = ["priest", "warlock", "mage", "rogue", "druid", "shaman", "hunter", "paladin", "warrior"]


def read(name):
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        return f.read()


# Root pages plus the class guides in guides/. A guide page carries <base href="../">, so its links resolve from the
# site root like a root page's (checked below).
PAGES = sorted(os.path.relpath(p, ROOT).replace(os.sep, "/")
               for p in glob.glob(os.path.join(ROOT, "*.html")) + glob.glob(os.path.join(ROOT, "guides", "*.html")))
SOURCES = {p: read(p) for p in PAGES}


def static_ids(html):
    """Ids written in the markup (not those a script creates later)."""
    body = re.sub(r"<script\b.*?</script>", "", html, flags=re.S | re.I)
    return re.findall(r'\sid="([^"]+)"', body)


IDS = {p: static_ids(s) for p, s in SOURCES.items()}


# --- what the pages understand in the URL ---------------------------------------------------------------------------------
def block_keys(src, var):
    """Top-level keys of `var NAME = { key: ..., key: ... }` in a page script."""
    m = re.search(r"var %s = \{(.*?)^  \};" % var, src, flags=re.S | re.M)
    if not m:
        return None
    return re.findall(r"^    (\w+):", m.group(1), flags=re.M)


PROF_VIEWS = re.search(r"var VIEWS = \[([^\]]*)\]", SOURCES["professions.html"])
PROF_VIEWS = re.findall(r'"([^"]+)"', PROF_VIEWS.group(1)) if PROF_VIEWS else []


def builds_link_ok(query, frag):
    """builds.html?class=Hunter#marksmanship/builds/raid: a known class, and a spec of it in the route."""
    m = re.match(r"class=([A-Z][a-z]+)$", query)
    if not m:
        return False
    line = next(l for l in read("class-guides.js").splitlines() if l.startswith("window.CLASS_GUIDES = "))
    cls = json.loads(line.split("=", 1)[1].strip().rstrip(";")).get(m.group(1))
    if cls is None:
        return m.group(1) == "Shaman"  # Shaman has its own layout (shaman.js), no class-guides entry
    if not frag:
        return True
    parts = frag.split("/")
    if parts[0] not in [s[0] for s in cls["specs"]]:
        return False
    if len(parts) > 1 and parts[1] not in ("builds", "macros", "sources"):
        return False
    return len(parts) < 3 or parts[2] in ("raid", "dungeon", "pvp", "leveling")


def route_ok(page, frag):
    """True/False when the page has a hash route for this fragment, None when the page has none."""
    f = unquote(frag).lower()
    if page == "professions.html":
        parts = f.split("/")
        if parts[0] not in PROF_VIEWS and parts[0] != "list":
            return False
        return len(parts) < 2 or parts[0] != "bis" or parts[1] in CLASSES
    if page == "talents.html":
        parts = f.split("/")
        return parts[0] == "legacy" or parts[0] in CLASSES
    return None



# --- collecting the links -------------------------------------------------------------------------------------------------
def local_refs(html):
    """(kind, url) for every reference the markup or its scripts make to something on this site or the web."""
    out = []
    for m in re.finditer(r'\b(href|src)="([^"]*)"', html):
        out.append((m.group(1), m.group(2)))
    for m in re.finditer(r'<meta[^>]+(?:property|name)="(?:og:image|twitter:image|og:url)"[^>]*content="([^"]*)"', html):
        out.append(("meta", m.group(1)))
    for m in re.finditer(r'fetch\(\s*"([^"]+)"', html):
        out.append(("fetch", m.group(1)))
    return out


def split_url(url):
    u = urlsplit(url.replace("&amp;", "&"))
    return u.scheme, u.netloc, u.path, u.query, u.fragment


def main():
    external = "--external" in sys.argv
    problems, warnings, ext_urls = [], [], {}
    checked = 0

    for page in PAGES:
        html = SOURCES[page]
        if page.startswith("guides/") and '<base href="../">' not in html:
            problems.append("%s: no <base href=\"../\"> (its links would resolve inside guides/)" % page)
        seen, dupes = set(), set()
        for i in IDS[page]:
            (dupes if i in seen else seen).add(i)
        for d in sorted(dupes):
            problems.append("%s: id '%s' is used more than once" % (page, d))

        for kind, url in local_refs(html):
            url = url.strip()
            if not url or url.startswith(("mailto:", "data:", "javascript:", "tel:")):
                continue
            scheme, host, path, query, frag = split_url(url)
            if scheme in ("http", "https"):
                if host.endswith("nobody174.github.io") and path.startswith("/wow-forever/"):
                    path, scheme = path[len("/wow-forever/"):], ""
                else:
                    ext_urls.setdefault(url, []).append(page)
                    continue
            # a JS template piece, not a whole link
            if "'" in url or "${" in url or "+" in url:
                continue
            checked += 1
            where = "'%s'" % url
            target = path or page
            if path == "/":
                target = "index.html"
            if path and not path.startswith("/"):
                if not os.path.exists(os.path.join(ROOT, path)):
                    problems.append("%s: %s points to a file that does not exist" % (page, where))
                    continue
            elif path.startswith("/"):
                problems.append("%s: %s is root-relative (it breaks under /wow-forever/)" % (page, where))
                continue
            if kind == "fetch" and (frag or query):
                continue
            if query and target == "builds.html":
                if not builds_link_ok(query, frag):
                    problems.append("%s: %s is not a class and spec that builds.html knows" % (page, where))
                continue
            if query and target == "macros.html" and query in ["class=" + c.capitalize() for c in CLASSES]:
                continue   # macros.html reads ?class=<Class> (template.html)
            if query and target.endswith(".html"):
                problems.append("%s: %s has a query string but %s does not read one" % (page, where, target))
            if frag and target.endswith(".html"):
                if frag == "":
                    continue
                ok = route_ok(target, frag)
                if ok is None:
                    ok = frag in IDS[target]
                if not ok:
                    problems.append("%s: %s has no '#%s' on %s" % (page, where, frag, target))
            elif frag == "" and url.endswith("#"):
                pass  # a bare "#" (JS-driven button); allowed

    # the manifest's icons and the files it names
    try:
        man = json.loads(read("manifest.webmanifest"))
        for ic in man.get("icons", []):
            checked += 1
            if not os.path.exists(os.path.join(ROOT, ic["src"].split("?")[0])):
                problems.append("manifest.webmanifest: icon '%s' does not exist" % ic["src"])
        for key in ("start_url",):
            if key in man and not os.path.exists(os.path.join(ROOT, man[key].split("?")[0].split("#")[0] or "index.html")):
                problems.append("manifest.webmanifest: %s '%s' does not exist" % (key, man[key]))
    except FileNotFoundError:
        warnings.append("no manifest.webmanifest")

    if external:
        import urllib.request
        # Sites that refuse scripts (403/429) and URL pieces cut out of JavaScript string concatenation are not dead links.
        BOT_WALLS = ("curseforge.com", "mobalytics.gg", "kingboost.net", "ahledger.com", "fonts.googleapis.com", "fonts.gstatic.com")
        for url, pages in sorted(ext_urls.items()):
            if any(c in url for c in (chr(39), '+', ' ', chr(34), chr(10))):   # a piece of JavaScript, not a URL
                continue
            if url.rstrip("/").count("/") == 2:   # a bare host (preconnect hint): nothing to answer
                continue
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "road-to-forever-link-check"})
                with urllib.request.urlopen(req, timeout=15) as r:
                    code = r.status
            except Exception as e:  # network trouble is a warning, never a failure
                code = getattr(e, "code", None) or type(e).__name__
            if code in (403, 429) and any(h in url for h in BOT_WALLS):
                continue
            if code != 200:
                warnings.append("external %s answered %s (on %s)" % (url, code, ", ".join(sorted(set(pages)))))

    print("%d pages, %d local references, %d external URLs%s" % (
        len(PAGES), checked, len(ext_urls), "" if external else " (not asked: add --external)"))
    for w in warnings:
        print("WARN  " + w)
    for p in problems:
        print("FAIL  " + p)
    if problems:
        print("%d problem(s)" % len(problems))
        return 1
    print("links ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
