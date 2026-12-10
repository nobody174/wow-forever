"""Layout preview: where every frame of our windows ends up on screen, without the game.

Loads the addon in the fake WoW client of the tests (plus addon/tests/layout_stubs.lua for geometry), logs in, opens
every tab, Tweaks page and own dialog, and writes to addon/tools/out/: one picture per page (PNG with Pillow, SVG
without), index.html and layout.json (the frame tree with resolved rectangles, for comparing two runs).

With --check it also looks for layout bugs and exits 1 if there are any. Limits and accepted exceptions (each with a
reason) live in addon/tools/layout_budget.json.

Usage (repo root):
  python addon/tools/layout_preview.py [--scale 1.0] [--skin codex|classic|all] [--page talents]
                                       [--class PRIEST --spec 1] [--check] [--addon DIR] [--out DIR]

Our own Codex textures are drawn in the PNGs (with Pillow); the game's art is only a box.
What it cannot see: real font metrics (text widths are estimates), the game's textures, combat, timing.
Needs: lupa (as for the tests); Pillow is optional.
"""
import argparse
import fnmatch
import html
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TESTS = os.path.normpath(os.path.join(HERE, "..", "tests"))
sys.path.insert(0, TESTS)
import run_tests  # noqa: E402  (the same addon loader the tests use)

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    Image = None

BUDGET = os.path.join(HERE, "layout_budget.json")
SCREEN = (1920, 1080)
DEFAULT_SKINS = ["classic", "codex"]
BUTTONS = ("Button", "CheckButton")


# ---------------------------------------------------------------------------
# Loading the addon
# ---------------------------------------------------------------------------
def lua_path(path):
    return path.replace("\\", "/")


def start(skin, scale, cls):
    stubs = lua_path(os.path.join(TESTS, "layout_stubs.lua"))
    before = ('assert(loadfile("%s"))() TEST.layout.setScreen(%d, %d, %r) '
              "TEST.classToken = %r TEST.className = %r TEST.level = 40 TEST.talentPoints = 31"
              % (stubs, SCREEN[0], SCREEN[1], scale, cls, cls.capitalize()))
    lua = run_tests.new_runtime(before_load=before)
    # The tests park the bundled macro set; here the pages should be full.
    lua.execute("NS.MacroData = NS.MacroDataReal")
    # A talent tree for the player's class, from the shipped data, so the client "has" talents to read.
    lua.execute("""
      local data = NS.TalentData and NS.TalentData.classes[%r]
      if data then
        for t, tree in ipairs(data.trees) do
          TEST.tabNames[t] = tree.name
          TEST.talentTabs[t] = {}
          for i, x in ipairs(tree.talents) do
            TEST.talentTabs[t][i] = { name = x.n, tier = x.r + 1, column = x.c + 1, rank = 0, maxRank = x.m }
          end
        end
      end
    """ % cls.lower())
    lua.execute("TEST.fire('ADDON_LOADED', 'RoadToForever') TEST.fire('PLAYER_LOGIN') TEST.runTimers() R2FDB.settings.reduceMotion = true")
    if not lua.eval("R2F.Theme.IsValid(%r)" % skin):
        raise SystemExit("unknown skin %r" % skin)
    lua.execute("R2F.Theme.Set(%r)" % skin)
    return lua


def pages(lua, cls, spec):
    """(page id, Lua that opens it, global name of the window to capture)."""
    out = [("home", "R2F.MainWindow.Show('home')", "R2FMain"),
           ("home-welcome", # a real new install has no saved file (0 reminders on), not the used profile the other pages start from
            "PREVIEW_SAVED_DB = R2FDB R2FDB = nil R2F.Library.Init() "
            "PREVIEW_AFTER = function() R2FDB = PREVIEW_SAVED_DB R2F.Library.Init() end "
            "R2F.MainWindow.Show('home') R2F.Home.Welcome()", "R2FMain")]
    show_talents = """
      R2F.MainWindow.Show('talents') R2F.TalentPanel.SelectClass(%(c)r)
      local best, points
      for _, b in ipairs(R2F.TalentCalc.Recommended(%(c)r)) do
        local n, sum = 0, 0
        for part in (b.code .. '-'):gmatch('([^%%-]*)%%-') do
          n = n + 1
          if n == %(s)d then for d in part:gmatch('%%d') do sum = sum + tonumber(d) end end
        end
        if not points or sum > points then best, points = b.code, sum end
      end
      if best then R2F.TalentPanel.SetBoardUnchecked(%(c)r, best) end
    """ % {"c": cls.lower(), "s": spec}
    out.append(("talents", show_talents, "R2FMain"))
    out.append(("macros", "R2F.MainWindow.Show('macros') local s = R2F.Library.SECTION_ORDER[%r] "
                          "R2F.MacroBook.ShowSection(%r, s and s[%d])" % (cls, cls, spec + 1), "R2FMain"))
    keys = lua.eval("(function() local s = {} for _, p in ipairs(R2F.GameplayTab.PAGES) do s[#s + 1] = p.key end "
                    "return table.concat(s, ',') end)()")
    for key in keys.split(","):
        out.append(("gameplay-" + key, "R2F.MainWindow.Show('gameplay') R2F.GameplayTab.ShowPage(%r)" % key, "R2FMain"))
    out.append(("training", "R2F.MainWindow.Show('training')", "R2FMain"))
    out.append(("pvp", "R2F.MainWindow.Show('pvp')", "R2FMain"))
    out.append(("bizme", "ForeverMyBis = nil R2F.MainWindow.Show('bizme') R2F.BiZMeTab.Refresh()", "R2FMain"))
    sample = lua_path(os.path.join(TESTS, "fmb_sample.lua"))
    out.append(("bizme-fmb", 'assert(loadfile("%s"))() FMB_SAMPLE() C_Map = C_Map or {} '
                             'C_Map.GetBestMapForUnit = function() return 1435 end '
                             "R2F.MainWindow.Show('bizme') R2F.BiZMeTab.Refresh()" % sample, "R2FMain"))
    out.append(("options", "R2F.MainWindow.Show('options')", "R2FMain"))
    out += [
        ("dialog-import", "R2F.ImportFrame.Show()", "R2FImport"),
        ("dialog-confirm", "R2F.General.Save() R2F.UI.Confirm(R2F.L.GENERAL_CONFIRM:format(table.concat(R2F.General.Describe(), '\\n')), "
                           "R2F.L.GENERAL_GO, R2F.L.BTN_CANCEL, function() end)", "R2FConfirm"),
        ("dialog-prompt", "R2F.UI.Prompt(R2F.L.TALENT_SAVE_PROMPT or 'Name', 'My loadout', 'Save', "
                          "R2F.L.BTN_CANCEL, function() end)", "R2FPrompt"),
        ("dialog-copy", "R2F.UI.ShowCopy('https://nobody174.github.io/wow-forever/talents.html', R2F.L.TALENT_COPY_HINT)",
         "R2FCopy"),
    ]
    return out


def to_py(node):
    return {k: (list(v.values()) if k in ("color", "textColor", "texcoord", "vertex") else v)
            for k, v in node.items()}


def capture(lua, open_code, window):
    lua.execute(open_code)
    lua.execute("TEST.runTimers()")
    if not lua.eval("_G.%s ~= nil" % window):
        return None
    snap = lua.eval("TEST.layout.snapshot(_G.%s)" % window)
    lua.execute("if PREVIEW_AFTER then PREVIEW_AFTER() PREVIEW_AFTER = nil end")
    nodes = [to_py(snap[i]) for i in range(1, len(snap) + 1)]
    root = lua.eval("_G.%s.__seq" % window)
    if window != "R2FMain":
        lua.execute("_G.%s:Hide()" % window)
    return root, nodes


# ---------------------------------------------------------------------------
# Checks
# ---------------------------------------------------------------------------
def describe(n):
    bits = [n.get("name") or n["kind"]]
    if n.get("scrollbar"):
        bits.append("(scroll bar)")
    if n.get("text"):
        bits.append('"%s"' % n["text"].replace("\n", " ")[:40])
    if n.get("tex"):
        bits.append(n["tex"].replace("\\", "/").split("/")[-1])
    if n.get("src"):
        bits.append("[%s]" % n["src"])
    return " ".join(bits)


def has_area(n):
    return "l" in n and n["r"] - n["l"] > 0.01 and n["t"] - n["b"] > 0.01


def drawn(n):
    if n["kind"] == "Texture":
        return bool(n.get("drawn"))
    if n["kind"] == "FontString":
        return bool(n.get("text"))
    return True


def over(n, bound, horizontal=True, vertical=True):
    """How far (units) n sticks out of bound, per side."""
    d = {}
    if horizontal:
        d["left"], d["right"] = bound["l"] - n["l"], n["r"] - bound["r"]
    if vertical:
        d["bottom"], d["top"] = bound["b"] - n["b"], n["t"] - bound["t"]
    return d


def check_page(page, root_seq, nodes, tol, scale, budget, skin):
    by = {n["seq"]: n for n in nodes}
    root = by.get(root_seq)
    found = []
    if not root or not has_area(root):
        return [("anchors", "the window itself has no rectangle", root or {"kind": "window"})]
    flagged = set()

    for n in nodes:                       # creation order: parents come before their children
        if n.get("err") == "loop":
            found.append(("anchors", "anchor loop", n))
            continue
        if n.get("err") == "noanchor":
            if n["kind"] in ("Frame", "Button", "CheckButton", "ScrollFrame", "EditBox", "Slider") or n.get("text"):
                found.append(("anchors", "visible but has no anchor", n))
            continue
        if n.get("truncated"):
            found.append(("truncated", n["truncated"], n))
        if n is root or not has_area(n) or n.get("isLabel") or not (drawn(n)):
            continue
        # What it must stay inside: the nearest clipping parent or scroll area, else the window.
        bound, horizontal, vertical, label, scrolled = root, True, True, "the window", False
        if n.get("scrollChild"):
            bound, vertical, label = by.get(n.get("parent"), root), False, "its scroll frame"
        else:
            p = by.get(n.get("parent"))
            while p and p is not root:
                if p.get("scrollChild"):
                    sf = by.get(p.get("parent"))
                    if sf and has_area(sf) and has_area(p):
                        bound = {"l": sf["l"], "r": sf["r"], "b": p["b"], "t": p["t"]}
                        label, scrolled = "the scroll area", True
                    break
                if p.get("clips") and has_area(p):
                    bound, label = p, "its clipping parent"
                    break
                p = by.get(p.get("parent"))
        # Empty containers cannot be seen inside a scroll area: only what they hold counts there.
        if scrolled and n["kind"] == "Frame":
            continue
        sides = {k: v for k, v in over(n, bound, horizontal, vertical).items() if v > tol}
        if not sides:
            continue
        n["outside"] = True
        p, covered = by.get(n.get("parent")), False
        while p:
            covered = covered or p["seq"] in flagged
            p = by.get(p.get("parent"))
        flagged.add(n["seq"])
        if not covered:
            how = ", ".join("%s %.0f" % (k, v) for k, v in sorted(sides.items()))
            found.append(("outside", "sticks out of %s: %s" % (label, how), n))

    buttons = [n for n in nodes if n["kind"] in BUTTONS and has_area(n)]
    for i, a in enumerate(buttons):
        for b in buttons[i + 1:]:
            if a.get("parent") != b.get("parent"):
                continue
            w = min(a["r"], b["r"]) - max(a["l"], b["l"])
            h = min(a["t"], b["t"]) - max(a["b"], b["b"])
            if w > tol and h > tol:
                found.append(("overlap", "overlaps %s by %.0f x %.0f" % (describe(button_named(b, nodes)), w, h),
                              button_named(a, nodes)))

    if root.get("name") == "R2FMain":
        w, h = root["r"] - root["l"], root["t"] - root["b"]
        if abs(scale - 1.0) < 1e-6:
            screen_h = 768.0
            screen_w = screen_h * SCREEN[0] / SCREEN[1]
            if w > screen_w or h > screen_h:
                found.append(("window", "%.0f x %.0f is larger than the screen at UI scale 1.0" % (w, h), root))
        limits = budget["main_window"]["max"]
        mw, mh = limits.get(skin, limits["*"])
        if w > mw + 0.5 or h > mh + 0.5:
            found.append(("window", "%.0f x %.0f is larger than the budget %d x %d" % (w, h, mw, mh), root))
    return found


def button_named(button, nodes):
    """The button with its label text, so a report says which one it is."""
    for n in nodes:
        if n.get("isLabel") and n.get("parent") == button["seq"] and n.get("text"):
            return dict(button, text=n["text"])
    return button


def accepted(budget, check, skin, page, detail, where):
    for ex in budget.get("exceptions", []):
        if not ex.get("reason"):
            raise SystemExit("layout_budget.json: every exception needs a reason: %r" % ex)
        if (ex.get("check", check) == check and fnmatch.fnmatch(skin, ex.get("skin", "*"))
                and fnmatch.fnmatch(page, ex.get("page", "*")) and ex.get("where", "") in where
                and ex.get("detail", "") in detail):
            return ex
    return None


# ---------------------------------------------------------------------------
# Pictures
# ---------------------------------------------------------------------------
COLOURS = {"window": (235, 235, 235), "panel": (90, 120, 170), "button": (70, 200, 110), "text": (230, 215, 150),
           "texture": (120, 90, 140), "scroll": (60, 200, 210), "truncated": (255, 40, 40), "outside": (255, 150, 0)}


def kind_of(n, root_seq):
    if n["seq"] == root_seq:
        return "window"
    if n["kind"] in BUTTONS:
        return "button"
    if n["kind"] == "FontString":
        return "text"
    if n["kind"] == "Texture":
        return "texture"
    if n.get("scrollFrame") or n.get("scrollChild") or n.get("scrollbar"):
        return "scroll"
    return "panel"


def shapes(root_seq, nodes):
    """(node, pixel box, colour, is it text) in drawing order."""
    px = None
    for n in nodes:
        if n["seq"] == root_seq and has_area(n):
            px = SCREEN
    if not px:
        return
    by = {n["seq"]: n for n in nodes}
    unit = 768.0
    root = by[root_seq]
    for n in nodes:
        if not has_area(n) or not drawn(n):
            continue
        p = by.get(n.get("parent"))
        # Labels and art sit outside their little parents all the time; orange is for frames (and for findings).
        outside = n.get("outside") or (p and n["seq"] != root_seq and has_area(p)
                                       and n["kind"] not in ("Texture", "FontString")
                                       and any(v > 1 for v in over(n, p).values()))
        colour = COLOURS[kind_of(n, root_seq)]
        if outside:
            colour = COLOURS["outside"]
        if n.get("truncated"):
            colour = COLOURS["truncated"]
        yield n, colour, root, unit


def box_px(n, ui_h):
    k = SCREEN[1] / ui_h
    x0, x1 = n["l"] * k, n["r"] * k
    y0, y1 = SCREEN[1] - n["t"] * k, SCREEN[1] - n["b"] * k
    return [round(x0), round(y0), max(round(x0), round(x1)), max(round(y0), round(y1))], k


def font(size):
    for name in ("arial.ttf", "DejaVuSans.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            pass
    return ImageFont.load_default()


def own_texture(n):
    """The TGA of one of our Codex textures, or None (the game's art cannot be drawn)."""
    tex = (n.get("tex") or "").replace("\\", "/")
    if not Image or n["kind"] != "Texture" or "RoadToForever/media/codex/" not in tex:
        return None
    path = os.path.join(run_tests.ADDON, "media", "codex", *tex.split("RoadToForever/media/codex/")[1].split("/")) + ".tga"
    return path if os.path.isfile(path) else None


def texture_image(n, size, scale):
    """The texture as the game would show it: cropped (or tiled), sized, tinted, faded."""
    src = Image.open(own_texture(n)).convert("RGBA")
    w, h = size
    name = n["tex"].replace("\\", "/").split("/")[-1]
    if name in ("codex_stone", "codex_leather"):
        tile = src.resize((max(1, round(src.width * scale)), max(1, round(src.height * scale))))
        out = Image.new("RGBA", size)
        for x in range(0, w, tile.width):
            for y in range(0, h, tile.height):
                out.paste(tile, (x, y))
    else:
        c = n.get("texcoord")
        if c and len(c) >= 4:
            src = src.crop((round(c[0] * src.width), round(c[2] * src.height),
                            max(round(c[0] * src.width) + 1, round(c[1] * src.width)),
                            max(round(c[2] * src.height) + 1, round(c[3] * src.height))))
        out = src.resize(size, Image.BILINEAR)
    if n.get("desat"):
        out = Image.merge("RGBA", [out.convert("L")] * 3 + [out.split()[3]])
    tint = list(n.get("vertex") or [])[:3] or [1, 1, 1]
    alpha = n.get("alpha")
    gains = tint + [1 if alpha is None else alpha]
    return Image.merge("RGBA", [band.point(lambda v, g=g: min(255, round(v * g))) for band, g in zip(out.split(), gains)])


LAYERS = {"BACKGROUND": 0, "BORDER": 1, "ARTWORK": 2, "OVERLAY": 3}


def paint_order(items):
    """Frames' own art under their children's: parent depth, then draw layer, then creation."""
    by = {n["seq"]: n for n, _, _, _ in items}

    def depth(n):
        d, p = 0, by.get(n.get("parent"))
        while p:
            d, p = d + 1, by.get(p.get("parent"))
        return d
    return sorted(items, key=lambda i: (depth(i[0]), LAYERS.get(i[0].get("layer"), 2), i[0]["seq"]))


def draw(path, root_seq, nodes, ui_h):
    items = list(shapes(root_seq, nodes))
    if Image:
        img = Image.new("RGB", SCREEN, (18, 18, 22))
        d = ImageDraw.Draw(img)
        fonts = {}
        # Our own textures first (the HIGHLIGHT layer only shows under the mouse), then the outlines and text on top.
        for n, _, _, _ in paint_order(items):
            box, k = box_px(n, ui_h)
            size = (box[2] - box[0], box[3] - box[1])
            if n.get("layer") != "HIGHLIGHT" and own_texture(n) and size[0] > 0 and size[1] > 0:
                layer = texture_image(n, size, k)
                img.paste(layer, (box[0], box[1]), layer)
        for n, colour, _, _ in items:
            box, k = box_px(n, ui_h)
            if own_texture(n):
                continue
            if n["kind"] == "FontString":
                size = max(7, round(n.get("fontSize", 12) * k))
                f = fonts.setdefault(size, font(size))
                if n.get("truncated"):
                    d.rectangle(box, outline=colour)
                y = box[1]
                for line in n.get("wrapped", n["text"]).split("\n"):
                    d.text((box[0], y), line, fill=colour, font=f)
                    y += size + 2
            else:
                d.rectangle(box, outline=colour)
        img.save(path + ".png")
        return os.path.basename(path) + ".png"
    parts = ['<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d"><rect width="100%%" height="100%%" '
             'fill="#121216"/>' % SCREEN]
    for n, colour, _, _ in items:
        box, k = box_px(n, ui_h)
        c = "rgb(%d,%d,%d)" % colour
        if n["kind"] == "FontString":
            size = n.get("fontSize", 12) * k
            for i, line in enumerate(n.get("wrapped", n["text"]).split("\n")):
                parts.append('<text x="%d" y="%d" fill="%s" font-family="sans-serif" font-size="%d">%s</text>'
                             % (box[0], box[1] + size + i * (size + 2), c, size, html.escape(line)))
        if n["kind"] != "FontString" or n.get("truncated"):
            parts.append('<rect x="%d" y="%d" width="%d" height="%d" fill="none" stroke="%s"/>'
                         % (box[0], box[1], box[2] - box[0], box[3] - box[1], c))
    with open(path + ".svg", "w", encoding="utf-8") as fh:
        fh.write("".join(parts) + "</svg>")
    return os.path.basename(path) + ".svg"


# ---------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--scale", type=float, default=1.0, help="UI scale (0.64, 1.0, 1.5)")
    ap.add_argument("--skin", help="a look's key, codex, or all (default: classic and codex)")
    ap.add_argument("--page", help="only this page id (wildcards allowed, e.g. gameplay-*)")
    ap.add_argument("--class", dest="cls", default="PRIEST")
    ap.add_argument("--spec", type=int, default=1, choices=(1, 2, 3))
    ap.add_argument("--check", action="store_true", help="exit 1 on layout bugs")
    ap.add_argument("--addon", help="addon folder to load (default: addon/RoadToForever)")
    ap.add_argument("--out", default=os.path.join(HERE, "out"))
    args = ap.parse_args()
    if args.addon:
        run_tests.ADDON = os.path.abspath(args.addon)
    cls = args.cls.upper()
    with open(BUDGET, encoding="utf-8") as fh:
        budget = json.load(fh)

    if args.skin == "all":
        probe = start("classic", args.scale, cls)
        skins = probe.eval("(function() local s = {} for _, t in ipairs(R2F.Theme.LIST) do s[#s + 1] = t.key end "
                           "return table.concat(s, ',') end)()").split(",")
    else:
        skins = [args.skin] if args.skin else DEFAULT_SKINS

    os.makedirs(args.out, exist_ok=True)
    dump = {"screen": list(SCREEN), "scale": args.scale, "class": cls, "spec": args.spec, "skins": {}}
    index, failures, allowed, used = [], [], 0, set()
    ui_h = 768.0 / args.scale
    for skin in skins:
        lua = start(skin, args.scale, cls)
        tol = budget["tolerance_px"] * ui_h / SCREEN[1]
        dump["skins"][skin] = {}
        for page, code, window in pages(lua, cls, args.spec):
            if args.page and not fnmatch.fnmatch(page, args.page):
                continue
            try:
                got = capture(lua, code, window)
            except Exception as err:          # a page that cannot be opened is a finding, not a crash of the tool
                failures.append((skin, page, "error", str(err).split("\n")[0], ""))
                continue
            if not got:
                failures.append((skin, page, "error", "window %s was not created" % window, ""))
                continue
            root, nodes = got
            found = []
            for check, detail, node in check_page(page, root, nodes, tol, args.scale, budget, skin):
                where = describe(node)
                ex = accepted(budget, check, skin, page, detail, where)
                if ex:
                    allowed += 1
                    used.add(ex["reason"])
                    continue
                found.append((check, detail, where))
                failures.append((skin, page, check, detail, where))
            name = draw(os.path.join(args.out, "%s-%s" % (skin, page)), root, nodes, ui_h)
            index.append((skin, page, name, found))
            for n in nodes:
                for k in ("textColor", "color", "texcoord", "vertex", "alpha", "desat"):
                    n.pop(k, None)
                for k in ("l", "b", "r", "t", "textW", "fontSize"):
                    if k in n:
                        n[k] = round(n[k], 1)
            dump["skins"][skin][page] = nodes

    with open(os.path.join(args.out, "layout.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(dump, fh, indent=1, sort_keys=True)
    with open(os.path.join(args.out, "index.html"), "w", encoding="utf-8") as fh:
        fh.write('<!DOCTYPE html><meta charset="utf-8"><title>Layout preview</title>'
                 "<style>body{background:#111;color:#ddd;font:14px sans-serif}img{max-width:100%%;border:1px solid #444}"
                 "li{font-family:monospace}</style><h1>Layout preview, UI scale %s</h1>" % args.scale)
        for skin, page, name, found in index:
            fh.write("<h2>%s: %s (%d findings)</h2><ul>" % (skin, page, len(found)))
            fh.write("".join("<li>%s</li>" % html.escape("%s: %s: %s" % f) for f in found))
            fh.write('</ul><a href="%s"><img src="%s" loading="lazy"></a>' % (name, name))

    print("%d pictures in %s" % (len(index), args.out))
    if args.check:
        # The same bug in both looks is one line.
        grouped = {}
        for skin, page, check, detail, where in failures:
            grouped.setdefault((check, page, detail, where), []).append(skin)
        for (check, page, detail, where), where_skins in sorted(grouped.items()):
            times = len(where_skins) // len(set(where_skins))
            print("%-9s %-18s [%s] %s | %s%s" % (check, page, ",".join(sorted(set(where_skins))), detail, where,
                                                 " (x%d)" % times if times > 1 else ""))
        counts = {}
        for f in failures:
            counts[f[2]] = counts.get(f[2], 0) + 1
        print("layout check: %d finding(s) (%d distinct)%s, %d accepted exception(s)"
              % (len(failures), len(grouped),
                 " " + ", ".join("%s %d" % c for c in sorted(counts.items())) if counts else "", allowed))
        sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
