#!/usr/bin/env python3
"""Keeps the shared top bar CSS identical on every page (CLAUDE.md hard rule 3).

The CSS lives once, in CSS below. Every page carries a copy between the markers
`/* topbar:begin */` and `/* topbar:end */`; this script rewrites those copies.

  python tools/sync_topbar.py           rewrite the copies that differ
  python tools/sync_topbar.py --check   exit 1 if any copy differs (CI runs this), or if the nav links differ

The first run on a page that has no markers yet replaces everything from `.topbar{` up to the page's
`@media (prefers-reduced-motion:reduce){.topbar nav a` line. Page-specific topbar rules (the Home page's sound
buttons, the launch plan's progress bars) stay OUTSIDE the markers, in the page's own CSS.
"""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PAGES = ["addons", "builds", "guides/hunter", "guides/shaman-resto-guide", "index", "library-books", "news", "professions", "auction-house", "talents",
         "template", "macros", "guides/pvp-gear"]  # macros.html is generated from template.html; kept in step here so a stale build shows up
import glob  # noqa: E402
PAGES += sorted("guides/" + os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(ROOT, "tools", "quickstart", "*.json")))  # generated quick starts and hubs
import json  # noqa: E402
PAGES += sorted("guides/%s-pvp" % json.load(open(p, encoding="utf-8"))["specKey"] for p in glob.glob(os.path.join(ROOT, "data", "pvp", "*.json"))
                if "specKey" in json.load(open(p, encoding="utf-8")))  # generated PvP gear pages (tools/make_pvp_page.py)
BEGIN, END = "/* topbar:begin */", "/* topbar:end */"

CSS = BEGIN + r"""
.topbar{position:sticky;top:0;z-index:20;display:grid;grid-template-columns:1fr auto 1fr;align-items:center;gap:12px;padding:8px 20px;
  background:var(--noise),linear-gradient(180deg,var(--leather-600) 0%,var(--leather-800) 100%);
  border-bottom:2px solid var(--bronze-500);box-shadow:inset 0 -8px 12px -8px rgba(var(--abyss-rgb),.8),0 1px 0 rgba(var(--gold-rgb),.3),0 4px 14px rgba(var(--abyss-rgb),.6);
  transition:background-color .25s ease,border-color .25s ease}
.topbar .site-title{display:flex;align-items:center;min-height:44px;font:400 21px/1.1 var(--serif);color:var(--gold-300);text-decoration:none;letter-spacing:.04em;justify-self:start}
.topbar nav{display:flex;gap:4px;flex-wrap:wrap;justify-content:center;justify-self:center}
@media (max-width:1250px){
  .topbar{grid-template-columns:1fr;justify-items:center;text-align:center;gap:2px}
  .topbar .site-title{justify-self:center;min-height:32px}
}
/* links: small capitals on the leather, no boxes; a glowing diamond marks the page, a gold line grows under the pointer */
.topbar nav a{position:relative;display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:4px 14px 6px;
  font:400 15px/1.1 var(--serif);letter-spacing:.12em;color:var(--vellum-dim);text-decoration:none;text-shadow:0 1px 2px var(--abyss);
  background:linear-gradient(var(--gold-400),var(--gold-400)) center calc(100% - 8px)/0 1px no-repeat;transition:background-size .2s ease,color .2s ease}
.topbar nav a:hover{color:var(--vellum);background-size:calc(100% - 28px) 1px}
.topbar nav a[aria-current="page"]{color:var(--gold-300);background-image:linear-gradient(180deg,rgba(var(--gold-rgb),.16),transparent 70%);background-size:100% 100%;background-position:center}
.topbar nav a[aria-current="page"]::after{content:"";position:absolute;left:50%;bottom:3px;width:7px;height:7px;margin-left:-4px;transform:rotate(45deg);background:var(--gold-300);box-shadow:0 0 9px 2px var(--rune-glow),0 0 4px var(--gold-300)}
/* Classes menu: a button that opens a panel of the nine classes with their specs, centred under the bar */
.topbar .nav-classes{display:contents}
.topbar .nav-moredrop{display:block;position:relative}
.topbar .nav-classes-btn,.topbar .nav-more-btn{position:relative;display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:4px 14px 6px;cursor:pointer;
  font:400 15px/1.1 var(--serif);letter-spacing:.12em;text-transform:uppercase;color:var(--vellum-dim);text-shadow:0 1px 2px var(--abyss);background:transparent;border:0;border-radius:0;
  background:linear-gradient(var(--gold-400),var(--gold-400)) center calc(100% - 8px)/0 1px no-repeat;transition:background-size .2s ease,color .2s ease}
.topbar .nav-classes-btn::after,.topbar .nav-more-btn::after{content:"";width:6px;height:6px;margin-top:-3px;border:solid currentColor;border-width:0 1.5px 1.5px 0;transform:rotate(45deg);transition:transform .2s ease}
.topbar .nav-classes.open .nav-classes-btn::after,.topbar .nav-moredrop.open .nav-more-btn::after{margin-top:3px;transform:rotate(225deg)}
.topbar .nav-classes-btn:hover,.topbar .nav-classes.open .nav-classes-btn,.topbar .nav-more-btn:hover,.topbar .nav-moredrop.open .nav-more-btn{color:var(--vellum);background-size:calc(100% - 28px) 1px}
.topbar .nav-classes-btn.here,.topbar .nav-more-btn.here{color:var(--gold-300)}
.topbar .nav-classes-btn:focus-visible,.topbar .nav-more-btn:focus-visible{outline:2px solid var(--bronze-500);outline-offset:2px}
.topbar .classes-menu{display:none;position:absolute;left:50%;top:100%;z-index:30;width:min(860px,96vw);transform:translateX(-50%);
  grid-template-columns:repeat(3,minmax(0,1fr));gap:4px 18px;padding:14px 18px 16px;text-align:left;
  background:var(--noise),linear-gradient(180deg,var(--leather-600),var(--leather-800));border:1px solid var(--bronze-500);border-top:0;border-radius:0 0 var(--radius) var(--radius);
  max-height:calc(100vh - var(--topbar-h,74px) - 8px);overflow-y:auto;overscroll-behavior:contain;scrollbar-width:thin;scrollbar-color:var(--bronze-500) transparent;
  box-shadow:0 14px 30px rgba(var(--abyss-rgb),.75)}
.topbar .nav-classes.open .classes-menu{display:grid}
.topbar .cm-class{display:flex;flex-direction:column;padding:6px 0 8px;border-bottom:1px solid rgba(var(--abyss-rgb),.5)}
.topbar .classes-menu a{min-height:36px;padding:2px 8px;gap:8px;font:400 15px/1.2 var(--sans);letter-spacing:.02em;text-transform:none;color:var(--vellum-dim);background:none}
.topbar .classes-menu a:hover,.topbar .classes-menu a:focus-visible{color:var(--vellum);background:rgba(var(--abyss-rgb),.4)}
.topbar .classes-menu a[aria-current="page"]{color:var(--gold-300)}
.topbar .classes-menu a[aria-current="page"]::after{display:none}
.topbar .classes-menu a.cm-hub{min-height:40px;font:400 16px/1.2 var(--serif);letter-spacing:.1em;text-transform:uppercase;color:var(--own,var(--gold-300));border-bottom:1px solid var(--bronze-500)}
.topbar .classes-menu a.cm-hub img{width:24px;height:24px;border:1px solid var(--own,var(--bronze-500));border-radius:50%}
.topbar .cm-spec{display:flex;align-items:center;justify-content:space-between;gap:6px}
.topbar .classes-menu a.cm-pvp{min-height:28px;margin-right:2px;padding:0 8px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--gold-300);border:1px solid var(--bronze-500);border-radius:var(--radius)}
.topbar .cm-chips{display:flex;gap:6px;padding:4px 8px 2px}
.topbar .classes-menu a.cm-chip{min-height:28px;padding:0 10px;font-size:12px;letter-spacing:.06em;text-transform:uppercase;color:var(--vellum);border:1px solid var(--bronze-500);border-radius:var(--radius)}
.topbar .classes-menu a.cm-all{grid-column:1/-1;justify-content:center;min-height:40px;margin-top:2px;font:400 14px/1.2 var(--serif);letter-spacing:.1em;text-transform:uppercase;color:var(--gold-300);border:1px solid var(--bronze-500);border-radius:var(--radius)}
.topbar .more-menu{display:none;position:absolute;right:0;top:100%;z-index:30;min-width:210px;padding:8px;text-align:left;
  background:var(--noise),linear-gradient(180deg,var(--leather-600),var(--leather-800));border:1px solid var(--bronze-500);border-top:0;border-radius:0 0 var(--radius) var(--radius);
  box-shadow:0 14px 30px rgba(var(--abyss-rgb),.75)}
.topbar .nav-moredrop.open .more-menu{display:block}
.topbar .tools-menu{right:auto;left:0}
.topbar .cm-spec > a.cm-pvp:only-child{margin:2px 0 2px 8px}
.topbar .more-menu a{display:flex;align-items:center;min-height:44px;padding:2px 12px;font:400 15px/1.2 var(--sans);letter-spacing:.02em;text-transform:none;color:var(--vellum-dim);background:none}
.topbar .more-menu a:hover,.topbar .more-menu a:focus-visible{color:var(--vellum);background:rgba(var(--abyss-rgb),.4)}
.topbar .more-menu a[aria-current="page"]{color:var(--gold-300)}
.topbar .more-menu a[aria-current="page"]::after{display:none}
/* the main tool carries a small gem */
@media (min-width:701px){
  .topbar nav a[href="talents.html"]::before{content:"";flex:none;width:8px;height:8px;transform:rotate(45deg);background:linear-gradient(135deg,var(--ice),var(--arcane) 55%,var(--bronze-700));border:1px solid var(--gold-400)}
}
.topbar .menu-btn,.topbar .menu-close,.topbar .menu-shade,.topbar .nav-group{display:none}
.topbar .nav-more,.topbar .nav-home{display:none}
@media (min-width:701px) and (max-width:900px){.topbar nav{gap:0}.topbar nav a{padding:4px 8px 6px;font-size:13.5px;letter-spacing:.05em}}
@media (min-width:701px) and (max-width:780px){.topbar nav a{padding:4px 6px 6px;font-size:13px;letter-spacing:.03em}}
/* Phones: wordmark left, buttons right, the links in a leather drawer from the left (nav.js). */
@media (max-width:700px){
  .topbar{display:flex;align-items:center;justify-items:initial;text-align:left;gap:8px;padding:6px 8px 6px 14px}
  .topbar.menu-open{z-index:100}
  .topbar .site-title{flex:1 1 auto;min-width:0;min-height:44px;text-align:left;justify-self:start;font-size:16px;white-space:nowrap}
  .topbar .menu-btn{flex:none;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:5px;width:44px;height:44px;padding:0;
    background:var(--btn-face);border:1px solid var(--bronze-500);border-radius:var(--radius);cursor:pointer}
  .topbar .menu-btn span{display:block;width:20px;height:2px;background:var(--gold-300)}
  .topbar nav{position:fixed;left:0;top:0;bottom:0;z-index:2;display:flex;flex-direction:column;flex-wrap:nowrap;justify-content:flex-start;gap:0;
    width:min(320px,86vw);height:100vh;height:100dvh;overflow-y:auto;overscroll-behavior:contain;
    padding:calc(8px + env(safe-area-inset-top,0px)) 0 calc(20px + env(safe-area-inset-bottom,0px));
    background:var(--noise),linear-gradient(90deg,var(--leather-800),var(--leather-600) 70%,var(--leather-800));
    border-right:2px solid var(--bronze-500);box-shadow:8px 0 30px rgba(var(--abyss-rgb),.8);
    transform:translateX(-105%);visibility:hidden;transition:transform .22s ease,visibility 0s linear .22s}
  .topbar nav{scrollbar-width:thin;scrollbar-color:var(--bronze-500) transparent}
  .topbar nav::-webkit-scrollbar{width:8px}
  .topbar nav::-webkit-scrollbar-thumb{background:var(--bronze-500);border-radius:var(--radius)}
  .topbar nav::-webkit-scrollbar-track{background:transparent}
  .topbar.menu-open nav{transform:none;visibility:visible;transition:transform .22s ease}
  .topbar .menu-close{display:flex;align-self:flex-end;flex:none;align-items:center;justify-content:center;width:44px;height:44px;margin:0 10px 4px 0;
    font:400 28px/1 var(--sans);color:var(--vellum);background:transparent;border:1px solid var(--bronze-500);border-radius:var(--radius);cursor:pointer}
  .topbar .nav-group{display:block;flex:none;margin:12px 20px 4px;padding-bottom:6px;border-bottom:1px solid var(--bronze-500);
    font:400 13px/1 var(--serif);letter-spacing:.16em;color:var(--vellum-dim)}
  .topbar nav a,.topbar nav a:hover,.topbar nav a:active,.topbar nav a[aria-current="page"]{
    flex:none;display:flex;align-items:center;gap:14px;min-height:52px;text-shadow:none;padding:0 20px;font:400 18px/1.2 var(--serif);letter-spacing:.08em;text-transform:uppercase;
    color:var(--vellum);background:transparent;border:0;border-bottom:1px solid rgba(var(--abyss-rgb),.45);border-radius:0;box-shadow:none;transform:none}
  .topbar nav a.nav-more,.topbar nav a.nav-home{display:flex}
  .topbar .nav-moredrop{display:none}
  .topbar nav a::before{content:"";flex:none;width:9px;height:9px;transform:rotate(45deg);border:1px solid var(--bronze-500)}
  .topbar nav a[aria-current="page"]{color:var(--gold-300);background:rgba(var(--abyss-rgb),.35)}
  .topbar nav a[aria-current="page"]::after{display:none}
  .topbar nav a[aria-current="page"]::before{background:var(--gold-300);border-color:var(--gold-300);box-shadow:0 0 10px var(--gold-300)}
  .topbar .nav-group.nav-classes-group{display:none}
  .topbar .nav-classes{display:block;flex:none}
  .topbar .nav-classes-btn{width:100%;min-height:52px;padding:0 20px;gap:14px;font:400 18px/1.2 var(--serif);letter-spacing:.08em;color:var(--vellum);
    background:transparent;border-bottom:1px solid rgba(var(--abyss-rgb),.45);justify-content:space-between;text-shadow:none}
  .topbar .nav-classes-btn.here{color:var(--gold-300)}
  .topbar .classes-menu{position:static;display:none;width:auto;transform:none;grid-template-columns:1fr;gap:0;padding:0;border:0;border-radius:0;
    background:rgba(var(--abyss-rgb),.35);box-shadow:none;max-height:none;overflow:visible}
  .topbar .nav-classes.open .classes-menu{display:block}
  .topbar .cm-class{padding:0;border-bottom:1px solid rgba(var(--abyss-rgb),.45)}
  .topbar nav .classes-menu a,.topbar nav .classes-menu a:hover{min-height:44px;padding:0 20px 0 34px;font:400 16px/1.2 var(--sans);letter-spacing:.02em;text-transform:none;color:var(--vellum-dim);border:0;background:transparent}
  .topbar nav .classes-menu a::before{display:none}
  .topbar nav .classes-menu a.cm-hub{min-height:48px;padding-left:20px;font:400 17px/1.2 var(--serif);letter-spacing:.08em;text-transform:uppercase;color:var(--own,var(--gold-300))}
  .topbar nav .classes-menu a.cm-pvp{min-height:44px;margin:0;padding:0 20px;border:0;font-size:13px}
  .topbar .cm-chips{padding:0 20px 8px;gap:8px}
  .topbar nav .classes-menu a.cm-chip{min-height:44px;padding:0 14px;border:1px solid var(--bronze-500);font-size:13px}
  .topbar nav .classes-menu a.cm-all{min-height:48px;margin:8px 20px;padding:0 14px;justify-content:center;font:400 14px/1.2 var(--serif);letter-spacing:.08em;text-transform:uppercase;color:var(--gold-300)}
  .topbar .cm-spec{display:flex;justify-content:space-between}
  .topbar .menu-shade{display:block;position:fixed;inset:0;z-index:1;background:rgba(var(--abyss-rgb),.7);opacity:0;visibility:hidden;transition:opacity .22s ease,visibility 0s linear .22s}
  .topbar.menu-open .menu-shade{opacity:1;visibility:visible;transition:opacity .22s ease}
}
@media (max-width:700px) and (prefers-reduced-motion:reduce){.topbar nav,.topbar .menu-shade{transition:none}}
html.menu-lock,html.menu-lock body{overflow:hidden}
""" + END + "\n"


def nav_links(html):
    m = re.search(r'<div class="topbar">.*?<nav[^>]*>(.*?)</nav>', html, re.S)
    return re.findall(r'<a href="([^"]+)"[^>]*>([^<]*)</a>', m.group(1)) if m else None


def synced(html):
    """The page text with its topbar CSS replaced by CSS (LF line endings)."""
    if BEGIN in html:
        a, b = html.index(BEGIN), html.index(END) + len(END)
        return html[:a] + CSS.rstrip("\n") + html[b:]
    a = html.index(".topbar{")
    m = re.search(r"^@media \(prefers-reduced-motion:reduce\)\{\.topbar nav a", html[a:], re.M)
    if not m:
        raise SystemExit("no reduced-motion line after .topbar{ to anchor on")
    return html[:a] + CSS + html[a + m.start():]


def main():
    check = "--check" in sys.argv
    bad, links = [], {}
    for page in PAGES:
        path = os.path.join(ROOT, page + ".html")
        raw = open(path, encoding="utf-8", newline="").read()
        crlf = "\r\n" in raw
        html = raw.replace("\r\n", "\n")
        new = synced(html)
        links[page] = nav_links(html)
        if new != html:
            bad.append(page)
            if not check:
                open(path, "w", encoding="utf-8", newline="").write(new.replace("\n", "\r\n") if crlf else new)
    ref = links[PAGES[0]]
    for page, l in links.items():
        if l != ref:
            bad.append(page + " (nav links differ)")
    if check:
        if bad:
            print("top bar drift: " + ", ".join(bad) + "\nrun: python tools/sync_topbar.py (and python build.py for macros.html)")
            sys.exit(1)
        print("top bar identical on all pages")
    else:
        print("rewrote: " + (", ".join(bad) if bad else "nothing, already in sync"))


if __name__ == "__main__":
    main()
