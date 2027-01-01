"""The COMPASS face without the SDK: its Monkey C runs through scripts/mc_run.js (needs Node.js)."""
import re
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import preview_compass as pc  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")

SUN, MON, TUE, FRI, SAT = 1, 2, 3, 6, 7
LANGS = ("eng", "rus", "pol", "deu")


def texts(calls):
    return [c[4] for c in calls if c[0] == "drawText" and c[3] != "Icons"]


def lit_icons(calls):
    color, lit = None, []
    for c in calls:
        if c[0] == "setColor":
            color = c[1]
        elif c[0] == "drawText" and c[3] == "Icons" and color != 0x555555:
            lit.append(c[4])
    return lit


def view(time, day=MON, is24=True, lang="eng", **props):
    h, m = map(int, time.split(":"))
    return pc.run(lang, views=[{"hour": h, "min": m, "day": day, "is24": is24, "props": props}])["views"][0]


@pytest.mark.parametrize("text, want", [
    ("09:30-13:00", [570, 780]), ("9-13", [540, 780]), (" 9.30 – 13 ", [570, 780]), ("0930-1300", [570, 780]),
    ("22:00-07:00", [1320, 420]), ("20:00-24:00", [1200, 1440]), ("9:00 13:00", [540, 780]),
    ("", None), ("9", None), ("9:00-", None), ("25:00-26:00", None), ("9:75-10:00", None), ("9:00-9:00", None),
    ("lunch", None), ("9:-10", None), ("9-10-11", None), ("09:30:00-10:00", None), ("24:00-07:00", None),
    ("-9-10", None), ("123456-7", None),
])
def test_parse_hours(text, want):
    assert pc.run(parse=[text])["parse"] == [want]


def test_find_window():
    plan = [[0, 2, 540, 720, ""], [4, 2, 1320, 420, ""], [1, 3, 600, 660, ""], [3, 3 + SUN, 900, 960, ""]]
    cases = {
        (MON, 539): None, (MON, 540): [0, 0, 180], (MON, 719): [0, 179, 180], (MON, 720): None,
        (SAT, 600): [2, 0, 60], (SUN, 900): [3, 0, 60], (SAT, 900): None,
        # past midnight the window belongs to the day it started
        (MON, 1439): [1, 119, 540], (TUE, 0): [1, 120, 540], (TUE, 419): [1, 539, 540], (TUE, 420): None,
        (FRI, 1320): [1, 0, 540], (SAT, 60): [1, 180, 540], (SAT, 1330): None, (SUN, 60): None, (MON, 60): None,
    }
    got = pc.run(find=[[plan, day, now] for day, now in cases])["find"]
    assert dict(zip(cases, got)) == cases


def test_first_window_wins():
    plan = [[1, 1, 720, 780, ""], [0, 1, 540, 1020, ""]]
    assert pc.run(find=[[plan, MON, 730]])["find"] == [[0, 10, 60]]


def test_hint_modes():
    assert texts(view("10:10")) == ["10:10", "FOCUS"]
    assert texts(view("10:10", Hint=1)) == []
    assert texts(view("09:04", Hint=1)) == ["09:04", "FOCUS"]
    assert texts(view("09:05", Hint=1)) == []
    assert texts(view("11:50", Hint=1)) == ["11:50", "WRAP UP"]
    assert texts(view("11:49")) == ["11:49", "FOCUS"]
    assert texts(view("11:55", WrapUp=0)) == ["11:55", "FOCUS"]
    assert texts(view("11:55", Hint=2)) == []


def test_own_goal_and_12h():
    assert texts(view("13:00", is24=False, Goal3="Написати звіт!")) == ["1:00", "Написати зві"]


def test_outside_windows_only_the_time():
    calls = view("08:15")
    assert texts(calls) == [] and lit_icons(calls) == [] and not [c for c in calls if c[0] == "drawArc"]


def test_unreadable_hours_are_reported():
    assert texts(view("08:15", Hours2="noon")) == ["08:15", "CHECK HOURS 2"]
    assert texts(view("10:10", Hours2="noon")) == ["10:10", "FOCUS"]  # a running window comes first


def test_broken_properties_do_not_crash():
    calls = view("10:10", Hint=None, WrapUp="x", Days1=99, Hours2=None, Kind3=-1, Goal3=None)
    assert texts(calls) == ["10:10", "CHECK HOURS 2"]


def test_icons():
    assert [lit_icons(view(t)) for t in ("10:10", "12:10", "19:00", "21:30", "03:00")] == [[c] for c in "ABCDE"]


def test_arc_shrinks():
    views = pc.run(views=[{"hour": 9 + m // 60, "min": m % 60, "day": MON} for m in range(180)])["views"]
    left = [next((90 - c[6] for c in v if c[0] == "drawArc"), 360) for v in views]
    assert left[0] == 360 and left[-1] == 2 and left == sorted(left, reverse=True)


@pytest.mark.parametrize("lang", LANGS)
def test_built_in_hints_fit(lang):
    glyphs = pc.FONTS["Label"][0]
    for sid, text in pc.strings(lang).items():
        if re.fullmatch(r"Hint(Focus|Break|Family|Reading|Rest|Wrap|Check)", sid):
            text += " 8" if sid == "HintCheck" else ""
            assert set(text) <= set(glyphs), sid
            assert sum(glyphs[c]["xadvance"] for c in text) <= 130, sid


def test_hands_rarely_cover_the_hint():
    """Half a day, minute by minute: how much of the hint is under the hands."""
    props = {"Days1": 1, "Hours1": "00:00-24:00", "WrapUp": 0}
    views = pc.run(views=[{"hour": h, "min": m, "day": MON, "props": props}
                          for h in range(12) for m in range(60)])["views"]
    covered = []
    for calls in views:
        cut = max(i for i, c in enumerate(calls) if c[0] == "drawText") + 1
        boxes = [c for c in calls if c[0] == "drawText" and c[3] != "Icons"]
        pixels = lambda part: pc.render([["setColor", 0, 0], ["clear"], *part])
        hint = pixels([["setColor", 0xFFFFFF, 0], *boxes]).getchannel("R").point(lambda v: 255 if v else 0)
        hands = pixels(calls[cut:]).getchannel("R").point(lambda v: 255 if v else 0)
        total = hint.histogram()[255]
        both = pc.ImageChops.multiply(hint, hands).histogram()[255]
        covered.append(both / total)
    assert max(covered) < 0.25
    assert sum(c > 0.05 for c in covered) / len(covered) < 0.1
