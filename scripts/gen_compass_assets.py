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

CELL_W, CELL_H, SS = 44, 32, 8  # symbol cell and supersampling
LABEL = "".join(chr(c) for c in [*range(0x20, 0x7F), *range(0xA1, 0x180), *range(0x400, 0x460), 0x490, 0x491,
                                 0x2013, 0x2014, 0x2019, 0x2026])
COLORS = [(255, 85, 85), (255, 170, 0), (85, 255, 170), (85, 170, 255)]


def symbol(name):
    """One symbol as a 1-bit mask, coordinates in screen pixels from the cell center."""
    img = Image.new("L", (CELL_W * SS, CELL_H * SS), 0)
    d = ImageDraw.Draw(img)

    def p(x, y):
        return ((x + CELL_W / 2) * SS, (y + CELL_H / 2) * SS)

    def line(pts, w=2.4):
        pts = [p(*q) for q in pts]
        d.line(pts, fill=255, width=round(w * SS), joint="curve")
        for x, y in pts:
            r = w * SS / 2
            d.ellipse([x - r, y - r, x + r, y + r], fill=255)

    def disc(x, y, r, fill):
        d.ellipse([*p(x - r, y - r), *p(x + r, y + r)], fill=fill)

    if name == "focus":
        line([(-20, 9), (-6, -10), (7, 9), (-20, 9)])
        line([(3, 1), (9, -6), (20, 9)])
    elif name == "break":
        disc(0, 0, 7.5, 255)
        disc(0, 0, 5, 0)
        for i in range(8):
            s, c = math.sin(i * math.pi / 4), math.cos(i * math.pi / 4)
            line([(10.5 * s, 10.5 * c), (14.5 * s, 14.5 * c)], 2)
    elif name == "family":
        line([(-13, 0), (0, -12), (13, 0)])
        line([(-10, -1), (-10, 12), (-3, 12), (-3, 4), (3, 4), (3, 12), (10, 12), (10, -1)], 2)
    elif name == "reading":
        for s in (-1, 1):
            curve = [(t / 10, (t / 10 - 7) ** 2 / 14) for t in range(0, 141, 10)]
            top = [(s * x, -9 + y - 0.5) for x, y in curve]
            bottom = [(s * x, 7 + y - 0.5) for x, y in curve]
            line([*top, *bottom[::-1], top[0]], 2)
    elif name == "rest":
        disc(-1, 0, 12, 255)
        disc(5, -4, 10.5, 0)
    small = img.resize((CELL_W, CELL_H), Image.BOX)
    return small.point(lambda v: 255 if v >= 120 else 0)


def symbols_font(out):
    names = ["focus", "break", "family", "reading", "rest"]
    atlas = Image.new("RGBA", (256, 64), (0, 0, 0, 0))
    lines = ['info face="icons" size=32 bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 '
             "padding=0,0,0,0 spacing=1,1",
             f"common lineHeight={CELL_H} base={CELL_H} scaleW=256 scaleH=64 pages=1 packed=0",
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
    make_font("clock", a.ttf, 18, "0123456789:", fonts)
    symbols_font(fonts)
    launcher(os.path.join(a.face, "resources", "drawables", "launcher_icon.png"))
