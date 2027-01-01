# COMPASS

An analog face for the Forerunner 945 that shows what this part of the day is for, how long it lasts and what comes next.

![Preview](preview.png)

| Symbol | Kind of time |
|---|---|
| Mountain | Focus: hard tasks |
| Sun | Break |
| House | Family and home |
| Book | Reading and learning |
| Moon | Rest and sleep |

- **The dial is the plan of the next 12 hours.** Each hour shows the symbol of its window, or its number when it's free.
  The running window is bright. When an hour has passed, its place shows the same hour half a day later. The arcs along
  the edge are the same plan, on the scale of the hour hand.
- **The hint** says what it is, how much is left and until when: `REPORT / 1 h 50 min / until 12:00`. Near the end it is
  `WRAP UP: / REPORT / 7:45`, counting seconds, also while the watch sleeps.
- **The last hour** is a sector from the minute hand to the minute when the window ends: the hand closes it.
- **Words on the hands** turn with them, `MEMENTO` and `MORI` for example.

Outside every window only the plan is left.

## Settings (phone)
- **8 windows.** Each has days, hours, a kind of time and your own goal (up to 12 characters). Hours are typed as text:
  `09:00-12:00`, `9-12` and `9.30 - 13` all work, and `22:00-07:00` goes past midnight. If windows overlap, the one
  with the lower number wins. Hours that can't be read are reported on the face as `CHECK HOURS 2`.
- **Goal and time left:** during the whole window, only in its first 5 minutes and before the end, or never.
- **"Wrap up"** 5, 10, 15 or 30 minutes before the end, or off.
- **Time left on the dial:** only the plan, an arc in the last hour, or a sector in the last hour.
- **Words on the hands:** Memento mori, Memento vivere, Carpe diem, Amor fati, Festina lente, Choose wisely, your own
  words (Latin and Cyrillic letters), or none.

The defaults are an example day, change them to yours. The face is silent: a watch face can't vibrate on a schedule,
use the watch alarms for that. Settings from the phone work only for store installs (a beta counts). For a sideload,
edit `resources/settings/properties.xml` and build again.

## Development
```bash
python3 scripts/preview_compass.py --out /tmp/compass.png --scale 2   # needs Node.js and Pillow
python3 -m pytest scripts/tests/test_compass.py
python3 scripts/gen_compass_assets.py --ttf Inter_700Bold.ttf         # fonts, symbols, launcher icon
python3 scripts/gen_compass_store.py --ttf Inter_700Bold.ttf          # store pictures
```
The preview and the tests run the real `.mc` files (`scripts/mc_run.js`), so they can't drift from the face. They don't
replace the compiler or the simulator.

fr945 can't rotate text (`drawAngledText` needs API 4.2.1), so the words on the hands are drawn with lines: `source/HandText.mc`.

The label and clock fonts are bitmaps made from Inter, under the
[SIL Open Font License](resources/fonts/LICENSE-Inter.txt).
