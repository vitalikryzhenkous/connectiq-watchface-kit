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

    // Kinds of time. Rest takes the place of the sun: day and night share the right side.
    const KINDS = 5;
    const REST = 4;
    const ICONS = ["A", "B", "C", "D", "E"];
    const COLORS = [0xFF5555, 0xFFAA00, 0x55FFAA, 0x55AAFF, 0xAAAAFF];

    const HAND = 0xFFFFFF;
    const TICK = 0xAAAAAA;
    const IDLE = 0x555555;

    const HINT_ALWAYS = 0;
    const HINT_START = 1;
    const HINT_NEVER = 2;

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
    private var _wrapText = "";
    private var _checkText = "";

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
            var inner = (i % 5 == 0 && i % 15 != 0) ? 95 : 107; // short at 12, 3, 6, 9: icons there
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
        _hint = readNumber("Hint", HINT_ALWAYS, HINT_NEVER);
        _wrap = readNumber("WrapUp", 10, 60);

        _windows = [];
        _badWindow = 0;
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

    function onUpdate(dc) {
        var tr = Graphics.COLOR_TRANSPARENT;
        var clock = System.getClockTime();
        var now = clock.hour * 60 + clock.min;
        var day = Gregorian.info(Time.now(), Time.FORMAT_SHORT).day_of_week;
        var run = Schedule.find(_windows, day, now);

        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_BLACK);
        dc.clear();
        if (dc has :setAntiAlias) {
            dc.setAntiAlias(true);
        }

        var kind = -1;
        var color = HAND;
        var label = null;
        var labelColor = TICK;
        if (run != null) {
            var w = _windows[run[0]];
            var left = run[2] - run[1];
            kind = w[Schedule.KIND];
            color = COLORS[kind];
            labelColor = color;
            drawArc(dc, color, left * 360.0 / run[2]);
            if (_hint != HINT_NEVER) {
                if (left <= _wrap && _wrap < run[2]) {
                    label = _wrapText;
                } else if (_hint == HINT_ALWAYS || run[1] < START_MIN) {
                    label = w[Schedule.LABEL];
                }
            }
        } else if (_badWindow > 0) {
            label = _checkText + " " + _badWindow;
        }

        for (var i = 0; i < 60; i++) {
            var t = _ticks[i];
            var hour = (i % 5 == 0);
            dc.setPenWidth(hour && i % 15 != 0 ? 3 : 1);
            dc.setColor(hour ? HAND : TICK, tr);
            dc.drawLine(t[0], t[1], t[2], t[3]);
        }

        drawIcon(dc, 0, kind, _cx, _cy - 86);
        drawIcon(dc, (kind == REST) ? REST : 1, kind, _cx + 86, _cy);
        drawIcon(dc, 2, kind, _cx, _cy + 86);
        drawIcon(dc, 3, kind, _cx - 86, _cy);

        var hourAngle = (now % 720) * Math.PI / 360;
        var minAngle = clock.min * Math.PI / 30;
        if (label != null) {
            drawHint(dc, hm(clock, System.getDeviceSettings().is24Hour), label, labelColor, hourAngle, minAngle);
        }
        drawHand(dc, hourAngle, 60, 4.5);
        drawHand(dc, minAngle, 72, 2.5);
        dc.setColor(color, tr);
        dc.fillCircle(_cx, _cy, 8);
    }

    // What is left of the window, from 12 o'clock clockwise. It shrinks back to 12.
    private function drawArc(dc, color, sweep) {
        dc.setColor(IDLE, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(1);
        dc.drawCircle(_cx, _cy, 116);
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.setPenWidth(5);
        if (sweep >= 359.5) {
            dc.drawCircle(_cx, _cy, 116); // equal angles are not a reliable full circle
        } else {
            dc.drawArc(_cx, _cy, 116, Graphics.ARC_CLOCKWISE, 90, 90 - (sweep < 1 ? 1 : sweep));
        }
    }

    private function drawIcon(dc, icon, kind, x, y) {
        dc.setColor(icon == kind ? COLORS[icon] : IDLE, Graphics.COLOR_TRANSPARENT);
        dc.drawText(x, y - 16, _fIcons, ICONS[icon], Graphics.TEXT_JUSTIFY_CENTER);
    }

    // An arrow with a black edge, so the hands stay apart when they overlap.
    private function drawHand(dc, angle, length, half) {
        dc.setColor(Graphics.COLOR_BLACK, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon(arrow(angle, length + 3, half + 1.5));
        dc.setColor(HAND, Graphics.COLOR_TRANSPARENT);
        dc.fillPolygon(arrow(angle, length, half));
    }

    private function arrow(angle, length, half) {
        var neck = length - 12;
        var wing = half + 3.5;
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

    // Digital time and the goal: above or below the center, wherever the hands cover less of it.
    // At 23:30 both are crossed, then it moves to the side of the hand.
    private function drawHint(dc, time, label, color, hourAngle, minAngle) {
        var half = dc.getTextWidthInPixels(label, _fLabel) / 2.0;
        var timeHalf = dc.getTextWidthInPixels(time, _fClock) / 2.0;
        half = (half > timeHalf ? half : timeHalf) + 3;
        var aside = (half + 4 > 42) ? 42 : half + 4; // further out it runs into the hour marks
        var spots = [[0, -38], [0, 38], [-aside, -38], [aside, -38], [-aside, 38], [aside, 38]];
        var best = 0;
        var least = 1000;
        for (var i = 0; i < spots.size(); i++) {
            var x = spots[i][0];
            var y = spots[i][1];
            var hits = covered(hourAngle, 60, x, y, half) * 2 + covered(minAngle, 72, x, y, half) + (i < 2 ? 0 : 1);
            if (hits < least) {
                least = hits;
                best = i;
            }
        }
        var left = _cx + spots[best][0];
        var top = _cy + spots[best][1];
        dc.setColor(HAND, Graphics.COLOR_TRANSPARENT);
        dc.drawText(left, top - 20, _fClock, time, Graphics.TEXT_JUSTIFY_CENTER);
        dc.setColor(color, Graphics.COLOR_TRANSPARENT);
        dc.drawText(left, top, _fLabel, label, Graphics.TEXT_JUSTIFY_CENTER);
    }

    // How many points of a hand fall on a hint with its middle at x, y from the center.
    private function covered(angle, length, x, y, half) {
        var hits = 0;
        for (var r = 18; r <= length; r += 3) {
            var dx = r * Math.sin(angle) - x;
            var dy = -r * Math.cos(angle) - y;
            if (dx > -half && dx < half && dy > -19 && dy < 19) {
                hits++;
            }
        }
        return hits;
    }

    private function hm(clock, is24) {
        var h = clock.hour;
        if (!is24) {
            h = h % 12;
            if (h == 0) { h = 12; }
            return "" + h + ":" + clock.min.format("%02d");
        }
        return h.format("%02d") + ":" + clock.min.format("%02d");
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
