"""Render the site's tab, home-screen and app icons from addon/art/logo.svg.

    py -3.12 addon/art/export_site_icons.py   (needs resvg_py and pillow)

The tab and manifest icons keep the round shape with a transparent outside;
the apple-touch icon gets an opaque square, because iOS paints transparency black.
"""
import io
import os

import resvg_py
from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SVG = os.path.join(HERE, "logo.svg")
ASSETS = os.path.normpath(os.path.join(HERE, "..", "..", "assets"))
BACKGROUND = (15, 14, 13, 255)


def render(size):
    png = resvg_py.svg_to_bytes(svg_path=SVG, width=size * 4, height=size * 4)
    return Image.open(io.BytesIO(bytes(png))).convert("RGBA").resize((size, size), Image.LANCZOS)


for name, size in (("favicon.png", 64), ("icon-192.png", 192), ("icon-512.png", 512)):
    render(size).save(os.path.join(ASSETS, name), optimize=True)

touch = Image.new("RGBA", (180, 180), BACKGROUND)
touch.alpha_composite(render(172), (4, 4))
touch.convert("RGB").save(os.path.join(ASSETS, "icon-180.png"), optimize=True)
print("site icons written")
