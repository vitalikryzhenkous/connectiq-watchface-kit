import Toybox.Graphics;
import Toybox.Lang;

// Maps the 240x240 design grid to the real screen.
// Under 360px (MIP watches) the design is drawn 1:1 and centered. From 360px up (AMOLED) it fills
// the screen; resources-round-<size>/ holds fonts of the matching size (scripts/gen_screen_fonts.py).
module Px {

    const DESIGN = 240;

    var size = 240;  // width of the design in screen pixels
    var left = 0;
    var top = 0;

    function init(w as Number, h as Number) as Void {
        size = (w < 360) ? DESIGN : w;
        left = (w - size) / 2;
        top = (h - size) / 2;
    }

    // length in screen pixels, rounded
    function len(v as Number) as Number {
        return (v * size * 2 + DESIGN) / (DESIGN * 2);
    }

    function x(v as Number) as Number {
        return left + len(v);
    }

    function y(v as Number) as Number {
        return top + len(v);
    }

    // screen x back to the design grid
    function gridX(px as Number) as Number {
        return ((px - left) * DESIGN * 2 + size) / (size * 2);
    }

    // Edges are rounded, not sizes: rectangles that touch on the grid touch on the screen.
    function rect(dc, gx as Number, gy as Number, w as Number, h as Number) as Void {
        var x0 = x(gx);
        var y0 = y(gy);
        dc.fillRectangle(x0, y0, x(gx + w) - x0, y(gy + h) - y0);
    }

    // rectangle outline, t grid pixels thick
    function frame(dc, gx as Number, gy as Number, w as Number, h as Number, t as Number) as Void {
        if (size == DESIGN) {
            dc.setPenWidth(t);
            dc.drawRectangle(x(gx), y(gy), w, h);
            dc.setPenWidth(1);
            return;
        }
        rect(dc, gx, gy, w, t);
        rect(dc, gx, gy + h - t, w, t);
        rect(dc, gx, gy, t, h);
        rect(dc, gx + w - t, gy, t, h);
    }

    function hline(dc, x1 as Number, x2 as Number, gy as Number) as Void {
        dc.setPenWidth(len(1));
        dc.drawLine(x(x1), y(gy), x(x2), y(gy));
        dc.setPenWidth(1);
    }

    function circle(dc, gx as Number, gy as Number, r as Number) as Void {
        dc.fillCircle(x(gx), y(gy), len(r));
    }
}
