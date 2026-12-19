#!/usr/bin/env python3
"""Adds the PvP gear links to the quick start data (spec pages and class hub gear card), idempotent.

data/pvp/<specKey>.json decides which specs use which page ("covers", default: just itself).
Run after adding a data/pvp file, then python tools/gen_quickstart.py. Hunter's hub is hand-written
(guides/hunter.html) and not handled here.
"""
import glob, json, os, re

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QS = os.path.join(ROOT, "tools", "quickstart")


def rw(path, fn):
    raw = open(path, encoding="utf-8", newline="").read()
    nl = "\r\n" if "\r\n" in raw else "\n"
    new = fn(raw.replace("\r\n", "\n"))
    if new != raw.replace("\r\n", "\n"):
        open(path, "w", encoding="utf-8", newline="").write(new.replace("\n", nl))
        return True
    return False


FILES = {"druid-feral-combat": ["druid-feral-dps", "druid-feral-tank"]}   # portal key -> quick start files


def link_spec(f, href, spec):
    if not os.path.exists(f):
        print("no quick start file for", f)
        return

    def spec_fn(t):
        if href in t:
            return t
        return re.sub(r'(\n(\s*)\[\n\s*"All [A-Za-z ]+ macros",\n\s*"macros.html"\n\s*\])',
                      lambda m: m.group(1) + ',\n%s[\n%s "PvP gear",\n%s "%s"\n%s]' % (m.group(2), m.group(2), m.group(2), href, m.group(2)), t, count=1)
    if rw(f, spec_fn):
        print("linked", spec)


def main():
    pages = []
    for p in sorted(glob.glob(os.path.join(ROOT, "data", "pvp", "*.json"))):
        d = json.load(open(p, encoding="utf-8"))
        if "specKey" in d:
            pages.append(d)
    for d in pages:
        href = "guides/%s-pvp.html" % d["specKey"]
        for spec in d.get("covers") or [d["specKey"]]:
            if d["classKey"] == "shaman":
                continue   # done by hand in phase 2
            for f in [os.path.join(QS, n + ".json") for n in FILES.get(spec, [spec])]:
                link_spec(f, href, spec)
    by_class = {}
    for d in pages:
        by_class.setdefault(d["classKey"], []).append(d)
    for cls, ds in by_class.items():
        f = os.path.join(QS, cls + ".json")
        if cls in ("shaman", "hunter") or not os.path.exists(f):
            continue

        def hub_fn(t, ds=ds, cls=cls):
            out = t
            for d in ds:
                href = "guides/%s-pvp.html" % d["specKey"]
                title = (d["specName"] if len(ds) > 1 else d["class"]) + " PvP gear"   # several pages: name the spec(s) it is for
                if href in out:   # keep the label right when a class gains a second page
                    out = re.sub(r'("t": ")[^"]*(",\s*"small": "[^"]*",\s*"href": "%s")' % re.escape(href),
                                 lambda m: m.group(1) + title + m.group(2), out, count=1)
                    continue
                entry = '{\n     "t": "%s",\n     "small": "%s, blue and epic",\n     "href": "%s"\n    }' % (title, d["setName"], href)
                out = re.sub(r'(\{\s*"t": "Professions and enchants",\s*"href": "professions.html#bis/%s"\s*\})' % cls,
                             lambda m: m.group(1) + ",\n    " + entry, out, count=1)
            return out
        if rw(f, hub_fn):
            print("hub", cls)


if __name__ == "__main__":
    main()
