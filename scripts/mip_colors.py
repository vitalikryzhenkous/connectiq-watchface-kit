#!/usr/bin/env python3
"""Which of the 64 colors hold up on a reflective MIP screen: an estimate, not a measurement of a watch.

  python3 scripts/mip_colors.py                       # the best sets of five, and the contrast of each color
  python3 scripts/mip_colors.py FF5500 55FFFF         # contrast of these colors and how far apart they are

A phone or the simulator shows light, a MIP screen reflects it, with much weaker colors. The model mixes the
primaries of a Japan Display reflective MIP panel, LPM013M126C (datasheet rev. 3, section 9.1.1: chromaticity,
contrast 30): https://www.espruino.com/datasheets/LPM013M126C.pdf
It is a similar panel, not the one in a Garmin, and it says nothing about the backlight.
"""
import itertools
import math
import sys

FLOOR = 1 / 30  # what black reflects, white is 1
SUN = 0.05      # light from the glass on top of it, a guess
WHITE = (0.326, 0.343)
RED, GREEN, BLUE = (0.510, 0.320), (0.312, 0.453), (0.170, 0.178)
TO_RGB = ((3.2406, -1.5372, -0.4986), (-0.9689, 1.8758, 0.0415), (0.0557, -0.2040, 1.0570))
# Machado et al. 2009, complete color blindness, linear RGB
EYES = {
    "normal": ((1, 0, 0), (0, 1, 0), (0, 0, 1)),
    "deutan": ((0.367322, 0.860646, -0.227968), (0.280085, 0.672501, 0.047413), (-0.011820, 0.042940, 0.968881)),
    "protan": ((0.152286, 1.052583, -0.204868), (0.114503, 0.786281, 0.099216), (-0.003882, -0.048116, 1.051998)),
}


def xyz(x, y):
    return (x / y, 1, (1 - x - y) / y)


def times(m, v):
    return tuple(sum(a * b for a, b in zip(row, v)) for row in m)


def solve(m, v):
    """Cramer's rule, 3x3."""
    def det(a):
        return sum(a[0][i] * (a[1][(i + 1) % 3] * a[2][(i + 2) % 3] - a[1][(i + 2) % 3] * a[2][(i + 1) % 3])
                   for i in range(3))
    return tuple(det([[v[r] if c == k else m[r][c] for c in range(3)] for r in range(3)]) / det(m) for k in range(3))


W = xyz(*WHITE)
D65 = solve(TO_RGB, (1, 1, 1))
PRIMARIES = tuple(zip(*(xyz(*p) for p in (RED, GREEN, BLUE))))
SHARE = solve(PRIMARIES, W)


def reflected(color):
    """XYZ of 0xRRGGBB, white is W. A MIP pixel makes its four levels with the area that is on."""
    parts = [(color >> s & 255) / 255 * k for s, k in zip((16, 8, 0), SHARE)]
    return tuple(a * (1 - FLOOR) + w * FLOOR for a, w in zip(times(PRIMARIES, parts), W))


def contrast(color, glare=0):
    """To black."""
    return (reflected(color)[1] + glare) / (FLOOR + glare)


def light(color):
    """Linear RGB with the white of the screen as white."""
    return tuple(max(0, v) for v in times(TO_RGB, [a / w * d for a, w, d in zip(reflected(color), W, D65)]))


def lab(rgb):
    f = [v ** (1 / 3) if v > 0.008856 else 7.787 * v + 16 / 116
         for v in (a / b for a, b in zip(solve(TO_RGB, rgb), D65))]
    return (116 * f[1] - 16, 500 * (f[0] - f[1]), 200 * (f[1] - f[2]))


def apart(a, b, eyes="normal"):
    """Distance in Lab, 2 is just visible side by side."""
    return math.dist(*(lab([max(0, v) for v in times(EYES[eyes], light(c))]) for c in (a, b)))


def closest(colors, eyes="normal"):
    return min(apart(a, b, eyes) for a, b in itertools.combinations(colors, 2))


def look(color, brightness=1.0, glare=0.0):
    """How the screen might look: 8-bit sRGB. Sun: glare=SUN. A dim room: brightness below 1."""
    out = []
    for v in light(color):
        v = min(1, (v + glare) / (1 + glare) * brightness)
        out.append(round(255 * (12.92 * v if v <= 0.0031308 else 1.055 * v ** (1 / 2.4) - 0.055)))
    return tuple(out)


def main():
    colors = [int(a, 16) for a in sys.argv[1:]]
    if not colors:
        every = [r << 16 | g << 8 | b for r, g, b in itertools.product((0, 85, 170, 255), repeat=3)]
        good = [c for c in every if contrast(c) >= 14 and math.hypot(*lab(light(c))[1:]) >= 20]
        pair = {p: min(apart(*p), 1.6 * min(apart(*p, "deutan"), apart(*p, "protan")))
                for p in itertools.combinations(good, 2)}
        sets = sorted(((min(pair[p] for p in itertools.combinations(s, 2)), s)
                       for s in itertools.combinations(good, 5)), reverse=True)
        for score, s in sets[:5]:
            print(f"{score:5.1f}  " + " ".join(f"{c:06X}" for c in s))
        colors = sorted(every, key=contrast, reverse=True)
    for c in colors:
        print(f"{c:06X}  contrast {contrast(c):4.1f}, in the sun {contrast(c, SUN):4.1f}")
    if sys.argv[2:]:
        print("closest pair: " + ", ".join(f"{e} {closest(colors, e):.0f}" for e in EYES))


if __name__ == "__main__":
    main()
