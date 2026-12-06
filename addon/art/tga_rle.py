"""Write the game's TGA textures as small as they can honestly be.

save(image, path, orientation): drops the alpha channel when it is fully opaque (32 -> 24 bit), then writes the file
run-length encoded (TGA type 10) when that is smaller than the plain type 2 file, otherwise plain. The game reads both.
Sizes stay powers of two: this never resizes.

All the art scripts write through here (slices_to_tga.py, make_spec_art.py, export_arrow3d.py), so the shipped sizes are
reproducible from addon/art/sources/. To re-encode files already in the addon (idempotent):

    python addon/art/tga_rle.py [folder]       # default: addon/RoadToForever/media
"""
import io
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT = os.path.join(HERE, "..", "RoadToForever", "media")


def _encode(im, orientation, rle):
    buf = io.BytesIO()
    kw = {"compression": "tga_rle"} if rle else {"compression": "raw"}
    im.save(buf, "TGA", orientation=orientation, **kw)
    return buf.getvalue()


def save(im, path, orientation=1):
    """Write `im` to `path` as the smallest valid TGA (see above). Returns the byte count."""
    if im.mode == "RGBA" and im.getchannel("A").getextrema() == (255, 255):
        im = im.convert("RGB")
    elif im.mode not in ("RGB", "RGBA"):
        im = im.convert("RGBA")
    plain = _encode(im, orientation, False)
    packed = _encode(im, orientation, True)
    data = packed if len(packed) < len(plain) else plain
    with open(path, "wb") as f:
        f.write(data)
    return len(data)


def header(path):
    """(image type, width, height, bits per pixel, descriptor) of a TGA file."""
    with open(path, "rb") as f:
        h = f.read(18)
    return h[2], h[12] | h[13] << 8, h[14] | h[15] << 8, h[16], h[17]


def recompress(folder):
    before = after = 0
    for d, _, files in os.walk(folder):
        for name in sorted(files):
            if not name.lower().endswith(".tga"):
                continue
            path = os.path.join(d, name)
            _, _, _, _, desc = header(path)
            im = Image.open(path)
            im.load()
            before += os.path.getsize(path)
            save(im, path, orientation=1 if desc & 0x20 else -1)
            after += os.path.getsize(path)
    return before, after


if __name__ == "__main__":
    b, a = recompress(sys.argv[1] if len(sys.argv) > 1 else DEFAULT)
    print("TGA files: %.2f MB -> %.2f MB" % (b / 1e6, a / 1e6))
