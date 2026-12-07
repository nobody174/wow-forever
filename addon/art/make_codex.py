"""Draw the Codex textures of the addon (review section 8.5) as PNG sources.

    python addon/art/make_codex.py [output dir]     default: addon/art/sources/codex
    python addon/art/slices_to_tga.py codex         PNG sources -> media/codex/*.tga and Images.lua

Everything is drawn here from the palette of section 8.2 with Pillow; no outside art. The noise is seeded, so the same
Pillow gives the same files. Sigils, spec paintings and the logo belong to later phases.
"""
import random
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter

SS = 4  # supersampling for smooth edges

ABYSS = "#07080B"
STONE900, STONE800, STONE700, STONE600 = "#0F0E0D", "#181614", "#23201C", "#302B25"
LEATHER800, LEATHER600 = "#2A1A12", "#4A2C1C"
BRONZE700, BRONZE500 = "#5C4527", "#8C6A3C"
GOLD400, GOLD300 = "#C9A45C", "#E8C77A"
PRIMARY = ("#6B4E2A", "#3E2C17")
DANGER = ("#6E2620", "#3C130F")


def rgb(h, a=255):
    return (int(h[1:3], 16), int(h[3:5], 16), int(h[5:7], 16), a)


def lift(h, n):
    return "#%02X%02X%02X" % tuple(max(0, min(255, c + n)) for c in rgb(h)[:3])


def blank(w, h):
    return Image.new("RGBA", (w, h), (0, 0, 0, 0))


def vgrad(w, h, top, bottom, a=255):
    col = Image.new("RGBA", (1, h))
    t, b = rgb(top, a), rgb(bottom, a)
    for y in range(h):
        k = y / max(h - 1, 1)
        col.putpixel((0, y), tuple(round(t[i] + (b[i] - t[i]) * k) for i in range(4)))
    return col.resize((w, h))


def noise(w, h, base, amp, seed, blur=0.7):
    """Low-contrast grain that tiles: the blur runs over a 3 x 3 repeat and the middle copy is cut out."""
    rnd = random.Random(seed)
    g = Image.new("L", (w, h))
    g.putdata([128 + rnd.randint(-amp * 3, amp * 3) for _ in range(w * h)])
    big = Image.new("L", (w * 3, h * 3))
    for i in range(3):
        for j in range(3):
            big.paste(g, (i * w, j * h))
    g = big.filter(ImageFilter.GaussianBlur(blur)).crop((w, h, 2 * w, 2 * h))
    bands = [g.point(lambda v, c=c: max(0, min(255, c + v - 128))) for c in rgb(base)[:3]]
    return Image.merge("RGBA", bands + [Image.new("L", (w, h), 255)])


def over(dst, layer):
    dst.alpha_composite(layer)
    return dst


def poly(w, h, points, colour):
    """An anti-aliased filled polygon."""
    big = blank(w * SS, h * SS)
    ImageDraw.Draw(big).polygon([(x * SS, y * SS) for x, y in points], fill=colour)
    return big.resize((w, h), Image.LANCZOS)


def diamond(w, h, cx, cy, r, colour):
    return poly(w, h, [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)], colour)


def frame_rect(im, box, width, colour):
    x0, y0, x1, y1 = box
    d = ImageDraw.Draw(im)
    for i in range(width):
        d.rectangle((x0 + i, y0 + i, x1 - 1 - i, y1 - 1 - i), outline=colour)


def stone():
    return noise(256, 256, STONE800, 5, 11)


def leather():
    im = noise(256, 64, LEATHER800, 7, 23, 0.9)
    shade = vgrad(256, 64, "#000000", "#000000", 0)
    for y in range(64):
        a = int(70 * (y / 63.0) ** 2)
        ImageDraw.Draw(shade).line((0, y, 255, y), fill=(0, 0, 0, a))
    return over(im, shade)


def frame_panel():
    """Nine-slice, drawn at 64 with 16 px corner cells (shown 16 wide): bronze line, faint gold line inside, a corner stud."""
    im = Image.new("RGBA", (64, 64), rgb(STONE700))
    frame_rect(im, (0, 0, 64, 64), 1, rgb(ABYSS))
    frame_rect(im, (1, 1, 63, 63), 1, rgb(BRONZE500))
    inner = blank(64, 64)
    frame_rect(inner, (4, 4, 60, 60), 1, rgb(GOLD400, 70))
    over(im, inner)
    for cx, cy in ((4.5, 4.5), (59.5, 4.5), (4.5, 59.5), (59.5, 59.5)):
        over(im, diamond(64, 64, cx, cy, 4.5, rgb(BRONZE500)))
        over(im, diamond(64, 64, cx, cy, 2.0, rgb(GOLD300)))
    return im


def frame_relic():
    """Nine-slice, drawn at 128 with 32 px corner cells: double line and larger corner ornaments."""
    im = Image.new("RGBA", (128, 128), rgb(STONE700))
    frame_rect(im, (0, 0, 128, 128), 2, rgb(ABYSS))
    frame_rect(im, (2, 2, 126, 126), 3, rgb(BRONZE500))
    frame_rect(im, (8, 8, 120, 120), 2, rgb(GOLD400))
    for cx, cy in ((9, 9), (119, 9), (9, 119), (119, 119)):
        over(im, diamond(128, 128, cx, cy, 9, rgb(BRONZE700)))
        over(im, diamond(128, 128, cx, cy, 6, rgb(GOLD300)))
        over(im, diamond(128, 128, cx, cy, 2.5, rgb(LEATHER600)))
    return im


def gem():
    im = diamond(32, 32, 16, 16, 15, rgb(BRONZE500))
    over(im, diamond(32, 32, 16, 16, 11, rgb(GOLD300)))
    return over(im, diamond(32, 32, 16, 16, 5, rgb(LEATHER600)))


def plate(top, bottom, edge):
    """A button, 128 x 32 with 16 px caps: 2 px border (it is shown about two thirds as tall), square corners."""
    im = vgrad(128, 32, top, bottom)
    frame_rect(im, (0, 0, 128, 32), 2, rgb(edge))
    light = blank(128, 32)
    ImageDraw.Draw(light).line((2, 2, 125, 2), fill=(255, 235, 190, 34))
    ImageDraw.Draw(light).line((2, 29, 125, 29), fill=(0, 0, 0, 90))
    return over(im, light)


def buttons():
    return {
        "codex_btn_primary": plate(PRIMARY[0], PRIMARY[1], GOLD400),
        "codex_btn_primary_hover": plate(lift(PRIMARY[0], 22), lift(PRIMARY[1], 16), GOLD300),
        "codex_btn_secondary": plate(STONE600, STONE800, BRONZE500),
        "codex_btn_secondary_hover": plate(lift(STONE600, 18), STONE700, GOLD300),
        "codex_btn_danger": plate(DANGER[0], DANGER[1], BRONZE500),
        "codex_btn_danger_hover": plate(lift(DANGER[0], 22), lift(DANGER[1], 14), GOLD300),
    }


def close(hover):
    """The close button: a square stone face, bronze rim (gold under the mouse) and a gold X."""
    im = vgrad(64, 64, lift(STONE600, 18) if hover else STONE600, STONE700 if hover else STONE800)
    frame_rect(im, (0, 0, 64, 64), 2, rgb(ABYSS))
    frame_rect(im, (2, 2, 62, 62), 4, rgb(GOLD300 if hover else BRONZE500))
    for bar in (((18, 24), (24, 18), (46, 40), (40, 46)), ((40, 18), (46, 24), (24, 46), (18, 40))):
        over(im, poly(64, 64, bar, rgb(GOLD300 if hover else GOLD400)))
    return im


def cog(hover):
    """The settings button: the close button's square with a gear on it."""
    import math
    im = vgrad(64, 64, lift(STONE600, 18) if hover else STONE600, STONE700 if hover else STONE800)
    frame_rect(im, (0, 0, 64, 64), 2, rgb(ABYSS))
    frame_rect(im, (2, 2, 62, 62), 4, rgb(GOLD300 if hover else BRONZE500))
    points = []
    for tooth in range(8):
        for angle, radius in ((-14, 15), (-9, 21), (9, 21), (14, 15)):
            a = math.radians(tooth * 45 + angle)
            points.append((32 + radius * math.cos(a), 32 + radius * math.sin(a)))
    over(im, poly(64, 64, points, rgb(GOLD300 if hover else GOLD400)))
    hole = [(32 + 6 * math.cos(math.radians(k * 30)), 32 + 6 * math.sin(math.radians(k * 30))) for k in range(12)]
    return over(im, poly(64, 64, hole, rgb(STONE800)))


def tab(on):
    """A book-edge tab, 128 x 32 with 16 px caps: clipped top corners; the chosen one is raised stone, open at the bottom."""
    shape = [(0, 32), (0, 7), (7, 0), (121, 0), (128, 7), (128, 32)]
    im = poly(128, 32, shape, rgb(BRONZE500 if on else BRONZE700, 255 if on else 150))
    inner = [(2, 32), (2, 8), (8, 2), (120, 2), (126, 8), (126, 32)]
    body = vgrad(128, 32, STONE600 if on else STONE900, STONE700 if on else STONE800, 255 if on else 170)
    mask = poly(128, 32, inner, (255, 255, 255, 255)).split()[3]
    if not on:
        inner_low = [(2, 30), (2, 8), (8, 2), (120, 2), (126, 8), (126, 30)]
        mask = poly(128, 32, inner_low, (255, 255, 255, 255)).split()[3]
    im.paste(body, (0, 0), mask)
    return im


def check(on):
    im = blank(32, 32)
    im.paste(vgrad(28, 28, ABYSS, STONE900), (2, 2))
    frame_rect(im, (2, 2, 30, 30), 2, rgb(GOLD400 if on else BRONZE500))
    if on:
        tick = [(7, 16), (11, 12), (14, 16), (23, 6), (27, 10), (14, 26)]
        over(im, poly(32, 32, tick, rgb(GOLD300)))
    return im


def text_input():
    im = vgrad(128, 32, ABYSS, STONE900)
    frame_rect(im, (0, 0, 128, 32), 2, rgb(BRONZE700))
    return im


def slot():
    """An icon frame: bronze rim with a dark line inside, empty middle. Tinted for states."""
    im = blank(64, 64)
    frame_rect(im, (0, 0, 64, 64), 1, rgb(ABYSS))
    frame_rect(im, (1, 1, 63, 63), 4, rgb(BRONZE500))
    frame_rect(im, (2, 2, 62, 62), 1, rgb(GOLD400))
    frame_rect(im, (5, 5, 59, 59), 2, rgb(ABYSS, 220))
    return im


def locked():
    """The icon of a macro whose spell is not learned yet: a dark stone tile with a small bronze padlock. Our own drawing."""
    n = 64
    big = Image.new("RGBA", (n * SS, n * SS), rgb(STONE800))
    d = ImageDraw.Draw(big)
    s = SS
    d.rectangle((0, 0, n * s - 1, n * s - 1), fill=rgb(STONE800))
    d.rectangle((0, 0, n * s - 1, n * s // 2), fill=rgb(STONE700, 140))
    # shackle: a thick arch above the body
    d.arc((20 * s, 10 * s, 44 * s, 36 * s), 180, 360, fill=rgb(BRONZE500), width=5 * s)
    d.rectangle((20 * s, 24 * s, 25 * s, 31 * s), fill=rgb(BRONZE500))
    d.rectangle((39 * s, 24 * s, 44 * s, 31 * s), fill=rgb(BRONZE500))
    # body with a keyhole
    d.rounded_rectangle((15 * s, 30 * s, 49 * s, 54 * s), radius=3 * s, fill=rgb(BRONZE500))
    d.rounded_rectangle((17 * s, 32 * s, 47 * s, 52 * s), radius=2 * s, outline=rgb(GOLD400), width=1 * s)
    d.ellipse((29 * s, 36 * s, 35 * s, 42 * s), fill=rgb(STONE900))
    d.polygon([(30 * s, 40 * s), (34 * s, 40 * s), (35 * s, 48 * s), (29 * s, 48 * s)], fill=rgb(STONE900))
    return big.resize((n, n), Image.LANCZOS)


def glow():
    """A soft white ring for additive highlights (tinted in game)."""
    mask = Image.new("L", (64, 64), 0)
    ImageDraw.Draw(mask).rectangle((9, 9, 54, 54), outline=255, width=5)
    mask = mask.filter(ImageFilter.GaussianBlur(4))
    mask = ImageChops.multiply(mask, Image.new("L", (64, 64), 255))
    im = Image.new("RGBA", (64, 64), (255, 255, 255, 0))
    im.putalpha(mask.point(lambda v: min(255, int(v * 1.6))))
    return im


def divider():
    im = blank(256, 16)
    d = ImageDraw.Draw(im)
    for x in range(256):
        a = int(255 * min(1.0, min(x, 255 - x) / 90.0))
        d.line((x, 7, x, 8), fill=rgb(BRONZE500, a))
    return im   # a plain line: an ornament in the middle sat under one tab and looked like a second "selected" mark


def tab_mark():
    return diamond(16, 16, 8, 8, 7.5, rgb(GOLD300))


def slider_track():
    im = blank(128, 16)
    im.paste(vgrad(128, 8, ABYSS, STONE900), (0, 4))
    frame_rect(im, (0, 4, 128, 12), 1, rgb(BRONZE700))
    return im


def slider_knob():
    im = diamond(32, 32, 16, 16, 12, rgb(ABYSS))
    over(im, diamond(32, 32, 16, 16, 10.5, rgb(GOLD400)))
    over(im, diamond(32, 32, 16, 16, 7, rgb(BRONZE500)))
    return over(im, diamond(32, 32, 16, 16, 3, rgb(GOLD300)))


def textures():
    out = {
        "codex_stone": stone(), "codex_leather": leather(), "codex_frame_panel": frame_panel(),
        "codex_frame_relic": frame_relic(), "codex_gem": gem(), "codex_tab_on": tab(True), "codex_tab_off": tab(False),
        "codex_tab_mark": tab_mark(), "codex_check_off": check(False), "codex_check_on": check(True),
        "codex_input": text_input(), "codex_slot": slot(), "codex_locked": locked(), "codex_glow": glow(), "codex_divider": divider(),
        "codex_slider_track": slider_track(), "codex_slider_knob": slider_knob(),
        "codex_close": close(False), "codex_close_hover": close(True),
        "codex_cog": cog(False), "codex_cog_hover": cog(True),
    }
    out.update(buttons())
    return out


def main(out):
    out.mkdir(parents=True, exist_ok=True)
    made = textures()
    for name, im in sorted(made.items()):
        im.save(out / (name + ".png"))
    print("codex: %d textures in %s" % (len(made), out.name))


if __name__ == "__main__":
    main(Path(sys.argv[1]) if len(sys.argv) > 1 else Path(__file__).resolve().parent / "sources" / "codex")
