"""Checks on the N3on Terminal sources that need no SDK: weather coverage, fonts, phrases."""
import re
from pathlib import Path

import pytest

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
