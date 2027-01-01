import Toybox.Lang;

// Letters made of lines, for the words on the hands: fr945 can't rotate text, but it can draw a line at any angle.
// No drawing here, only coordinates.
module HandText {

    // Each pair of digits is a point: x, then y from the top (0) to the baseline (6). "/" lifts the pen.
    const CHARS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789БГДЖЗИЛПУФЦЧШЩЪЫЬЭЮЯЄ-.,!?";
    const LINES = [
        "062046/1434", "0333424130000636454433", "4130100105163645", "00063645413000", "40000646/0333", // ABCDE
        "400006/0333", "41301001051636454323", "0006/4046/0343", "0006", "4045361605", // FGHIJ
        "0006/4003/0346", "000646", "060023335056", "06004640", "103041453616050110", // KLMNO
        "06003041423303", "103041453616050110/2446", "06003041423303/2346", "413010010213334445361605", // PQRS
        "0040/2026", "000516364540", "002640", "0016325660", "0046/4006", "002340/2326", "00400646", // TUVWXYZ
        "103041453616050110", "011016", "01103041420646", "01103041423313334445361605", "36300444", // 01234
        "4000023243453606", "30100105163645443303", "004016", "103041423313020110/1304051636454433", // 5678
        "43130201103041453616", // 9
        "4000063645443303", "400006", "07065657/16204046", "3036/0066/6006", "01103041423313334445361605", // БГДЖЗ
        "00064046", "0615204046", "06004046", "0024/4016", "3036/115162645515040211", // ИЛПУФ
        "00064640/465657", "00021343/4046", "00066660/3036", "00066660/3036/667677", "0010163645443313", // ЦЧШЩЪ
        "00061625241303/4046", "00063645443303", "0110304145361605/1343", // ЫЬЭ
        "0006/0323/305061655636252130", "46401001021343/2306", "4130100105163645/0333", // ЮЯЄ
        "1333", "0506", "0607", "0004/0506", "01103041422324/2526"
    ];

    // Letters that look like another one, and the number of the mark to add
    const LOOKS = "АВЕКМНОРСТХІẞĄĆĘŁŃÓŚŹŻÄÖÜЁЇЙҐ";
    const BASES = "ABEKMHOPCTXIBACELNOSZZAOUEIИГ";
    const MARKS = "00000000000004145111132222267";
    const MARK_LINES = ["", "2130", "1011/3031", "2021", "3637", "0432", "102130", "4142"]; // all but 4 and 5 go 2 up

    const GAP = 1.8;  // between letters, in points
    const SPACE = 2.5;

    // As large as the room allows. A word too long even for the smallest size is cut.
    // Traces the letters once or twice, not once per size: 19 letters of the user's own could trip the watchdog.
    function fit(text, room) {
        var lines = word(text, 1.0, 1000);
        var half = 0; // the word is around its own middle
        for (var i = 0; i < lines.size(); i++) {
            var l = lines[i];
            half = (l[0] > half) ? l[0] : half;
            half = (l[2] > half) ? l[2] : half;
        }
        for (var scale = 1.5; scale > 1.15; scale -= 0.1) {
            if (half * 2 * scale <= room) {
                for (var i = 0; i < lines.size(); i++) {
                    var l = lines[i];
                    lines[i] = [l[0] * scale, l[1] * scale, l[2] * scale, l[3] * scale];
                }
                return lines;
            }
        }
        return (half * 2 <= room) ? lines : word(text, 1.0, room);
    }

    // The word as [x1, y1, x2, y2] lines around its own middle, as many letters as fit into `room` pixels.
    function word(text, scale, room) {
        var chars = text.toCharArray();
        var lines = [];
        var x = 0;
        var end = 0;
        for (var i = 0; i < chars.size(); i++) {
            if (chars[i] == ' ') {
                x += SPACE;
                continue;
            }
            var letter = upper(chars[i]).toString();
            var mark = 0;
            var look = LOOKS.find(letter);
            if (look != null) {
                mark = MARKS.toCharArray()[look].toNumber() - 48;
                letter = BASES.substring(look, look + 1);
            }
            var at = CHARS.find(letter);
            if (at == null) {
                continue;
            }
            var width = trace(LINES[at], x, 0, null);
            if ((x + width) * scale > room) {
                break;
            }
            trace(LINES[at], x, 0, lines);
            if (mark > 0) {
                trace(MARK_LINES[mark], x, (mark == 4 || mark == 5) ? 0 : -2, lines);
            }
            end = x + width;
            x = end + GAP;
        }
        for (var i = 0; i < lines.size(); i++) {
            var l = lines[i];
            lines[i] = [(l[0] - end / 2.0) * scale, (l[1] - 3) * scale, (l[2] - end / 2.0) * scale, (l[3] - 3) * scale];
        }
        return lines;
    }

    // Adds the lines of one letter to `lines` (null: only measures) and returns its width.
    function trace(points, x, y, lines) {
        var chars = points.toCharArray();
        var width = 0;
        var px = -1;
        var py = 0;
        for (var i = 0; i < chars.size(); i++) {
            if (chars[i] == '/') {
                px = -1;
                continue;
            }
            var qx = chars[i].toNumber() - 48;
            i++;
            var qy = chars[i].toNumber() - 48;
            if (qx > width) {
                width = qx;
            }
            if (px >= 0 && lines != null) {
                lines.add([x + px, y + py, x + qx, y + qy]);
            }
            px = qx;
            py = qy;
        }
        return width;
    }

    // String.toUpper() is only sure to know a-z
    function upper(c) {
        var code = c.toNumber();
        if ((code >= 0x61 && code <= 0x7A) || (code >= 0xE0 && code <= 0xFE) || (code >= 0x430 && code <= 0x44F)) {
            return (code - 32).toChar();
        }
        if (code >= 0x450 && code <= 0x45F) {
            return (code - 80).toChar();
        }
        if (code == 0xDF) { // sharp s
            return (0x1E9E).toChar();
        }
        // pairs: small is odd up to 0x137 and in 0x14A..0x177 and for the Ukrainian G, even in between
        var small = (code >= 0x139 && code <= 0x148) || (code >= 0x179 && code <= 0x17E) ? 0 : 1;
        if (((code >= 0x100 && code <= 0x17E) || code == 0x491) && code % 2 == small) {
            return (code - 1).toChar();
        }
        return c;
    }
}
