"""PvP tab art: rank insignia and battleground sigils, from the Gemini images to the sheets the game loads.

The images came from docs/plans/honor-tab-art-prompts.md: icons on a flat magenta background (#FF00FF), delivered as JPEG.
Two steps, both from the repo root:

    python addon/art/make_pvp_art.py key <folder with the Gemini JPEGs>   # one time: cuts every icon out, writes the masters
    python addon/art/make_pvp_art.py sheets                               # masters -> the sheets in addon/art/sources/codex/

`key` writes one transparent PNG per icon to addon/art/sources/pvp/ (rank-01 .. rank-14, bg-<name>; 256 px, the keyed
master). `sheets` builds, from the masters only (no Gemini files needed):
    addon/art/sources/codex/pvp_ranks.png   256x256, 4x4 cells of 64 px, rank 1 top left, row by row, cells 15 and 16 empty
    addon/art/sources/codex/pvp_bgs.png     128x128, 2x2 cells of 64 px, row by row: Alterac Valley, Warsong Gulch, Arathi Basin, Darkspear Islands
Then `python addon/art/slices_to_tga.py codex` turns them into TGA for the game (the game cannot read PNG).

Keying: the background is magenta, so "how magenta" (min(red, blue) minus green) gives the alpha, and the edge pixels are
un-mixed from the magenta so a JPEG fringe does not show. Needs Pillow only.
"""
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
MASTERS = ROOT / "art" / "sources" / "pvp"
SHEETS = ROOT / "art" / "sources" / "codex"
MASTER = 256            # px of a master (square)
CELL = 64               # px of a cell in a sheet
FIT = 60                # an icon is fitted into this many px of its cell (2 px margin each side)

# (master name, Gemini file, index of the icon in that file, left to right)
RANKS = [
    ("rank-01", "ranks-01-14.jpeg", 0),
    ("rank-02", "ranks-02-05.jpeg", 0), ("rank-03", "ranks-02-05.jpeg", 1),
    ("rank-04", "ranks-04-05-v2.jpeg", 0), ("rank-05", "ranks-04-05-v2.jpeg", 1),
    ("rank-06", "ranks-06-09.jpeg", 0), ("rank-07", "ranks-06-09.jpeg", 1),
    ("rank-08", "ranks-06-09.jpeg", 2), ("rank-09", "ranks-06-09.jpeg", 3),
    ("rank-10", "ranks-10-13.jpeg", 0),
    ("rank-11", "ranks-11-13-v2.jpeg", 0), ("rank-12", "ranks-11-13-v2.jpeg", 1), ("rank-13", "ranks-11-13-v2.jpeg", 2),
    ("rank-14", "rank-14-v2.jpeg", 0),
]
# battleground plaques: 2x2 grid in bg-sigils.jpeg (row, column), and the redone Alterac on its own
BGS = [("bg-alterac", "bg-alterac-v2.jpeg", None), ("bg-warsong", "bg-sigils.jpeg", (0, 1)),
       ("bg-arathi", "bg-sigils.jpeg", (1, 0)), ("bg-darkspear", "bg-sigils.jpeg", (1, 1))]
BG_ORDER = ["bg-alterac", "bg-warsong", "bg-arathi", "bg-darkspear"]


def magenta_alpha(r, g, b):
    """0 (background) .. 255 (icon) from how magenta a pixel is."""
    m = min(r, b) - g
    lo, hi = 40, 130
    if m <= lo:
        return 255
    if m >= hi:
        return 0
    return int(round(255 * (hi - m) / (hi - lo)))


def key(im):
    """RGB image on magenta -> RGBA, magenta removed and un-mixed from the edge pixels."""
    im = im.convert("RGB")
    w, h = im.size
    src = im.load()
    out = Image.new("RGBA", (w, h))
    dst = out.load()
    for y in range(h):
        for x in range(w):
            r, g, b = src[x, y]
            a = magenta_alpha(r, g, b)
            if a == 0:
                dst[x, y] = (0, 0, 0, 0)
            elif a == 255:
                # JPEG leaves a faint magenta tint a few pixels inside the edge; the palette has no blue or purple, so
                # blue never exceeds green, and red stays within what bronze and gold can have next to their green.
                dst[x, y] = (min(r, g * 2 + 12), g, min(b, g), 255)
            else:
                k = a / 255.0
                # p = k*c + (1-k)*M  ->  c = (p - (1-k)*M) / k, with M = (255, 0, 255)
                cr = max(0, min(255, int(round((r - (1 - k) * 255) / k))))
                cg = max(0, min(255, int(round(g / k))))
                cb = max(0, min(255, int(round((b - (1 - k) * 255) / k))))
                dst[x, y] = (min(cr, cg * 2 + 12), cg, min(cb, cg), a)
    return out


def runs(flags, min_gap=12, min_len=60):
    """Start/end of the stretches of True in a list, joining stretches closer than min_gap and dropping short ones."""
    spans, start = [], None
    for i, f in enumerate(flags + [False]):
        if f and start is None:
            start = i
        elif not f and start is not None:
            spans.append([start, i])
            start = None
    merged = []
    for s in spans:
        if merged and s[0] - merged[-1][1] < min_gap:
            merged[-1][1] = s[1]
        else:
            merged.append(s)
    return [(a, b) for a, b in merged if b - a >= min_len]


def solid(alpha, box, axis):
    """Per column (axis 0) or row (axis 1) inside box: does it hold clearly opaque pixels?"""
    x0, y0, x1, y1 = box
    px = alpha.load()
    if axis == 0:
        return [any(px[x, y] > 200 for y in range(y0, y1, 2)) for x in range(x0, x1)]
    return [any(px[x, y] > 200 for x in range(x0, x1, 2)) for y in range(y0, y1)]


def icons_in(rgba, grid=None):
    """Cut the icons out of a keyed image: left to right, or by (row, column) in a 2x2 grid."""
    alpha = rgba.getchannel("A")
    w, h = rgba.size
    if grid is None:
        cols = [(a, b) for a, b in runs(solid(alpha, (0, 0, w, h), 0))]
        found = []
        for a, b in cols:
            rws = runs(solid(alpha, (a, 0, b, h), 1))
            top, bottom = rws[0][0], rws[-1][1]
            found.append((a, top, b, bottom))
        return found
    cols = runs(solid(alpha, (0, 0, w, h), 0), min_gap=30)
    rws = runs(solid(alpha, (0, 0, w, h), 1), min_gap=30)
    if len(cols) != 2 or len(rws) != 2:
        raise SystemExit("expected a 2x2 grid, found %d columns and %d rows" % (len(cols), len(rws)))
    return [(cols[c][0], rws[r][0], cols[c][1], rws[r][1]) for r in range(2) for c in range(2)]


def square(rgba, size):
    """Crop to the content, fit it into a size x size square (transparent margin), keep the aspect ratio."""
    box = rgba.getchannel("A").point(lambda v: 255 if v > 8 else 0).getbbox()
    rgba = rgba.crop(box)
    w, h = rgba.size
    s = (size - 8) / max(w, h)
    # premultiplied resize, so the transparent pixels do not drag black into the edge
    pm = Image.new("RGBA", rgba.size)
    pm.paste(rgba)
    px = pm.load()
    for y in range(h):
        for x in range(w):
            r, g, b, a = px[x, y]
            px[x, y] = (r * a // 255, g * a // 255, b * a // 255, a)
    new = pm.resize((max(1, round(w * s)), max(1, round(h * s))), Image.LANCZOS)
    npx = new.load()
    for y in range(new.size[1]):
        for x in range(new.size[0]):
            r, g, b, a = npx[x, y]
            if a:
                npx[x, y] = (min(255, r * 255 // a), min(255, g * 255 // a), min(255, b * 255 // a), a)
    out = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    out.paste(new, ((size - new.size[0]) // 2, (size - new.size[1]) // 2))
    return out


def cmd_key(folder):
    folder = Path(folder)
    MASTERS.mkdir(parents=True, exist_ok=True)
    keyed = {}

    def get(name):
        if name not in keyed:
            keyed[name] = key(Image.open(folder / name))
        return keyed[name]

    for name, file, idx in RANKS:
        img = get(file)
        boxes = icons_in(img)
        if idx >= len(boxes):
            raise SystemExit("%s: wanted icon %d, found %d" % (file, idx, len(boxes)))
        square(img.crop(boxes[idx]), MASTER).save(MASTERS / (name + ".png"))
        print(name, file, idx, "of", len(boxes))
    for name, file, cell in BGS:
        img = get(file)
        if cell is None:
            boxes = icons_in(img)
            box = boxes[0]
        else:
            box = icons_in(img, grid=True)[cell[0] * 2 + cell[1]]
        square(img.crop(box), MASTER).save(MASTERS / (name + ".png"))
        print(name, file, cell)


def sheet(names, cols, path):
    rows = (len(names) + cols - 1) // cols
    side_w, side_h = cols * CELL, rows * CELL
    out = Image.new("RGBA", (side_w, side_h), (0, 0, 0, 0))
    for i, name in enumerate(names):
        m = Image.open(MASTERS / (name + ".png")).convert("RGBA")
        # fit into FIT px, centred in the cell
        cellimg = square(m, FIT + 8)          # 'square' keeps a 4 px margin each side: FIT + 8 gives FIT px of icon
        cell = Image.new("RGBA", (CELL, CELL), (0, 0, 0, 0))
        cell.paste(cellimg, ((CELL - cellimg.size[0]) // 2, (CELL - cellimg.size[1]) // 2))
        out.paste(cell, ((i % cols) * CELL, (i // cols) * CELL))
    SHEETS.mkdir(parents=True, exist_ok=True)
    out.save(path)
    print("wrote", path, out.size)


def cmd_sheets():
    sheet(["rank-%02d" % n for n in range(1, 15)], 4, SHEETS / "pvp_ranks.png")
    sheet(BG_ORDER, 2, SHEETS / "pvp_bgs.png")


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "key":
        cmd_key(sys.argv[2])
    elif len(sys.argv) == 2 and sys.argv[1] == "sheets":
        cmd_sheets()
    else:
        raise SystemExit(__doc__)
