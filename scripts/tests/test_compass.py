"""The COMPASS face without the SDK: its Monkey C runs through scripts/mc_run.js (needs Node.js)."""
import math
import re
import shutil
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import mip_colors  # noqa: E402
import preview_compass as pc  # noqa: E402

pytestmark = pytest.mark.skipif(shutil.which("node") is None, reason="Node.js is not installed")

SUN, MON, TUE, FRI, SAT = 1, 2, 3, 6, 7
LANGS = ("eng", "rus", "pol", "deu")


def texts(calls):
    return [c[4] for c in calls if c[0] == "drawText" and c[3] != "Hours"]


def colors():
    return [int(c, 16) for c in re.search(r"const COLORS = \[(.*)\]", (pc.FACE / "source/CompassView.mc").read_text())
            [1].split(", ")]


def hint(calls):
    return texts(calls)


def dial(calls):
    """Numbers around the dial: {hour 1-12: kind of time by its color, "-" for white}."""
    out, color = {}, None
    for c in calls:
        if c[0] == "setColor":
            color = c[1]
        elif c[0] == "drawText" and c[3] == "Hours":
            h = round(math.degrees(math.atan2(c[1] - 120, 120 - (c[2] + 13))) / 30) % 12 or 12
            assert c[4] == str(h)
            out[h] = "-" if color == 0xFFFFFF else "FBHRS"[colors().index(color)]
    return out


FREE = {f"Days{i}": 0 for i in range(1, 9)}


def view(time, day=MON, is24=True, lang="eng", state=None, **props):
    h, m = map(int, time.split(":"))
    return pc.run(lang, views=[{"hour": h, "min": m, "day": day, "is24": is24, "props": props, **(state or {})}]
                  )["views"][0]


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


def test_hint_says_what_how_long_and_until_when():
    assert hint(view("12:20")) == ["BREAK", "40 min", "until 13:00"]
    assert hint(view("10:10", Goal1="Report")) == ["Report", "1 h 50 min", "until 12:00"]
    assert hint(view("11:00")) == ["FOCUS", "1 h", "until 12:00"]
    assert hint(view("23:30")) == ["REST", "7 h 30 min", "until 7:00"]
    assert hint(view("11:52", Goal1="Report", state={"sec": 15})) == ["WRAP UP:", "Report", "7:45"]
    assert hint(view("12:20", lang="rus")) == ["ПЕРЕРЫВ", "40 мин", "до 13:00"]


def test_hint_modes():
    assert hint(view("10:10", Hint=1)) == []
    assert hint(view("09:04", Hint=1))[0] == "FOCUS"
    assert hint(view("09:05", Hint=1)) == []
    assert hint(view("11:50", Hint=1)) == ["WRAP UP:", "FOCUS", "10:00"]
    assert hint(view("11:49"))[1] == "11 min"
    assert hint(view("11:55", WrapUp=0)) == ["FOCUS", "5 min", "until 12:00"]
    assert hint(view("11:55", Hint=2)) == []


def test_own_goal_and_12h():
    calls = view("13:00", is24=False, Goal3="Написати звіт!")
    assert hint(calls) == ["Написати зві", "4 h", "until 5:00"]
    assert dial(calls)[1] == "F" and dial(calls)[5] == "-"


def test_outside_windows_only_the_plan():
    calls = view("08:15")
    assert hint(calls) == [] and not [c for c in calls if c[0] == "setPenWidth" and c[1] == 8]


def test_unreadable_hours_are_reported():
    assert hint(view("08:15", Hours2="noon")) == ["CHECK HOURS 2"]
    assert hint(view("10:10", Hours2="noon"))[0] == "FOCUS"  # a running window comes first


def test_broken_properties_do_not_crash():
    calls = view("10:10", Hint=None, WrapUp="x", Days1=99, Hours2=None, Kind3=-1, Goal3=None, Words=99, TimeLeft="",
                 HourWord=None)
    assert hint(calls) == ["CHECK HOURS 2"]


def row(calls):
    """Kinds of the hours 1 to 12: Focus, Break, Home, Reading, Sleep."""
    return "".join(dial(calls)[h] for h in range(1, 13))


def test_numbers_have_the_color_of_their_window():
    # focus runs, break 12-13, focus 13-17, family 18-21, reading 21-22
    assert row(view("10:10", Hint=2)) == "FFFF-HHHRFFB"
    assert row(view("17:30", Hint=2)) == "SSSS-HHHRSSS"
    assert row(view("23:30", Hint=2)) == "SSSSSS--FFSS"


def test_color_of_an_hour_with_two_windows():
    two = FREE | {"Days1": 1, "Hours1": "9:00-10:15", "Kind1": 0, "Days2": 1, "Hours2": "10:15-11:30", "Kind2": 1,
                  "Hint": 2}
    assert row(view("08:00", **two)) == "--------FBB-"  # the longer part of the hour, half an hour is enough
    assert row(view("10:05", **two)) == "---------FB-"  # the running window comes first
    assert row(view("10:20", **two)) == "---------BB-"
    two["Hours1"], two["Hours2"] = "9:00-9:30", "9:30-10:00"
    assert row(view("08:00", **two)) == "--------F---"  # equal parts: the first one


def test_without_windows_an_ordinary_watch():
    calls = view("10:10", **FREE)
    assert dial(calls) == {i: "-" for i in range(1, 13)}
    assert hint(calls) == [] and not [c for c in calls if c[0] == "drawArc"]
    assert not set(colors()) & {c[1] for c in calls if c[0] == "setColor"}


def test_plan_steps_into_tomorrow():
    only_monday = FREE | {"Days1": 3 + MON, "Hours1": "01:00-02:00", "Hint": 2}
    assert dial(view("20:00", day=SUN, **only_monday))[1] == "F"
    assert dial(view("20:00", day=MON, **only_monday))[1] == "-"
    only_monday["Hours1"] = "01:30-01:45"  # starts inside the hour
    assert dial(view("20:00", day=SUN, **only_monday))[1] == "F"


def test_thick_arc_runs_from_now_to_the_end():
    def arcs(calls):
        pen, out = None, []
        for c in calls:
            if c[0] == "setPenWidth":
                pen = c[1]
            elif c[0] == "drawArc" and pen == 8:
                out.append(c[5:7])
        return out
    assert arcs(view("10:00")) == [[150, 91]]  # 10 to 12
    for c in view("23:59") + view("12:59") + view("11:59"):
        assert c[0] != "drawArc" or (0 <= c[5] < 360 and 0 <= c[6] < 360 and c[5] != c[6])


def test_minute_marks_count_down():
    def lit(calls):
        pos, color, out = 0, None, set()
        for c in calls:
            if c[0] == "setColor":
                color = c[1]
            elif c[0] == "drawLine" and pos < 60:
                if color in colors():
                    out.add(pos)
                pos += 1
        return out
    assert lit(view("12:20")) == {0, *range(21, 60)}
    assert lit(view("11:53")) == {0, *range(54, 60)}  # one mark for every minute left
    assert len(lit(view("12:00"))) == 60 and lit(view("10:59")) == set()
    assert lit(view("12:20", TimeLeft=0)) == set()


def test_colors_hold_up_on_a_reflective_screen():
    assert len(colors()) == 5
    assert all(c >> s & 255 in (0, 85, 170, 255) for c in colors() for s in (0, 8, 16))
    assert min(map(mip_colors.contrast, colors())) >= 14  # almost half as bright as white
    assert mip_colors.closest(colors()) > 25
    assert min(mip_colors.closest(colors(), e) for e in ("deutan", "protan")) > 14
    assert mip_colors.contrast(0xFFFFFF) == pytest.approx(30) and mip_colors.look(0xFFFFFF) == (255, 255, 255)


def test_seconds_while_asleep_match_a_full_redraw():
    """onPartialUpdate() over the minute's picture gives the same picture as drawing everything."""
    views = []
    for h, m in ((11, 52), (16, 55), (12, 50), (20, 58), (6, 51)):
        for left in (0, 1):
            v = {"hour": h, "min": m, "day": MON, "props": {"TimeLeft": left}}
            views += [{**v, "asleep": True, "partial": 37}, {**v, "sec": 37}]
    got = pc.run(views=views)["views"]
    for i in range(0, len(got), 2):
        assert "partial" in [c[0] for c in got[i]]
        diff = pc.ImageChops.difference(pc.render(got[i]), pc.render(got[i + 1])).convert("L")
        assert sum(diff.histogram()[1:]) <= 12, views[i]


def test_without_the_power_for_seconds():
    assert hint(view("11:52", state={"asleep": True, "slow": True})) == ["WRAP UP:", "FOCUS", "8 min"]
    assert hint(view("11:52", state={"slow": True}))[2] == "8:00"  # awake there is always time


def test_words_on_hands():
    def word(text, room=1000, scale=1):
        return pc.run(word=[[text, scale, room]])["word"][0]
    for a, b in (("żółć", "ŻÓŁĆ"), ("їжа", "ЇЖА"), ("ґрунт", "ҐРУНТ"), ("ёж й", "ЁЖ Й"), ("ÄÖÜß", "äöüß")):
        assert word(a) == word(b) != [], a
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789АБВГДЕЁЖЗИЙКЛМНОПРСТУФХЦЧШЩЪЫЬЭЮЯІЇЄҐĄĆĘŁŃÓŚŹŻÄÖÜ-.,!?"
    shapes = pc.run(word=[[c, 1, 1000] for c in letters])["word"]
    assert all(shapes), [c for c, s in zip(letters, shapes) if not s]
    assert word("日本") == []
    xs = [x for l in word("ABCDEFGHIJKL", room=47) for x in (l[0], l[2])]
    assert max(xs) - min(xs) <= 47  # cut to the room


def test_no_words_slim_hands():
    black_lines = lambda calls: sum(c[0] == "drawLine" for c in calls) - 60
    assert black_lines(view("10:10", Words=0)) == 0
    assert black_lines(view("10:10", Words=1)) > 20
    assert black_lines(view("13:05", Words=1)) == 0  # the hands cover each other


@pytest.mark.parametrize("lang", LANGS)
def test_built_in_hints_fit(lang):
    glyphs = pc.FONTS["Label"][0]
    for sid, text in pc.strings(lang).items():
        if re.fullmatch(r"Hint(Focus|Break|Family|Reading|Rest|Wrap|Check|Until)", sid):
            text += {"HintCheck": " 8", "HintUntil": " 00:00"}.get(sid, "")
            assert set(text) <= set(glyphs), sid
            assert sum(glyphs[c]["xadvance"] for c in text) <= 130, sid
    assert set(pc.strings(lang)["HintHours"] + pc.strings(lang)["HintMinutes"]) <= set(pc.FONTS["Clock"][0])


def test_hands_rarely_cover_the_hint():
    """Half a day, minute by minute: how much of the hint is under the hands."""
    props = {"Days1": 1, "Hours1": "00:00-24:00", "WrapUp": 0}
    views = pc.run(views=[{"hour": h, "min": m, "day": MON, "props": props}
                          for h in range(12) for m in range(60)])["views"]
    covered = []
    for calls in views:
        cut = max(i for i, c in enumerate(calls) if c[0] == "drawText") + 1
        boxes = [c for c in calls if c[0] == "drawText" and c[3] != "Hours"]
        pixels = lambda part: pc.render([["setColor", 0, 0], ["clear"], *part])
        hint = pixels([["setColor", 0xFFFFFF, 0], *boxes]).getchannel("R").point(lambda v: 255 if v else 0)
        hands = pixels(calls[cut:]).getchannel("R").point(lambda v: 255 if v else 0)
        total = hint.histogram()[255]
        both = pc.ImageChops.multiply(hint, hands).histogram()[255]
        covered.append(both / total)
    assert max(covered) < 0.25
    assert sum(c > 0.05 for c in covered) / len(covered) < 0.1
