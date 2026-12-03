"""Fetch Method and Icy Veins pages for every non-Shaman spec; keep headings, paragraphs and list items."""
import json, re, time, html, urllib.request
from html.parser import HTMLParser

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}


def get(u):
    return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=30).read().decode("utf-8", "replace")


class Text(HTMLParser):
    def __init__(self):
        super().__init__()
        self.out, self.skip, self.stack, self.buf, self.ol = [], 0, [], "", []

    def handle_starttag(self, tag, a):
        if tag in ("script", "style", "nav", "footer", "header"):
            self.skip += 1
        if tag in ("h1", "h2", "h3", "h4", "li", "p"):
            self.flush()
            self.stack.append(tag)
        if tag in ("ol", "ul"):
            self.flush()
            self.ol.append([tag, 0])
        if tag == "img":
            d = dict(a)
            if d.get("alt") and self.stack:
                pass

    def handle_endtag(self, tag):
        if tag in ("script", "style", "nav", "footer", "header") and self.skip:
            self.skip -= 1
        if tag in ("h1", "h2", "h3", "h4", "li", "p"):
            self.flush()
            if self.stack:
                self.stack.pop()
        if tag in ("ol", "ul") and self.ol:
            self.ol.pop()

    def handle_data(self, d):
        if not self.skip:
            self.buf += d

    def flush(self):
        t = " ".join(self.buf.split())
        self.buf = ""
        if not t or not self.stack:
            return
        tag = self.stack[-1]
        if tag == "li":
            if not self.ol:
                return
            self.ol[-1][1] += 1
            t = ("%d. " % self.ol[-1][1] if self.ol[-1][0] == "ol" else "- ") + t
        elif tag[0] == "h":
            t = "#" * int(tag[1]) + " " + t
        self.out.append(t)


def text(page):
    p = Text()
    p.feed(page)
    return "\n".join(p.out)


CLASSES = ["priest", "warlock", "mage", "rogue", "druid", "hunter", "paladin", "warrior"]
index = get("https://www.icy-veins.com/wow-forever/")
icy_links = sorted(set(re.findall(r'href="(?:https://www\.icy-veins\.com|//www\.icy-veins\.com)?/wow-forever/([a-z-]+-pve-guide)"', index)))
print("icy guides:", [l for l in icy_links if "shaman" not in l])
SPECS = {"priest": ["discipline", "holy", "shadow"], "warlock": ["affliction", "demonology", "destruction"], "mage": ["arcane", "fire", "frost"],
         "rogue": ["assassination", "combat", "subtlety"], "druid": ["balance", "feral", "restoration", "guardian"],
         "hunter": ["beast-mastery", "marksmanship", "survival"], "paladin": ["holy", "protection", "retribution"], "warrior": ["arms", "fury", "protection"]}
out = {}
for cls, specs in SPECS.items():
    for spec in specs:
        pages = {}
        for name, path in (("method_talents", "talents"), ("method_rotation", "rotation-and-playstyle"), ("method_stats", "bis-gear-and-stats")):
            u = "https://www.method.gg/wow-forever/class-guides/%s-%s/%s" % (spec, cls, path)
            try:
                pages[name] = {"url": u, "text": text(get(u))}
            except Exception as e:
                pages[name] = {"url": u, "error": str(e)}
            time.sleep(1)
        for l in [x for x in icy_links if x.startswith("%s-%s-" % (spec, cls))]:
            u = "https://www.icy-veins.com/wow-forever/" + l
            try:
                page = get(u)
                pages[l] = {"url": u, "text": text(page)}
                subs = sorted(set(re.findall(r'/wow-forever/(%s-%s-[a-z-]*(?:rotation|stat|talent|spec-builds)[a-z-]*)"' % (spec, cls), page)))
                for s in subs[:4]:
                    time.sleep(1)
                    pages[s] = {"url": "https://www.icy-veins.com/wow-forever/" + s, "text": text(get("https://www.icy-veins.com/wow-forever/" + s))}
            except Exception as e:
                pages[l] = {"url": u, "error": str(e)}
            time.sleep(1)
        out[cls + "/" + spec] = pages
        print(cls, spec, {k: len(v.get("text", "")) or "ERR" for k, v in pages.items()}, flush=True)
        json.dump(out, open("all/cross.json", "w", encoding="utf-8"))
