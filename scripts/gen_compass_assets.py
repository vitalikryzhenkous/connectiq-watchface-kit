#!/usr/bin/env python3
"""Fonts and launcher icon of the COMPASS face.

  python3 scripts/gen_compass_assets.py --ttf Inter-Bold.otf --hours-ttf Inter-ExtraBold.otf [--face faces/compass]

The numbers are heavier than the rest: they carry the colors of the plan.
"""
import argparse
import os

from PIL import Image, ImageDraw

from gen_font import make_font

LABEL = "".join(chr(c) for c in [*range(0x20, 0x7F), *range(0xA1, 0x180), *range(0x400, 0x460), 0x490, 0x491,
                                 0x2013, 0x2014, 0x2019, 0x2026])
COLORS = [(255, 85, 0), (255, 255, 0), (0, 255, 85), (85, 255, 255)]  # as in CompassView.mc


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
    ap.add_argument("--hours-ttf", required=True, help="Inter ExtraBold")
    ap.add_argument("--face", default="faces/compass")
    a = ap.parse_args()
    fonts = os.path.join(a.face, "resources", "fonts")
    make_font("label", a.ttf, 14, LABEL, fonts)
    make_font("clock", a.ttf, 18, "0123456789: hminчмин", fonts)
    make_font("hours", a.hours_ttf, 21, "0123456789", fonts)
    launcher(os.path.join(a.face, "resources", "drawables", "launcher_icon.png"))
