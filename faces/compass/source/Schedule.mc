import Toybox.Lang;

// The day plan: which window is running and how much of it is left. No drawing and no clock here,
// so scripts/tests/test_compass.py can run this file as it is.
module Schedule {

    const DAY = 1440; // minutes
    const STEPS = 144; // 12 hours, 5 minutes each

    // "Days" setting; 4..10 is a single day, 3 + day_of_week (1 = Sunday)
    const OFF = 0;
    const DAILY = 1;
    const WEEKDAYS = 2;
    const WEEKENDS = 3;

    // fields of a window
    const KIND = 0;
    const DAYS = 1;
    const START = 2;
    const END = 3;
    const LABEL = 4;

    // "09:30-13:00" -> [570, 780], or null if it can't be read. Typed on a phone, so it also takes
    // "9-13", "9.30 – 13", "0930-1300" and 24:00 as the end.
    function parseHours(text) {
        var chars = text.toCharArray();
        var hours = [];
        var mins = [];
        var digits = 0;
        var value = 0;
        var colon = false;    // the next number is minutes
        var bareHour = false; // the last number was an hour, minutes may follow
        for (var i = 0; i <= chars.size(); i++) {
            var c = (i < chars.size()) ? chars[i] : ' ';
            var code = c.toNumber();
            if (code >= 48 && code <= 57) {
                value = value * 10 + code - 48;
                digits++;
                if (digits > 4) {
                    return null;
                }
                continue;
            }
            if (digits > 0) {
                if (colon) {
                    mins[mins.size() - 1] = value;
                    colon = false;
                    bareHour = false;
                } else if (digits > 2) {
                    hours.add((value - value % 100) / 100);
                    mins.add(value % 100);
                    bareHour = false;
                } else {
                    hours.add(value);
                    mins.add(0);
                    bareHour = true;
                }
                digits = 0;
                value = 0;
            }
            if (c == ':' || c == '.') {
                if (colon || !bareHour) {
                    return null;
                }
                colon = true;
            } else if (c == '-' || c == '–' || c == '—') {
                if (colon || hours.size() != 1) {
                    return null;
                }
            } else if (c != ' ') {
                return null;
            }
        }
        if (colon || hours.size() != 2 || mins[0] > 59 || mins[1] > 59) {
            return null;
        }
        var start = hours[0] * 60 + mins[0];
        var end = hours[1] * 60 + mins[1];
        if (start >= DAY || end > DAY || start == end) {
            return null;
        }
        return [start, end];
    }

    function runsOn(days, dayOfWeek) {
        if (days == DAILY) {
            return true;
        }
        var weekend = (dayOfWeek == 1 || dayOfWeek == 7);
        if (days == WEEKDAYS) {
            return !weekend;
        }
        if (days == WEEKENDS) {
            return weekend;
        }
        return days == 3 + dayOfWeek;
    }

    // The running window as [index, minutes passed, length], or null. The first match wins.
    // A window that ends before it starts goes on past midnight and belongs to the day it started.
    function find(windows, dayOfWeek, now) {
        var yesterday = (dayOfWeek == 1) ? 7 : dayOfWeek - 1;
        for (var i = 0; i < windows.size(); i++) {
            var w = windows[i];
            var start = w[START];
            var length = w[END] - start;
            if (length <= 0) {
                length += DAY;
            }
            if (now >= start && now < start + length && runsOn(w[DAYS], dayOfWeek)) {
                return [i, now - start, length];
            }
            if (now + DAY < start + length && runsOn(w[DAYS], yesterday)) {
                return [i, now + DAY - start, length];
            }
        }
        return null;
    }

    // The dial shows the 12 hours that start with the current one: 144 steps of 5 minutes, each with the index
    // of its window or -1. The part of the current hour that has passed is -1 too.
    function ahead(windows, dayOfWeek, now) {
        var tomorrow = (dayOfWeek == 7) ? 1 : dayOfWeek + 1;
        var base = now - now % 60;
        var steps = [];
        for (var i = 0; i < STEPS; i++) {
            var t = base + i * 5;
            if (t + 5 <= now) {
                steps.add(-1);
                continue;
            }
            if (t < now) {
                t = now;
            }
            var run = (t < DAY) ? find(windows, dayOfWeek, t) : find(windows, tomorrow, t - DAY);
            steps.add(run == null ? -1 : run[0]);
        }
        return steps;
    }

    // The window that gives hour `n` from now its color, or -1 in a free hour: the one of the kind that takes
    // most of it, the earlier one if they are equal.
    function mostOf(windows, steps, n) {
        var counts = [0, 0, 0, 0, 0]; // one for each kind
        var best = -1;
        for (var i = n * 12 + 11; i >= n * 12; i--) { // backwards, so the earlier one wins
            var w = steps[i];
            if (w < 0) {
                continue;
            }
            var kind = windows[w][KIND];
            counts[kind]++;
            if (best < 0 || counts[kind] >= counts[windows[best][KIND]]) {
                best = w;
            }
        }
        return best;
    }

    function isFree(steps) {
        for (var i = 0; i < steps.size(); i++) {
            if (steps[i] >= 0) {
                return false;
            }
        }
        return true;
    }
}
