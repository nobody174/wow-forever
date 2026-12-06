"""The spec paintings and the sigil atlas of the addon, made from the site's own art.

    python addon/art/make_spec_art.py        # then: python addon/art/slices_to_tga.py codex

assets/art/specs/<spec>.webp -> addon/RoadToForever/media/codex/art/<spec>.tga (256 x 256, 24-bit; the game stretches
it back to the upright shape of a tree, which keeps the addon inside its size budget).
specs.css sigils -> addon/art/sources/codex/codex_sigils.png (512 x 256, 8 x 4 cells of 64 px, white, tinted in game).
"""
import math
import re
import xml.etree.ElementTree as ET

from PIL import Image, ImageDraw

import specs_css
import tga_rle

ADDON_ART = specs_css.ROOT / "addon" / "art"
SOURCE = specs_css.ROOT / "assets" / "art" / "specs"
OUT = specs_css.ROOT / "addon" / "RoadToForever" / "media" / "codex" / "art"
STONE = (24, 22, 20)
SIZE, FADE = 256, 14
CELL, SUPER = 64, 4


def painting(key):
    im = Image.open(SOURCE / (key + ".webp")).convert("RGB").resize((SIZE, SIZE), Image.LANCZOS)
    mask = Image.new("L", (SIZE, SIZE), 255)
    px = mask.load()
    for y in range(SIZE):
        for x in range(SIZE):
            d = min(x, y, SIZE - 1 - x, SIZE - 1 - y)
            if d < FADE:
                px[x, y] = round(255 * d / FADE)
    return Image.composite(im, Image.new("RGB", (SIZE, SIZE), STONE), mask)


# ---- a small SVG path reader: the commands the sigils use ---------------------------------------
TOKEN = re.compile(r"[A-Za-z]|-?(?:\d*\.\d+|\d+\.?)")


def cubic(p0, p1, p2, p3, n=24):
    for i in range(1, n + 1):
        t = i / n
        u = 1 - t
        yield tuple(u ** 3 * a + 3 * u * u * t * b + 3 * u * t * t * c + t ** 3 * d for a, b, c, d in zip(p0, p1, p2, p3))


def arc(p0, rx, ry, rot, large, sweep, p1, n=36):
    """SVG elliptical arc, endpoint form (SVG 1.1 appendix F.6)."""
    if p0 == p1 or rx == 0 or ry == 0:
        return [p1]
    phi = math.radians(rot)
    c, s = math.cos(phi), math.sin(phi)
    dx, dy = (p0[0] - p1[0]) / 2, (p0[1] - p1[1]) / 2
    x, y = c * dx + s * dy, -s * dx + c * dy
    rx, ry = abs(rx), abs(ry)
    grow = x * x / (rx * rx) + y * y / (ry * ry)
    if grow > 1:
        rx, ry = rx * math.sqrt(grow), ry * math.sqrt(grow)
    num = rx * rx * ry * ry - rx * rx * y * y - ry * ry * x * x
    k = math.sqrt(max(0, num / (rx * rx * y * y + ry * ry * x * x)))
    if large == sweep:
        k = -k
    cx, cy = k * rx * y / ry, -k * ry * x / rx
    mx = c * cx - s * cy + (p0[0] + p1[0]) / 2
    my = s * cx + c * cy + (p0[1] + p1[1]) / 2
    a0 = math.atan2((y - cy) / ry, (x - cx) / rx)
    a1 = math.atan2((-y - cy) / ry, (-x - cx) / rx)
    d = (a1 - a0) % (2 * math.pi)
    if not sweep:
        d -= 2 * math.pi
    out = []
    for i in range(1, n + 1):
        a = a0 + d * i / n
        out.append((mx + rx * math.cos(a) * c - ry * math.sin(a) * s, my + rx * math.cos(a) * s + ry * math.sin(a) * c))
    return out


def strokes(d):
    """Path data -> list of point lists."""
    tokens = TOKEN.findall(d)
    i, cmd, pos, start, last_c = 0, None, (0.0, 0.0), (0.0, 0.0), None
    lines, line = [], []

    def num():
        nonlocal i
        v = float(tokens[i])
        i += 1
        return v

    while i < len(tokens):
        if tokens[i].isalpha():
            cmd = tokens[i]
            i += 1
        rel, up = cmd.islower(), cmd.upper()
        bx, by = pos if rel else (0.0, 0.0)

        def point():
            x = num()
            return (x + bx, num() + by)

        control = None
        if up == "M":
            if len(line) > 1:
                lines.append(line)
            pos = start = point()
            line = [pos]
            cmd = "l" if rel else "L"
        elif up == "Z":
            line.append(start)
            lines.append(line)
            pos, line = start, [start]
        elif up == "L":
            pos = point()
            line.append(pos)
        elif up == "H":
            pos = (num() + bx, pos[1])
            line.append(pos)
        elif up == "V":
            pos = (pos[0], num() + by)
            line.append(pos)
        elif up in ("C", "S"):
            if up == "C":
                c1 = point()
            else:
                c1 = (2 * pos[0] - last_c[0], 2 * pos[1] - last_c[1]) if last_c else pos
            c2, end = point(), point()
            line.extend(cubic(pos, c1, c2, end))
            pos, control = end, c2
        elif up == "A":
            rx, ry, rot, large, sweep = num(), num(), num(), num(), num()
            end = point()
            line.extend(arc(pos, rx, ry, rot, int(large), int(sweep), end))
            pos = end
        else:
            raise SystemExit("sigil path: command %r is not supported" % cmd)
        last_c = control
    if len(line) > 1:
        lines.append(line)
    return lines


def sigil(svg):
    """One 64 px white-on-transparent sigil, drawn large and scaled down."""
    root = ET.fromstring(svg)
    scale = CELL * SUPER / 24.0
    width = float(root.get("stroke-width", "1.6")) * scale
    mask = Image.new("L", (CELL * SUPER, CELL * SUPER), 0)
    draw = ImageDraw.Draw(mask)

    def stroke(points):
        pts = [(x * scale, y * scale) for x, y in points]
        draw.line(pts, fill=255, width=round(width))
        r = width / 2
        for x, y in pts:                       # round caps and joins
            draw.ellipse((x - r, y - r, x + r, y + r), fill=255)

    for el in root:
        tag = el.tag.split("}")[-1]
        if tag == "path":
            for line in strokes(el.get("d")):
                stroke(line)
        elif tag == "circle":
            cx, cy, r = (float(el.get(k)) for k in ("cx", "cy", "r"))
            stroke([(cx + r * math.cos(a * math.pi / 36), cy + r * math.sin(a * math.pi / 36)) for a in range(73)])
        else:
            raise SystemExit("sigil: element %r is not supported" % tag)
    out = Image.new("RGBA", (CELL, CELL), (255, 255, 255, 0))
    out.putalpha(mask.resize((CELL, CELL), Image.LANCZOS))
    return out


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    atlas = Image.new("RGBA", (512, 256), (255, 255, 255, 0))
    for s in specs_css.read():
        tga_rle.save(painting(s["key"]), OUT / (s["key"] + ".tga"))
        atlas.paste(sigil(s["sigil"]), (s["cell"] % 8 * CELL, s["cell"] // 8 * CELL))
    atlas.save(ADDON_ART / "sources" / "codex" / "codex_sigils.png")
    print("27 paintings and the sigil atlas written")


if __name__ == "__main__":
    main()
