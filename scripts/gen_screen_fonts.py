#!/usr/bin/env python3
"""Generate the per-screen fonts and launcher icons of the N3on Terminal face.

  python3 scripts/gen_screen_fonts.py templates/n3on-terminal [--ttf DejaVuSansMono-Bold.ttf]

Reads the 240px fonts in <face>/resources/fonts and writes, for every AMOLED size in SCREENS,
<face>/resources-round-<px>x<px>/ with the same glyphs at the matching size plus the launcher icon.
Also (re)writes term_aod, the outlined digits of the always-on screen, for 240px and every size.
The Connect IQ build picks the folder by screen size, so no monkey.jungle changes are needed.

term_small, term_big and term_aod are rendered from the TTF. term_ja is scaled from the 12px
pixel font already in the project, because its source TTF isn't bundled.
"""
import argparse
import os
import re
import sys

from PIL import Image, ImageFont

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gen_font import make_font  # noqa: E402
from gen_icon import draw_bot  # noqa: E402

DEFAULT_TTF = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
DESIGN = 240
# screen px -> launcher icon px (Connect IQ device reference)
SCREENS = {
    360: 60,  # fr265s
    390: 54,  # fr165, fr165m, fr57042mm
    416: 60,  # fr265
    454: 65,  # fr57047mm, fr965, fr970
}
AOD_CHARS = "0123456789:"
FONTS_XML = """<fonts>
    <font id="TermSmall" filename="term_small.fnt" antialias="false"/>
    <font id="TermBig" filename="term_big.fnt" antialias="false"/>
    <font id="TermAod" filename="term_aod.fnt" antialias="false"/>
    <font id="TermJa" filename="term_ja.fnt" antialias="false"/>
</fonts>
"""
DRAWABLES_XML = """<drawables>
    <bitmap id="LauncherIcon" filename="launcher_icon.png"/>
</drawables>
"""
CHAR_RE = re.compile(r"char id=(\d+) x=(\d+) y=(\d+) width=(\d+) height=(\d+) "
                     r"xoffset=(-?\d+) yoffset=(-?\d+) xadvance=(\d+)")


def read_font(path):
    with open(path, encoding="utf-8") as f:
        text = f.read()
    return text, [tuple(map(int, m)) for m in CHAR_RE.findall(text)]


def chars_of(path):
    return "".join(chr(c[0]) for c in read_font(path)[1])


def size_for_advance(ttf, advance):
    """Largest size whose monospace advance still rounds to `advance` pixels or less."""
    size = 1
    while round(ImageFont.truetype(ttf, size + 1).getlength("0")) <= advance:
        size += 1
    return size


def epx2(img):
    """Scale2x: doubles pixel art and smooths diagonal steps."""
    w, h = img.size
    src = img.load()
    out = Image.new("L", (w * 2, h * 2), 0)
    dst = out.load()

    def at(x, y):
        return src[x, y] if 0 <= x < w and 0 <= y < h else 0

    for y in range(h):
        for x in range(w):
            p, a, b, c, d = at(x, y), at(x, y - 1), at(x + 1, y), at(x - 1, y), at(x, y + 1)
            dst[2 * x, 2 * y] = a if c == a and c != d and a != b else p
            dst[2 * x + 1, 2 * y] = b if a == b and a != c and b != d else p
            dst[2 * x, 2 * y + 1] = c if d == c and d != b and c != a else p
            dst[2 * x + 1, 2 * y + 1] = d if b == d and b != a and d != c else p
    return out


def scale_font(src_fnt, name, out_dir, size, atlas_w=512):
    """Scale a bitmap font to `size`: Scale2x twice, then reduce with a 50% threshold."""
    text, glyphs = read_font(src_fnt)
    old, line_h, base = (int(re.search(k + r"=(\d+)", text).group(1)) for k in (r"\bsize", "lineHeight", "base"))
    atlas = Image.open(src_fnt[:-4] + ".png").split()[3]
    k = size / old
    cells = []
    for code, x, y, w, h, xo, yo, adv in glyphs:
        box = (round((max(adv, xo + w)) * k), round(line_h * k))
        cell = Image.new("L", (max(adv, xo + w), line_h), 0)
        cell.paste(atlas.crop((x, y, x + w, y + h)), (xo, yo))
        cell = epx2(epx2(cell)).resize(box, Image.BOX).point(lambda v: 255 if v >= 128 else 0)
        bb = cell.getbbox()
        cells.append((code, bb or (0, 0, 0, 0), cell.crop(bb) if bb else None, round(adv * k)))
    x = y = row = 0
    pos = []
    for _, bb, img, _ in cells:
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        if x + w + 1 > atlas_w:
            x, y, row = 0, y + row + 1, 0
        pos.append((x, y))
        x, row = x + w + 1, max(row, h)
    atlas_h = 1
    while atlas_h < y + row + 1:
        atlas_h *= 2
    out = Image.new("RGBA", (atlas_w, atlas_h), (0, 0, 0, 0))
    lines = [
        f'info face="{name}" size={size} bold=0 italic=0 charset="" unicode=1 '
        "stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=1,1",
        f"common lineHeight={round(line_h * k)} base={round(base * k)} scaleW={atlas_w} scaleH={atlas_h} "
        "pages=1 packed=0",
        f'page id=0 file="{name}.png"',
        f"chars count={len(cells)}",
    ]
    for (code, bb, img, adv), (px, py) in zip(cells, pos):
        w, h = bb[2] - bb[0], bb[3] - bb[1]
        if img:
            out.paste(Image.new("RGBA", (w, h), (255, 255, 255, 255)), (px, py), img)
        lines.append(f"char id={code} x={px} y={py} width={w} height={h} xoffset={bb[0]} yoffset={bb[1]} "
                     f"xadvance={adv} page=0 chnl=15")
    out.save(os.path.join(out_dir, name + ".png"))
    with open(os.path.join(out_dir, name + ".fnt"), "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")
    print(f"{name}: scaled {old} -> {size}px atlas={atlas_w}x{atlas_h} glyphs={len(cells)}")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("face", help="face directory, e.g. templates/n3on-terminal")
    ap.add_argument("--ttf", default=DEFAULT_TTF)
    a = ap.parse_args()
    base = os.path.join(a.face, "resources", "fonts")
    small, big = chars_of(f"{base}/term_small.fnt"), chars_of(f"{base}/term_big.fnt")
    write(f"{base}/fonts.xml", FONTS_XML)
    make_font("term_aod", a.ttf, 48, AOD_CHARS, base, outline=1)
    for px, icon in SCREENS.items():
        res = os.path.join(a.face, f"resources-round-{px}x{px}")
        fonts = os.path.join(res, "fonts")
        print(f"-- {px}px")
        write(f"{fonts}/fonts.xml", FONTS_XML)
        # line width stays the same share of the screen: 8 and 29 grid px per character
        make_font("term_small", a.ttf, size_for_advance(a.ttf, 8 * px / DESIGN), small, fonts)
        big_size = size_for_advance(a.ttf, 29 * px / DESIGN)
        make_font("term_big", a.ttf, big_size, big, fonts, atlas_w=512)
        make_font("term_aod", a.ttf, big_size, AOD_CHARS, fonts, atlas_w=512, outline=2)
        scale_font(f"{base}/term_ja.fnt", "term_ja", fonts, 12 * px // DESIGN)
        write(f"{res}/drawables/drawables.xml", DRAWABLES_XML)
        draw_bot(icon).save(f"{res}/drawables/launcher_icon.png")


if __name__ == "__main__":
    main()
