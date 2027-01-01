#!/usr/bin/env python3
"""Preview of the COMPASS face: runs its Monkey C sources (scripts/mc_run.js, needs Node.js) and draws the result.

  python3 scripts/preview_compass.py --out /tmp/compass.png                      # a sheet of typical moments
  python3 scripts/preview_compass.py --out /tmp/a.png --time 17:20 --day 2 [--scale 2] [--lang rus]

--day is 1 (Sunday) to 7 (Saturday). Windows come from properties.xml.
Smoothing is a guess at what the watch does; colors are snapped to the 64-color palette.
"""
import argparse
import json
import math
import re
import subprocess
import xml.etree.ElementTree as ET
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw

ROOT = Path(__file__).resolve().parents[1]
FACE = ROOT / "faces" / "compass"
SIZE, SS = 240, 4
NAMED = {"COLOR_BLACK": 0x000000}


def load_font(name):
    text = (FACE / f"resources/fonts/{name.lower()}.fnt").read_text()
    glyphs = {}
    for line in text.splitlines():
        if line.startswith("char id="):
            g = {k: int(v) for k, v in re.findall(r"(\w+)=(-?\d+)", line)}
            glyphs[chr(g["id"])] = g
    atlas = Image.open(FACE / f"resources/fonts/{name.lower()}.png").getchannel("A")
    return glyphs, atlas


FONTS = {n: load_font(n) for n in ("Label", "Clock", "Hours", "Icons")}


def strings(lang="eng"):
    folder = "resources" if lang == "eng" else f"resources-{lang}"
    return {e.get("id"): e.text for e in ET.parse(FACE / folder / "strings/strings.xml").getroot()}


def properties():
    conv = {"number": int, "string": str}
    return {e.get("id"): conv[e.get("type")](e.text or "")
            for e in ET.parse(FACE / "resources/settings/properties.xml").getroot().iter("property")}


def run(lang="eng", **request):
    """request: views=[{hour, min, day, props, is24}], parse=[text], find=[[windows, day, now]]"""
    request.update(strings=strings(lang), props=properties(),
                   fonts={n: {c: g["xadvance"] for c, g in f[0].items()} for n, f in FONTS.items()})
    res = subprocess.run(["node", str(ROOT / "scripts/mc_run.js"), str(FACE)], input=json.dumps(request),
                         capture_output=True, text=True)
    if res.returncode:
        raise RuntimeError(res.stderr)
    return json.loads(res.stdout)


def render(calls):
    img = Image.new("RGB", (SIZE, SIZE))
    color, pen = (255, 255, 255), 1
    clip = everywhere = Image.new("L", img.size, 255)

    def put(mask):
        img.paste(Image.new("RGB", img.size, color), (0, 0), ImageChops.multiply(mask, clip))

    def shape(draw):
        mask = Image.new("L", (SIZE * SS, SIZE * SS), 0)
        draw(ImageDraw.Draw(mask))
        put(mask.resize(img.size, Image.BOX))

    def box(x, y, r):  # pixel centers
        return [(x + 0.5 - r) * SS, (y + 0.5 - r) * SS, (x + 0.5 + r) * SS, (y + 0.5 + r) * SS]

    for name, *a in calls:
        if name == "setColor":
            v = NAMED.get(a[0], a[0])
            color = (v >> 16, v >> 8 & 255, v & 255)
        elif name == "clear":
            put(everywhere)
        elif name == "setClip":
            clip = Image.new("L", img.size, 0)
            clip.paste(255, (round(a[0]), round(a[1]), round(a[0]) + round(a[2]), round(a[1]) + round(a[3])))
        elif name == "clearClip":
            clip = everywhere
        elif name == "setPenWidth":
            pen = a[0]
        elif name == "drawLine":
            shape(lambda d: d.line([(v + 0.5) * SS for v in a], fill=255, width=pen * SS))
        elif name == "fillCircle":
            shape(lambda d: d.ellipse(box(*a), fill=255))
        elif name == "drawCircle":
            shape(lambda d: d.ellipse(box(a[0], a[1], a[2] + pen / 2), outline=255, width=pen * SS))
        elif name == "drawArc":
            x, y, r, _, start, end = a  # clockwise, degrees counter-clockwise from 3 o'clock
            shape(lambda d: d.arc(box(x, y, r + pen / 2), -start, -end, fill=255, width=pen * SS))
        elif name == "fillPolygon":
            shape(lambda d: d.polygon([((x + 0.5) * SS, (y + 0.5) * SS) for x, y in a[0]], fill=255))
        elif name == "drawText":
            x, y, font, text, just = a
            glyphs, atlas = FONTS[font]
            if just == "TEXT_JUSTIFY_CENTER":
                x -= sum(glyphs[c]["xadvance"] for c in text if c in glyphs) / 2
            x = math.floor(x)
            for g in (glyphs[c] for c in text if c in glyphs):
                mask = atlas.crop((g["x"], g["y"], g["x"] + g["width"], g["y"] + g["height"]))
                if clip is everywhere:
                    img.paste(color, (x + g["xoffset"], int(y) + g["yoffset"]), mask)
                    x += g["xadvance"]
                    continue
                spot = Image.new("L", img.size, 0)
                spot.paste(mask, (x + g["xoffset"], int(y) + g["yoffset"]))
                put(spot)
                x += g["xadvance"]
    img = img.point(lambda v: round(v / 85) * 85)
    disc = Image.new("L", img.size, 0)
    ImageDraw.Draw(disc).ellipse([0, 0, SIZE - 1, SIZE - 1], fill=255)
    return ImageChops.multiply(img, Image.merge("RGB", [disc] * 3))


# hour, minute, day, settings that differ from the defaults
GOAL = {"Goal1": "REPORT"}
SHEET = [
    (10, 10, 2, GOAL), (11, 52, 2, GOAL), (12, 20, 2, {}), (19, 40, 2, {}),
    (21, 5, 2, {}), (23, 30, 2, {}), (8, 15, 2, {}), (16, 33, 2, {}),
]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", required=True)
    ap.add_argument("--time", help="HH:MM, one picture instead of the sheet")
    ap.add_argument("--day", type=int, default=2)
    ap.add_argument("--scale", type=int, default=1)
    ap.add_argument("--lang", default="eng", choices=["eng", "rus", "pol", "deu"])
    a = ap.parse_args()
    moments = SHEET
    if a.time:
        h, m = map(int, a.time.split(":"))
        moments = [(h, m, a.day, {})]
    views = [{"hour": h, "min": m, "day": d, "props": p} for h, m, d, p in moments]
    faces = [render(c) for c in run(a.lang, views=views)["views"]]
    if len(faces) == 1:
        sheet = faces[0]
    else:
        sheet = Image.new("RGB", (4 * 252 + 12, 2 * 252 + 12), (0x26, 0x2C, 0x2B))
        disc = Image.new("L", (SIZE, SIZE), 0)
        ImageDraw.Draw(disc).ellipse([0, 0, SIZE - 1, SIZE - 1], fill=255)
        for i, f in enumerate(faces):
            sheet.paste(f, (12 + i % 4 * 252, 12 + i // 4 * 252), disc)
    sheet.resize((sheet.width * a.scale, sheet.height * a.scale), Image.NEAREST).save(a.out)
    print(a.out)


if __name__ == "__main__":
    main()
