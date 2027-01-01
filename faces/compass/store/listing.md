# COMPASS — Connect IQ Store listing

## Form fields
| Field | Value |
|---|---|
| App type | Watch face |
| Title | COMPASS Day Plan (plain "COMPASS" gets lost among navigation apps) |
| Price | Free |
| Supported devices | Forerunner 945 |
| Permissions | None |
| Cover image (500x500) | `cover-500.png` (or the symbol `icon-500.png`) |
| Hero image (1440x720) | `hero-1440x720.png` |
| Category | Analog |
| Collects user data / ANT+ / regional limits | No / No / No |
| Monetization | No |
| App migration to new devices | No (drawn for a 240x240 screen) |
| Screenshots | `screenshots/*-240.png` (native) or `*-round.png` |
| Source / support URL | https://github.com/vitalikryzhenkous/connectiq-watchface-kit |

The pictures are drawn from the face's own code, not taken on a watch:
`python3 scripts/gen_compass_store.py --ttf <bold font>` makes them again after a change.

---

## EN (default)
**Short:** An analog face that shows what this part of your day is for.

Plan your day in windows: focus for hard tasks, a break, family, reading, rest. When a window starts, its symbol lights up and a colored ring shows how much of it is left.

• 8 windows with your own days and hours, also past midnight
• 5 kinds of time, each with a symbol and a color
• Your own goal for each window, up to 12 characters: REPORT, GYM, CALL MOM
• "Wrap up" 5, 10, 15 or 30 minutes before the end
• Goal and digital time during the whole window, only at its start and end, or never
• A plain analog watch outside your windows

Set it up on the phone, in the watch face settings. Type hours the way you like: 09:00-12:00 or 9-12. If the watch can't read them, it tells you which window to check.

The face is silent: a watch face can't vibrate on a schedule. Use the watch alarms if you need a signal.

No permissions, no ads, no data collected.

Open source: github.com/vitalikryzhenkous/connectiq-watchface-kit

Not affiliated with or endorsed by Garmin.

---

## PL
**Krótko:** Analogowa tarcza, która pokazuje, na co jest ta część dnia.

Podziel dzień na okna: skupienie na trudnych zadaniach, przerwa, rodzina, czytanie, odpoczynek. Gdy okno się zaczyna, zapala się jego symbol, a kolorowy pierścień pokazuje, ile czasu zostało.

• 8 okien z własnymi dniami i godzinami, także przez północ
• 5 rodzajów czasu, każdy z symbolem i kolorem
• Własny cel dla każdego okna, do 12 znaków
• Przypomnienie na tarczy, że pora kończyć: 5, 10, 15 lub 30 minut przed końcem
• Cel i godzina cyfrowa przez całe okno, tylko na początku i przed końcem albo nigdy
• Poza oknami zwykły zegarek analogowy

Wszystko ustawisz w telefonie, w ustawieniach tarczy. Godziny wpisz po swojemu: 09:00-12:00 albo 9-12. Jeśli zegarek ich nie odczyta, pokaże, które okno sprawdzić.

Tarcza nie wibruje: tarcze zegarka nie mogą tego robić według planu. Jeśli potrzebujesz sygnału, użyj alarmów w zegarku.

Bez uprawnień, bez reklam, bez zbierania danych.

Open source: github.com/vitalikryzhenkous/connectiq-watchface-kit

Projekt niezależny, niepowiązany z firmą Garmin.

---

## DE
**Kurz:** Ein analoges Zifferblatt, das zeigt, wofür dieser Teil des Tages da ist.

Teile deinen Tag in Zeitfenster: Fokus für schwierige Aufgaben, Pause, Familie, Lesen, Ruhe. Beginnt ein Fenster, leuchtet sein Symbol auf, und ein farbiger Ring zeigt, wie viel Zeit noch bleibt.

• 8 Zeitfenster mit eigenen Tagen und Uhrzeiten, auch über Mitternacht
• 5 Arten von Zeit, jede mit Symbol und Farbe
• Ein eigenes Ziel pro Fenster, bis zu 12 Zeichen
• Hinweis auf dem Zifferblatt, zum Ende zu kommen: 5, 10, 15 oder 30 Minuten vorher
• Ziel und digitale Uhrzeit im ganzen Fenster, nur am Anfang und vor dem Ende oder nie
• Außerhalb der Fenster eine schlichte Analoguhr

Alles wird am Smartphone in den Einstellungen des Zifferblatts festgelegt. Uhrzeiten gehen als 09:00-12:00 oder 9-12. Kann die Uhr sie nicht lesen, zeigt sie, welches Fenster du prüfen solltest.

Das Zifferblatt bleibt still: Zifferblätter können nicht nach Plan vibrieren. Für ein Signal nutze die Alarme der Uhr.

Keine Berechtigungen, keine Werbung, keine Datensammlung.

Open Source: github.com/vitalikryzhenkous/connectiq-watchface-kit

Unabhängiges Projekt, nicht mit Garmin verbunden.

---

## UK
**Коротко:** Аналоговий циферблат, який показує, для чого ця частина дня.

Поділіть день на вікна: фокус для складних завдань, перерва, родина, читання, відпочинок. Коли вікно починається, загоряється його символ, а кольорове кільце показує, скільки часу лишилося.

• 8 вікон із власними днями та годинами, також через північ
• 5 видів часу, кожен із символом і кольором
• Власна ціль для кожного вікна, до 12 символів
• Підказка на циферблаті, що час завершувати: за 5, 10, 15 або 30 хвилин до кінця
• Ціль і цифровий час упродовж усього вікна, лише на початку та перед кінцем або ніколи
• Поза вікнами звичайний аналоговий годинник

Усе налаштовується на телефоні, у налаштуваннях циферблата. Години можна писати як 09:00-12:00 або 9-12. Якщо годинник їх не прочитає, він покаже, яке вікно перевірити.

Циферблат не вібрує: циферблати не можуть робити це за розкладом. Якщо потрібен сигнал, скористайтеся будильниками годинника.

На Forerunner 945 немає української, тому написи на циферблаті будуть мовою годинника: англійською, польською, німецькою або російською. Власні цілі можна писати українською.

Без дозволів, без реклами, без збору даних.

Open source: github.com/vitalikryzhenkous/connectiq-watchface-kit

Незалежний проєкт, не пов'язаний з Garmin.

---

## What's new (1.0.0)
EN: First release. PL: Pierwsze wydanie. DE: Erste Version. UK: Перший реліз.
