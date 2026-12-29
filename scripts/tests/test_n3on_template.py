"""Checks on the N3on Terminal sources that need no SDK: weather coverage, fonts, phrases."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest
from PIL import Image, ImageChops

FACE = Path(__file__).resolve().parents[2] / "templates" / "n3on-terminal"
PHRASES = (FACE / "source/Phrases.mc").read_text(encoding="utf-8")
WEATHER = (FACE / "source/WeatherIcon.mc").read_text(encoding="utf-8")

# every Toybox.Weather.CONDITION_* and the icon it must get
EXPECTED = {
    "SUN": "CLEAR MOSTLY_CLEAR PARTLY_CLEAR FAIR",
    "CLOUD": "PARTLY_CLOUDY MOSTLY_CLOUDY CLOUDY THIN_CLOUDS WINDY UNKNOWN",
    "RAIN": "RAIN LIGHT_RAIN HEAVY_RAIN SHOWERS LIGHT_SHOWERS HEAVY_SHOWERS SCATTERED_SHOWERS "
            "CHANCE_OF_SHOWERS DRIZZLE UNKNOWN_PRECIPITATION CLOUDY_CHANCE_OF_RAIN",
    "SNOW": "SNOW LIGHT_SNOW HEAVY_SNOW WINTRY_MIX RAIN_SNOW LIGHT_RAIN_SNOW HEAVY_RAIN_SNOW SLEET HAIL ICE "
            "FLURRIES ICE_SNOW FREEZING_RAIN CHANCE_OF_SNOW CHANCE_OF_RAIN_SNOW CLOUDY_CHANCE_OF_SNOW "
            "CLOUDY_CHANCE_OF_RAIN_SNOW",
    "STORM": "THUNDERSTORMS SCATTERED_THUNDERSTORMS CHANCE_OF_THUNDERSTORMS TORNADO HURRICANE TROPICAL_STORM SQUALL",
    "FOG": "FOG MIST HAZY HAZE SMOKE DUST SAND SANDSTORM VOLCANIC_ASH",
}


def glyphs(font):
    text = (FACE / f"resources/fonts/{font}.fnt").read_text()
    return {chr(int(i)) for i in re.findall(r"char id=(\d+)", text)}


def const(name):
    """Value of a (possibly concatenated) string constant in Phrases.mc."""
    body = re.search(rf"const {name} = (.*?);\n", PHRASES, re.S).group(1)
    return "".join(re.findall(r'"((?:[^"\\]|\\.)*)"', body)).replace('\\"', '"')


def is_kana(ch):
    c = ord(ch)
    return 0x3041 <= c <= 0x3096 or 0x30A1 <= c <= 0x30FA or c == 0x30FC


@pytest.mark.parametrize("kind", EXPECTED)
def test_weather_conditions(kind):
    body = WEATHER[WEATHER.index("function kindOf"):WEATHER.index("function label")]
    got = {k: set(re.findall(r"CONDITION_(\w+)", cond))
           for cond, k in re.findall(r"if \((.*?)\) \{\s*return (\w+);", body, re.S)}
    want = set(EXPECTED[kind].split())
    if kind == "CLOUD":  # the fallback: must not be claimed by another icon
        assert not want & set().union(*got.values())
    else:
        assert got[kind] == want


def test_builtin_phrases_are_drawable():
    small, ja = glyphs("term_small"), glyphs("term_ja")
    body = PHRASES[PHRASES.index("const TEXT"):PHRASES.index("// setting value")]
    texts = re.findall(r'"([^"]*)"', body)
    assert len(texts) > 60
    for t in texts:
        font = ja if any(map(is_kana, t)) else small
        assert set(t) <= font, t


def test_printable_tables_match_fonts():
    ascii_ = {chr(c) for c in range(32, 127)}
    small, ja = glyphs("term_small"), glyphs("term_ja")
    assert ascii_ <= small and ascii_ <= ja
    assert set(const("SMALL_EXTRA")) == small - ascii_
    assert {chr(c) for c in range(0x3000, 0x3100) if is_kana(chr(c))} <= ja


def test_fold_table():
    src, dst = const("FOLD_FROM"), const("FOLD_TO")
    assert len(src) == len(dst) == len(set(src))
    assert not set(src) & glyphs("term_small")
    assert all(32 <= ord(c) < 127 for c in dst)
    pairs = dict(zip(src, dst))
    assert (pairs["é"], pairs["Ř"], pairs["’"], pairs["”"], pairs["—"]) == ("e", "R", "'", '"', "-")


# ---- AMOLED sizes
KIT = FACE.parents[1]
DEVICES = json.loads((KIT / "mcp/devices.json").read_text())["devices"]
AMOLED_PX = sorted({DEVICES[p]["screen_px"] for p in re.findall(r'product id="(\w+)"', (FACE / "manifest.xml").read_text())
                    if DEVICES[p]["display"] == "AMOLED"})


@pytest.fixture(scope="module")
def preview():
    path = KIT / "scripts/preview_n3on.py"
    saved, sys.argv = sys.argv, [str(path), str(FACE), ""]
    try:
        spec = importlib.util.spec_from_file_location("_preview_n3on_test", path)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        sys.argv = saved
    return mod


def test_every_amoled_size_has_resources():
    folders = {int(d.name.split("x")[-1]) for d in FACE.glob("resources-round-*")}
    assert set(AMOLED_PX) == folders == {360, 390, 416, 454}


@pytest.mark.parametrize("px", AMOLED_PX)
def test_scaled_fonts_have_the_same_glyphs(px):
    res = FACE / f"resources-round-{px}x{px}"
    assert (res / "fonts/fonts.xml").read_text() == (FACE / "resources/fonts/fonts.xml").read_text()
    for font in ("term_small", "term_big", "term_ja", "term_aod"):
        ids = re.findall(r"char id=(\d+)", (res / f"fonts/{font}.fnt").read_text())
        assert {chr(int(i)) for i in ids} == glyphs(font), font


@pytest.mark.parametrize("px", AMOLED_PX)
def test_always_on_for_a_day(preview, px):
    """Garmin: under 10% of the pixels lit, none for more than 3 minutes. The brightest theme stands in for all."""
    disc = Image.new("L", (px, px), 0)
    preview.ImageDraw.Draw(disc).ellipse([0, 0, px - 1, px - 1], fill=255)
    area = disc.histogram()[255]
    before = None
    for minute in range(24 * 60):
        r, g, b = preview.always_on(preview.PALS[3], minute, "> wed 28.08.28", px).split()
        lit = ImageChops.lighter(ImageChops.lighter(r, g), b).point(lambda v: 255 if v else 0)
        assert px * px - lit.histogram()[0] < area * 0.1
        assert ImageChops.subtract(lit, disc).getbbox() is None, "outside the round screen"
        if before is not None:
            assert ImageChops.multiply(lit, before).getbbox() is None, f"pixel lit two minutes in a row at {minute}"
        before = lit
