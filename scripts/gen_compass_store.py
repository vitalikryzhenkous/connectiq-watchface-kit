#!/usr/bin/env python3
"""Store pictures of the COMPASS face: screenshots, icon, cover and hero, drawn from its own code (needs Node.js).

  python3 scripts/gen_compass_store.py --ttf DejaVuSans-Bold.ttf
"""
import argparse

from PIL import Image, ImageDraw, ImageFont

from gen_compass_assets import COLORS, launcher
from preview_compass import FACE, run, render

STORE = FACE / "store"
BACK = (16, 18, 22)
GOAL = {"Goal1": "REPORT"}
SHOTS = [  # name, hour, minute, settings that differ from the defaults
    ("01-focus-goal", 10, 10, GOAL),
    ("02-wrap-up", 11, 52, GOAL),
    ("03-break", 12, 20, {}),
    ("04-family", 19, 40, {}),
    ("05-reading", 21, 5, {}),
    ("06-rest", 23, 30, {}),
    ("07-no-plan", 10, 10, {f"Days{i}": 0 for i in range(1, 9)}),
]


def watch(face, size, rim):
    """The face in a plain ring: no real watch, no brand."""
    big = Image.new("RGBA", (size * 2, size * 2), (0, 0, 0, 0))
    d = ImageDraw.Draw(big)
    d.ellipse([0, 0, size * 2 - 1, size * 2 - 1], fill=(44, 47, 54, 255))
    inner = (size - 2 * rim) * 2
    mask = Image.new("L", (inner, inner), 0)
    ImageDraw.Draw(mask).ellipse([0, 0, inner - 1, inner - 1], fill=255)
    big.paste(face.resize((960, 960), Image.NEAREST).resize((inner, inner), Image.LANCZOS), (rim * 2, rim * 2), mask)
    return big.resize((size, size), Image.LANCZOS)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--ttf", required=True, help="bold font for the hero text")
    ttf = ap.parse_args().ttf
    shots = STORE / "screenshots"
    shots.mkdir(parents=True, exist_ok=True)
    views = [{"hour": h, "min": m, "day": 2, "props": p} for _, h, m, p in SHOTS]
    faces = {s[0]: render(c) for s, c in zip(SHOTS, run(views=views)["views"])}
    for name, face in faces.items():
        face.save(shots / f"{name}-240.png")
        ring = watch(face, 520, 20)
        Image.alpha_composite(Image.new("RGBA", ring.size, BACK + (255,)), ring).convert("RGB").save(
            shots / f"{name}-round.png")

    launcher(STORE / "icon-500.png", 500)

    cover = Image.new("RGB", (500, 500), BACK)
    ring = watch(faces["01-focus-goal"], 460, 16)
    cover.paste(ring, (20, 20), ring)
    cover.save(STORE / "cover-500.png")

    hero = Image.new("RGB", (1440, 720), BACK)
    for name, size, x, y in (("05-reading", 250, 650, 430), ("01-focus-goal", 540, 850, 90)):
        ring = watch(faces[name], size, size // 27)
        hero.paste(ring, (x, y), ring)
    d = ImageDraw.Draw(hero)
    d.text((72, 120), "COMPASS", font=ImageFont.truetype(ttf, 112), fill=(255, 255, 255))
    small = ImageFont.truetype(ttf, 36)
    for i, text in enumerate(["Focus on hard tasks", "Breaks that end on time", "Time for family", "Time to read"]):
        y = 300 + i * 58
        d.ellipse([76, y + 12, 96, y + 32], fill=COLORS[i])
        d.text((118, y), text, font=small, fill=(255, 255, 255))
    d.text((72, 590), "Free · open source", font=ImageFont.truetype(ttf, 28), fill=(170, 170, 170))
    hero.save(STORE / "hero-1440x720.png")
    print(STORE)


if __name__ == "__main__":
    main()
