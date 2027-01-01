import Toybox.Application;
import Toybox.Graphics;
import Toybox.Lang;
import Toybox.Math;
import Toybox.System;
import Toybox.Time;
import Toybox.Time.Gregorian;
import Toybox.WatchUi;

class CompassView extends WatchUi.WatchFace {

    const WINDOWS = 8;      // windows in the phone settings
    const GOAL_CHARS = 12;
    const START_MIN = 5;    // "only at the start": how long the hint stays

    const KINDS = 5;
    const ICONS = ["A", "B", "C", "D", "E"];
    const COLORS = [0xFF5555, 0xFFAA00, 0x55FFAA, 0x55AAFF, 0xAAAAFF]; // now
    const LATER = [0xAA0000, 0xAA5500, 0x00AA55, 0x0055AA, 0x5555AA];  // planned
    const SHADE = [0x550000, 0x555500, 0x005500, 0x000055, 0x550055];  // sector behind the hands

    const HAND = 0xFFFFFF;
    const TICK = 0xAAAAAA;
    const IDLE = 0x555555;

    const HINT_ALWAYS = 0;
    const HINT_START = 1;
    const HINT_NEVER = 2;

    // How the dial shows what is left of the window
    const LEFT_PLAN = 0;    // the end is marked on the plan along the edge
    const LEFT_ARC = 1;     // last hour: an arc from the minute hand to the minute when it ends
    const LEFT_SECTOR = 2;  // last hour: the same as a sector of the dial, under the hands

    // Words on the hands: hour hand, minute hand. The last choice in the settings is the user's own.
    const WORDS = [["", ""], ["MEMENTO", "MORI"], ["MEMENTO", "VIVERE"], ["CARPE", "DIEM"], ["AMOR", "FATI"],
                   ["FESTINA", "LENTE"], ["CHOOSE", "WISELY"]];
    const OWN_WORDS = 7;

    const HUB = 8;
    const RING = 116;
    const SECTOR = 77;     // inside the hour symbols
    const HOURS = 90;       // from the center to the middle of the hour symbols
    const HOUR_HAND = 74;
    const MIN_HAND = 102;
    const TIP = 12;

    private var _fLabel = null;
    private var _fClock = null;
    private var _fIcons = null;
    private var _cx = 120;
    private var _cy = 120;
    private var _ticks = [];

    private var _windows = [];
    private var _badWindow = 0; // first window with hours that can't be read
    private var _hint = 0;
    private var _wrap = 10;
    private var _left = 0;
    private var _wrapText = "";
    private var _checkText = "";
    private var _untilText = "";
    private var _hText = "";
    private var _minText = "";
    private var _hourWord = [];
    private var _minWord = [];
    private var _steps = [];    // the plan on the dial, made once a minute
    private var _stepsAt = -1;

    private var _asleep = false;
    private var _slow = false;      // no time for seconds while asleep
    private var _tick = null;       // the countdown: [x, y, width, height, second of the day when it ends]
    private var _sector = null;     // [start minute, minutes, color]
    private var _hands = [0, 0];
    private var _handsCross = false;

    function initialize() {
        WatchFace.initialize();
        loadSettings();
    }

    function onLayout(dc) {
        _fLabel = WatchUi.loadResource(Rez.Fonts.Label);
        _fClock = WatchUi.loadResource(Rez.Fonts.Clock);
        _fIcons = WatchUi.loadResource(Rez.Fonts.Icons);
        _cx = dc.getWidth() / 2;
        _cy = dc.getHeight() / 2;
        _ticks = [];
        for (var i = 0; i < 60; i++) {
            var a = i * Math.PI / 30;
            var inner = (i % 5 == 0) ? 104 : 108;
            _ticks.add([_cx + inner * Math.sin(a), _cy - inner * Math.cos(a),
                        _cx + 111 * Math.sin(a), _cy - 111 * Math.cos(a)]);
        }
    }

    function loadSettings() {
        var names = [
            WatchUi.loadResource(Rez.Strings.HintFocus),
            WatchUi.loadResource(Rez.Strings.HintBreak),
            WatchUi.loadResource(Rez.Strings.HintFamily),
            WatchUi.loadResource(Rez.Strings.HintReading),
            WatchUi.loadResource(Rez.Strings.HintRest)
        ];
        _wrapText = WatchUi.loadResource(Rez.Strings.HintWrap);
        _checkText = WatchUi.loadResource(Rez.Strings.HintCheck);
        _untilText = WatchUi.loadResource(Rez.Strings.HintUntil);
        _hText = WatchUi.loadResource(Rez.Strings.HintHours);
        _minText = WatchUi.loadResource(Rez.Strings.HintMinutes);
        _hint = readNumber("Hint", HINT_ALWAYS, HINT_NEVER);
        _wrap = readNumber("WrapUp", 10, 60);
        _left = readNumber("TimeLeft", LEFT_PLAN, LEFT_SECTOR);

        var words = readNumber("Words", 0, OWN_WORDS);
        var pair = (words == OWN_WORDS) ? [readText("HourWord"), readText("MinuteWord")] : WORDS[words];
        _hourWord = HandText.fit(pair[0], HOUR_HAND - TIP - HUB - 7);
        _minWord = HandText.fit(pair[1], MIN_HAND - TIP - HUB - 7);

        _windows = [];
        _badWindow = 0;
        _stepsAt = -1;
        for (var i = 1; i <= WINDOWS; i++) {
            var days = readNumber("Days" + i, Schedule.OFF, 10);
            if (days == Schedule.OFF) {
                continue;
            }
            var hours = Schedule.parseHours(readText("Hours" + i));
            if (hours == null) {
                if (_badWindow == 0) {
                    _badWindow = i;
                }
                continue;
            }
            var kind = readNumber("Kind" + i, 0, KINDS - 1);
            var goal = readText("Goal" + i);
            if (goal.length() > GOAL_CHARS) {
                goal = goal.substring(0, GOAL_CHARS);
            }
            _windows.add([kind, days, hours[0], hours[1], (goal.length() > 0) ? goal : names[kind]]);
        }
    }

    function onEnterSleep() {
        _asleep = true;
        WatchUi.requestUpdate();
    }

    function onExitSleep() {
        _asleep = false;
    }

    function stopSeconds() {
        _slow = true;
        _tick = null;
    }

    function onUpdate(dc) {
        var clock = System.getClockTime();
        var is24 = System.getDeviceSettings().is24Hour;
        var now = clock.hour * 60 + clock.min;
        var day = Gregorian.info(Time.now(), Time.FORMAT_SHORT).day_of_week;
        var run = Schedule.find(_windows, day, now);
        var stamp = day * Schedule.DAY + now;
        if (stamp != _stepsAt) {
            _steps = Schedule.ahead(_windows, day, now);
            _stepsAt = stamp;
        }

        if (dc has :clearClip) {
            dc.clearClip();
        }
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        if (dc has :setAntiAlias) {
            dc.setAntiAlias(true);
        }

        var current = (run == null) ? -1 : run[0];
        var left = (run == null) ? 0 : run[2] - run[1];
        var color = (run == null) ? HAND : COLORS[_windows[current][Schedule.KIND]];
        var lastHour = run != null && left <= 60;
        _hands = [(now % 720) * Math.PI / 360, clock.min * Math.PI / 30];

        _sector = null;
        if (lastHour && _left == LEFT_SECTOR) {
            _sector = [clock.min, left, SHADE[_windows[current][Schedule.KIND]]];
            drawSector(dc);
        }
        for (var i = 0; i < 60; i++) {
            var t = _ticks[i];
            dc.setPenWidth(i % 5 == 0 ? 3 : 1);
            dc.setColor(i % 5 == 0 ? HAND : TICK, Graphics.COLOR_TRANSPARENT);
            dc.drawLine(t[0], t[1], t[2], t[3]);
        }
        dc.setColor(IDLE, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(1);
        dc.drawCircle(_cx, _cy, RING);
        if (lastHour && _left == LEFT_ARC) {
            drawMinutes(dc, clock.min, left, color);
        } else {
            drawPlan(dc, now, current);
        }

        var lines = hint(run, now, is24);
        var box = place(dc, lines);
        drawHours(dc, clock.hour, is24, current, box);
        _tick = null;
        drawHint(dc, lines, box, (now + left) * 60);
        if (_tick != null) {
            drawSeconds(dc, clock);
        }
        drawHands(dc);
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(_cx, _cy, HUB + 2);
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.fillCircle(_cx, _cy, HUB);
    }

    // Once a second while the watch sleeps: only the countdown, or the watch stops calling this
    function onPartialUpdate(dc) {
        if (_tick == null) {
            return;
        }
        dc.setClip(_tick[0], _tick[1], _tick[2], _tick[3]);
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        if (_sector != null) {
            drawSector(dc);
        }
        drawSeconds(dc, System.getClockTime());
        if (_handsCross) {
            drawHands(dc);
        }
        dc.clearClip();
    }

    private function drawSeconds(dc, clock) {
        var left = _tick[4] - (clock.hour * 60 + clock.min) * 60 - clock.sec;
        if (left < 0) {
            left = 0;
        }
        var sec = left % 60;
        dc.setColor(HAND, Graphics.COLOR_TRANSPARENT);
        dc.drawText(_tick[0] + _tick[2] / 2, _tick[1], _fClock, ((left - sec) / 60) + ":" + sec.format("%02d"),
                    Graphics.TEXT_JUSTIFY_CENTER);
    }

    private function drawHands(dc) {
        // one above the other the words can't be read, and slim hands show both
        var words = Math.cos(_hands[0] - _hands[1]) < 0.9;
        drawHand(dc, _hands[0], HOUR_HAND, 6.5, 4.5, words ? _hourWord : []);
        drawHand(dc, _hands[1], MIN_HAND, 5.5, 2.5, words ? _minWord : []);
    }

    // From the minute hand to the minute when the window ends: the hand closes it
    private function drawSector(dc) {
        var pts = [[_cx, _cy]];
        for (var m = 0; m <= _sector[1]; m++) {
            var a = (_sector[0] + m) * Math.PI / 30;
            pts.add([_cx + SECTOR * Math.sin(a), _cy - SECTOR * Math.cos(a)]);
        }
        dc.setColor(_sector[2], Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon(pts); // 62 points at most, the limit is 64
    }

    private function drawMinutes(dc, from, left, color) {
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(7);
        if (left == 60) {
            dc.drawCircle(_cx, _cy, RING);
        } else {
            dc.drawArc(_cx, _cy, RING, Graphics.ARC_CLOCKWISE, degrees(from * 12), degrees((from + left) * 12));
        }
    }

    // The plan along the edge, on the same scale as the hour hand: it points at now, the window lasts
    // until the end of the bright arc.
    private function drawPlan(dc, now, current) {
        var tr = Graphics.COLOR_TRANSPARENT;
        var base = now - now % 60;
        var from = 0;
        for (var i = 1; i <= Schedule.STEPS; i++) {
            if (i < Schedule.STEPS && _steps[i] == _steps[from]) {
                continue;
            }
            var w = _steps[from];
            if (w >= 0) {
                var start = base + from * 5;
                var end = base + i * 5;
                var kind = _windows[w][Schedule.KIND];
                // the same window can come round again within 12 hours, only the first stretch is running
                var running = (w == current && start <= now);
                dc.setColor(running ? COLORS[kind] : LATER[kind], tr);
                dc.setPenWidth(running ? 7 : 4);
                start = (start < now) ? now : start;
                dc.drawArc(_cx, _cy, RING, Graphics.ARC_CLOCKWISE, degrees(start), degrees(end - 2));
            }
            from = i;
        }
    }

    // Minutes of the day -> where they are on the dial, in the degrees of drawArc (0 at 3 o'clock, up to 360)
    private function degrees(minutes) {
        return (450 - (minutes % 720) / 2.0 + 360).toNumber() % 360;
    }

    // At every hour the symbol of its plan, or its number when there is no plan.
    private function drawHours(dc, hour, is24, current, box) {
        var tr = Graphics.COLOR_TRANSPARENT;
        var running = true;
        for (var n = 0; n < 12; n++) {
            var h = (hour + n) % 24;
            var a = h * Math.PI / 6;
            var x = _cx + HOURS * Math.sin(a);
            var y = _cy - HOURS * Math.cos(a);
            var w = Schedule.atHour(_steps, n);
            running = running && w == current;
            if (box != null && x > box[0] - box[2] - 11 && x < box[0] + box[2] + 11
                    && y > box[1] - box[3] - 6 && y < box[1] + box[3] + 6) {
                continue;
            }
            if (w >= 0) {
                var kind = _windows[w][Schedule.KIND];
                dc.setColor(running ? COLORS[kind] : LATER[kind], tr);
                dc.drawText(x, y - 11, _fIcons, ICONS[kind], Graphics.TEXT_JUSTIFY_CENTER);
            } else {
                dc.setColor(TICK, tr);
                dc.drawText(x, y - 9, _fLabel, "" + hour12(h, is24), Graphics.TEXT_JUSTIFY_CENTER);
            }
        }
    }

    // A hand with its word cut out, or a slim one without words. The black edge keeps hands apart.
    private function drawHand(dc, angle, length, wide, slim, word) {
        var half = (word.size() > 0) ? wide : slim;
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon(arrow(angle, length + 3, half + 1.5));
        dc.setColor(HAND, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon(arrow(angle, length, half));

        var sin = Math.sin(angle);
        var cos = Math.cos(angle);
        var mid = (HUB + 2 + length - TIP) / 2.0;
        var x = _cx + mid * sin;
        var y = _cy - mid * cos;
        if (sin < -0.001) { // on the left half the word runs from the tip, so it's never upside down
            sin = -sin;
            cos = -cos;
        }
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(1);
        for (var i = 0; i < word.size(); i++) {
            var l = word[i];
            dc.drawLine(x + l[0] * sin + l[1] * cos, y - l[0] * cos + l[1] * sin,
                        x + l[2] * sin + l[3] * cos, y - l[2] * cos + l[3] * sin);
        }
    }

    private function arrow(angle, length, half) {
        var neck = length - TIP;
        var wing = half + 3;
        var shape = [[0, -half], [neck, -half], [neck, -wing], [length, 0], [neck, wing], [neck, half], [0, half]];
        var sin = Math.sin(angle);
        var cos = Math.cos(angle);
        var pts = [];
        for (var i = 0; i < shape.size(); i++) {
            var along = shape[i][0];
            var side = shape[i][1];
            pts.add([_cx + along * sin + side * cos, _cy - along * cos + side * sin]);
        }
        return pts;
    }

    // ---- the hint: what it is, how much is left, until when ----

    // Lines as [text, is it big, color], or null. Just before the end the amount is null: it counts down seconds.
    private function hint(run, now, is24) {
        if (run == null) {
            return (_badWindow > 0) ? [[_checkText + " " + _badWindow, false, TICK]] : null;
        }
        var w = _windows[run[0]];
        var left = run[2] - run[1];
        var color = COLORS[w[Schedule.KIND]];
        var goal = [w[Schedule.LABEL], false, color];
        var amount = [duration(left), true, HAND];
        if (_hint == HINT_NEVER) {
            return null;
        }
        if (left <= _wrap && _wrap < run[2]) {
            return [[_wrapText, false, HAND], goal, (_asleep && _slow) ? amount : [null, true, HAND]];
        }
        if (_hint == HINT_ALWAYS || run[1] < START_MIN) {
            var end = (now + left) % Schedule.DAY;
            var until = hour12((end - end % 60) / 60, is24) + ":" + (end % 60).format("%02d");
            return [goal, amount, [_untilText + " " + until, false, HAND]];
        }
        return null;
    }

    private function duration(minutes) {
        var m = minutes % 60;
        var h = (minutes - m) / 60;
        var text = (h > 0) ? h + " " + _hText : "";
        if (m > 0) {
            text = text + (h > 0 ? " " : "") + m + " " + _minText;
        }
        return text;
    }

    private function hour12(h, is24) {
        return is24 ? h : ((h + 11) % 12 + 1);
    }

    // The box of the hint as [x, y, half width, half height]: the spot where the hands cover least of it.
    private function place(dc, lines) {
        if (lines == null) {
            return null;
        }
        var half = 0;
        var tall = 0;
        for (var i = 0; i < lines.size(); i++) {
            var width = dc.getTextWidthInPixels(lines[i][0] == null ? "00:00" : lines[i][0], lines[i][1] ? _fClock : _fLabel) / 2.0;
            half = (width > half) ? width : half;
            tall += lines[i][1] ? 10 : 8;
        }
        half += 3;
        var aside = half + 8;
        var spots = [[0, -44], [0, 44], [aside, 0], [-aside, 0], [aside, -24], [aside, 24], [-aside, -24], [-aside, 24]];
        var best = null;
        var least = 1000;
        for (var i = 0; i < spots.size(); i++) {
            var x = spots[i][0];
            var y = spots[i][1];
            var hits = covered(_hands[0], HOUR_HAND, x, y, half, tall) + covered(_hands[1], MIN_HAND, x, y, half, tall)
                + (i < 2 ? 0 : 1);
            if (hits < least) {
                least = hits;
                best = [_cx + x, _cy + y, half, tall];
            }
        }
        return best;
    }

    // How many points of a hand fall on a box with its middle at x, y from the center.
    private function covered(angle, length, x, y, half, tall) {
        var hits = 0;
        for (var r = 12; r <= length; r += 3) {
            var dx = r * Math.sin(angle) - x;
            var dy = -r * Math.cos(angle) - y;
            if (dx > -half - 4 && dx < half + 4 && dy > -tall - 4 && dy < tall + 4) {
                hits++;
            }
        }
        return hits;
    }

    private function drawHint(dc, lines, box, end) {
        if (lines == null) {
            return;
        }
        var y = box[1] - box[3];
        for (var i = 0; i < lines.size(); i++) {
            if (lines[i][0] == null) {
                var half = dc.getTextWidthInPixels("00:00", _fClock) / 2 + 1;
                _tick = [box[0] - half, y, half * 2, 22, end];
                _handsCross = covered(_hands[0], HOUR_HAND, box[0] - _cx, y + 11 - _cy, half, 11) > 0
                    || covered(_hands[1], MIN_HAND, box[0] - _cx, y + 11 - _cy, half, 11) > 0;
                continue;
            }
            dc.setColor(lines[i][2], Graphics.COLOR_TRANSPARENT);
            dc.drawText(box[0], y, lines[i][1] ? _fClock : _fLabel, lines[i][0], Graphics.TEXT_JUSTIFY_CENTER);
            y += lines[i][1] ? 20 : 16;
        }
    }

    // ---- settings ----

    private function readProp(key) {
        try {
            return Application.Properties.getValue(key);
        } catch (e) {
            return null;
        }
    }

    private function readNumber(key, def, max) {
        var v = readProp(key);
        return (v instanceof Number && v >= 0 && v <= max) ? v : def;
    }

    private function readText(key) {
        var v = readProp(key);
        return (v instanceof String) ? v : "";
    }
}
