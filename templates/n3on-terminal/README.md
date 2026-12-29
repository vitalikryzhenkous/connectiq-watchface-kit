# N3on Terminal: a watch face for the Garmin Forerunner 945

🇬🇧 English · 🇷🇺 [Русский](README.ru.md)

A cyberpunk terminal: neon time with a glitch (always, on wrist raise or off), the talking pixel bot N3o (8 emotions, holiday looks, phrases in EN/PL/UA/JA), weather, sunrise and sunset, steps, battery and phone status.

## Structure
- `source/N3onView.mc`: drawing and logic
- `source/Bot.mc`: the N3o bot and its 8 emotions (normal, night, low battery, step goal, rain, notification, running, morning)
- `source/Holiday.mc`: holiday looks by date (Halloween, Christmas, New Year, Valentine's Day, Easter, winter)
- `source/Phrases.mc`: the bot's first-line phrases (EN/PL/UA/JA) plus your own phrase
- `source/Sun.mc`: offline sunrise and sunset from coordinates
- `source/WeatherIcon.mc`: weather icons
- `source/Theme.mc`: 4 themes (Neon, Amber CRT, Green terminal, High contrast), MIP palette colors only, text contrast at least 7:1
- `resources/fonts/`: pixel fonts without antialiasing: `term_small` (bold, ASCII + Polish, German, Ukrainian and Russian letters), `term_big` (time), `term_ja` (kana, loaded only for Japanese). The DejaVu and M+ licenses are next to them.
- `resources-pol/`, `resources-deu/`, `resources-ukr/`: translated setting labels. The compiler leaves out languages a watch doesn't support: FR945, FR945 LTE and FR745 get no Ukrainian
- `resources/settings/`: 12 settings: theme, scanlines, glitch, bot, emotions, holidays, phrase mode, language, own phrase, typing, latitude, longitude

## Build, simulate, install
Follow [docs/build-and-run-mac.md](https://github.com/vitalikryzhenkous/connectiq-watchface-kit/blob/main/docs/build-and-run-mac.md). Pick `fr945` as the device.

A sideloaded face can't be configured from the phone. For testing, change the defaults in `resources/settings/properties.xml` or use the simulator. Settings in Garmin Connect work once the face is installed from the Connect IQ Store (a private beta is enough).

## Requirements
- Connect IQ API 3.2+ (the FR945 supports it).
- Weather comes from the phone. Without a sync the face shows `--`.
- Sunrise and sunset need at least one known position (weather from the phone or a GPS activity). The position is cached.
