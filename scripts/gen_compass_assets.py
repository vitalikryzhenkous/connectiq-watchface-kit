#!/usr/bin/env python3
"""Fonts, symbols and launcher icon of the COMPASS face.

  python3 scripts/gen_compass_assets.py --ttf Inter_700Bold.ttf [--face faces/compass]

The five symbols are a font too (A-E): one color each, set from code, no bitmaps to recolor.
"""
import argparse
import math
import os

from PIL import Image, ImageDraw

from gen_font import make_font

CELL_W, CELL_H, SS = 24, 22, 8  # symbol cell and supersampling
LABEL = "".join(chr(c) for c in [*range(0x20, 0x7F), *range(0xA1, 0x180), *range(0x400, 0x460), 0x490, 0x491,
                                 0x2013, 0x2014, 0x2019, 0x2026])
COLORS = [(255, 85, 0), (255, 255, 0), (0, 255, 85), (85, 255, 255)]  # as in CompassView.mc


def symbol(name):
    """One symbol as a 1-bit mask, coordinates in screen pixels from the cell center."""
    img = Image.new("L", (CELL_W * SS, CELL_H * SS), 0)
    d = ImageDraw.Draw(img)

    def p(x, y):
        return ((x + CELL_W / 2) * SS, (y + CELL_H / 2) * SS)

    def line(pts, w=2.4, fill=255):
        pts = [p(*q) for q in pts]
        d.line(pts, fill=fill, width=round(w * SS), joint="curve")
        for x, y in pts:
            r = w * SS / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=fill)

    def disc(x, y, r, fill):
        d.ellipse([*p(x - r, y - r), *p(x + r, y + r)], fill=fill)

    if name == "focus":
        d.polygon([p(-11.5, 9), p(-2.5, -10), p(2.5, 0), p(5, -4), p(11.5, 9)], fill=255)
        line([(-9, 0), (-5, -1.5), (-2.5, 1), (0, -1.5), (3.5, 1)], 1.5, 0)  # the snow line
    elif name == "break":
        disc(0, 0, 4.5, 255)
        for i in range(8):
            s, c = math.sin(i * math.pi / 4), math.cos(i * math.pi / 4)
            line([(7.5 * s, 7.5 * c), (9.5 * s, 9.5 * c)], 2)
    elif name == "family":
        d.polygon([p(-10, 0), p(0, -9), p(10, 0)], fill=255)
        d.rectangle([*p(-7, 0), *p(7, 8)], fill=255)
        d.rectangle([*p(-2, 2.5), *p(2, 8)], fill=0)
    elif name == "reading":
        for s in (-1, 1):
            d.polygon([p(s * x, y) for x, y in ((0.8, -5), (4, -7.5), (10.3, -7.5), (10.3, 6), (4, 6), (0.8, 8.5))], fill=255)
            for y in (-3.5, 0, 3.5):
                line([(s * 4.5, y), (s * 8, y)], 1.3, 0)
    elif name == "rest":
        disc(-1, 0, 9, 255)
        disc(3.5, -3, 7.8, 0)
    small = img.resize((CELL_W, CELL_H), Image.BOX)
    return small.point(lambda v: 255 if v >= 120 else 0)


def symbols_font(out):
    names = ["focus", "break", "family", "reading", "rest"]
    atlas = Image.new("RGBA", (128, 32), (0, 0, 0, 0))
    lines = ['info face="icons" size=32 bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 '
             "padding=0,0,0,0 spacing=1,1",
             f"common lineHeight={CELL_H} base={CELL_H} scaleW=128 scaleH=32 pages=1 packed=0",
             'page id=0 file="icons.png"', f"chars count={len(names)}"]
    for i, name in enumerate(names):
        mask = symbol(name)
        x = i * (CELL_W + 1)
        atlas.paste(Image.new("RGBA", mask.size, (255, 255, 255, 255)), (x, 0), mask)
        lines.append(f"char id={65 + i} x={x} y=0 width={CELL_W} height={CELL_H} xoffset=0 yoffset=0 "
                     f"xadvance={CELL_W} page=0 chnl=15")
    atlas.save(os.path.join(out, "icons.png"))
    with open(os.path.join(out, "icons.fnt"), "w") as f:
        f.write("\n".join(lines) + "\n")


def launcher(path, size=40):
    big = Image.new("RGB", (size * 8, size * 8), (0, 0, 0))
    k = size / 40
    d = ImageDraw.Draw(big)
    for i, c in enumerate(COLORS):
        d.arc([12 * k, 12 * k, 308 * k, 308 * k], -90 + i * 90 + 6, i * 90 - 6, fill=c, width=round(28 * k))
    for tip, notch, color in ((56, 144, (255, 255, 255)), (264, 176, (85, 85, 85))):
        d.polygon([(x * k, y * k) for x, y in ((160, tip), (204, 160), (160, notch), (116, 160))], fill=color)
    small = big.resize((size, size), Image.BOX)
    if size == 40:  # on the watch: its 64 colors
        small = small.point(lambda v: round(v / 85) * 85)
    small.save(path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ttf", required=True, help="Inter Bold")
    ap.add_argument("--face", default="faces/compass")
    a = ap.parse_args()
    fonts = os.path.join(a.face, "resources", "fonts")
    make_font("label", a.ttf, 14, LABEL, fonts)
    make_font("clock", a.ttf, 18, "0123456789: hminчмин", fonts)
    make_font("hours", a.ttf, 20, "0123456789", fonts)
    symbols_font(fonts)
    launcher(os.path.join(a.face, "resources", "drawables", "launcher_icon.png"))
