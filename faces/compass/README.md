# COMPASS

An analog face for the Forerunner 945 that shows what this part of the day is for. Each kind of time has a symbol and
a color, and the ring runs out as the window does.

![Preview](preview.png)

| Symbol | Kind of time |
|---|---|
| Mountain | Focus: hard tasks |
| Sun | Break |
| House | Family and home |
| Book | Reading and learning |
| Moon (in place of the sun) | Rest and sleep |

Outside every window it is a plain analog watch.

## Settings (phone)
- **8 windows.** Each has days, hours, a kind of time and your own goal (up to 12 characters). Hours are typed as text:
  `09:00-12:00`, `9-12` and `9.30 - 13` all work, and `22:00-07:00` goes past midnight. If windows overlap, the one
  with the lower number wins. Hours that can't be read are reported on the face as `CHECK HOURS 2`.
- **Goal and digital time:** during the whole window, only in its first 5 minutes and before the end, or never.
- **"Wrap up"** 5, 10, 15 or 30 minutes before the end, or off.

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

The label and clock fonts are bitmaps made from Inter, under the
[SIL Open Font License](resources/fonts/LICENSE-Inter.txt).
