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

Plan your day in windows: focus for hard tasks, a break, family, reading, rest. It looks like an ordinary watch with numbers from 1 to 12, and where a part of your day starts there is its symbol. The arcs along the edge show how long each part lasts. Look at it and you know what to do now, how long you have and what comes next.

• 8 windows with your own days and hours, also past midnight
• 5 kinds of time, each with a symbol and a color
• Your own goal for each window, up to 12 characters: REPORT, GYM, CALL MOM
• What's left in words ("40 min, until 13:00") and as lit minute marks that go out one by one
• "Wrap up" with a countdown 5, 10, 15 or 30 minutes before the end
• Words that turn with the hands: Memento mori, Carpe diem, Amor fati and more, or your own
• Every part can be switched off

Set it up on the phone, in the watch face settings. Type hours the way you like: 09:00-12:00 or 9-12. If the watch can't read them, it tells you which window to check.

The face is silent: a watch face can't vibrate on a schedule. Use the watch alarms if you need a signal.

No permissions, no ads, no data collected.

Open source: github.com/vitalikryzhenkous/connectiq-watchface-kit

Not affiliated with or endorsed by Garmin.

---

## PL
**Krótko:** Analogowa tarcza, która pokazuje, na co jest ta część dnia.

Podziel dzień na okna: skupienie na trudnych zadaniach, przerwa, rodzina, czytanie, odpoczynek. To zwykła tarcza z cyframi od 1 do 12, a tam, gdzie zaczyna się część dnia, jest jej symbol. Łuki na krawędzi pokazują, jak długo trwa każda z nich. Od razu widać, co teraz robić, ile masz czasu i co będzie dalej.

• 8 okien z własnymi dniami i godzinami, także przez północ
• 5 rodzajów czasu, każdy z symbolem i kolorem
• Własny cel dla każdego okna, do 12 znaków
• Pozostały czas słownie („40 min, do 13:00”) i jako świecące kreski minut, które gasną jedna po drugiej
• Przypomnienie, że pora kończyć, z odliczaniem: 5, 10, 15 lub 30 minut przed końcem
• Słowa, które obracają się ze wskazówkami: Memento mori, Carpe diem, Amor fati i inne albo Twoje własne
• Każdy element można wyłączyć

Wszystko ustawisz w telefonie, w ustawieniach tarczy. Godziny wpisz po swojemu: 09:00-12:00 albo 9-12. Jeśli zegarek ich nie odczyta, pokaże, które okno sprawdzić.

Tarcza nie wibruje: tarcze zegarka nie mogą tego robić według planu. Jeśli potrzebujesz sygnału, użyj alarmów w zegarku.

Bez uprawnień, bez reklam, bez zbierania danych.

Open source: github.com/vitalikryzhenkous/connectiq-watchface-kit

Projekt niezależny, niepowiązany z firmą Garmin.

---

## DE
**Kurz:** Ein analoges Zifferblatt, das zeigt, wofür dieser Teil des Tages da ist.

Teile deinen Tag in Zeitfenster: Fokus für schwierige Aufgaben, Pause, Familie, Lesen, Ruhe. Es ist ein gewöhnliches Zifferblatt mit Zahlen von 1 bis 12, und wo ein Teil des Tages beginnt, steht sein Symbol. Die Bögen am Rand zeigen, wie lange er dauert. Ein Blick genügt, und du weißt, was jetzt dran ist, wie lange noch und was danach kommt.

• 8 Zeitfenster mit eigenen Tagen und Uhrzeiten, auch über Mitternacht
• 5 Arten von Zeit, jede mit Symbol und Farbe
• Ein eigenes Ziel pro Fenster, bis zu 12 Zeichen
• Restzeit in Worten („40 min, bis 13:00“) und als leuchtende Minutenstriche, die nacheinander erlöschen
• Hinweis, zum Ende zu kommen, mit Countdown: 5, 10, 15 oder 30 Minuten vorher
• Wörter, die sich mit den Zeigern drehen: Memento mori, Carpe diem, Amor fati und mehr oder deine eigenen
• Alles lässt sich abschalten

Alles wird am Smartphone in den Einstellungen des Zifferblatts festgelegt. Uhrzeiten gehen als 09:00-12:00 oder 9-12. Kann die Uhr sie nicht lesen, zeigt sie, welches Fenster du prüfen solltest.

Das Zifferblatt bleibt still: Zifferblätter können nicht nach Plan vibrieren. Für ein Signal nutze die Alarme der Uhr.

Keine Berechtigungen, keine Werbung, keine Datensammlung.

Open Source: github.com/vitalikryzhenkous/connectiq-watchface-kit

Unabhängiges Projekt, nicht mit Garmin verbunden.

---

## UK
**Коротко:** Аналоговий циферблат, який показує, для чого ця частина дня.

Поділіть день на вікна: фокус для складних завдань, перерва, родина, читання, відпочинок. Це звичайний циферблат із цифрами від 1 до 12, а там, де починається частина дня, стоїть її символ. Дуги по краю показують, скільки вона триває. Одразу видно, що робити зараз, скільки є часу і що буде далі.

• 8 вікон із власними днями та годинами, також через північ
• 5 видів часу, кожен із символом і кольором
• Власна ціль для кожного вікна, до 12 символів
• Скільки лишилося: словами («40 min, until 13:00») і хвилинними поділками, що гаснуть одна за одною
• Підказка, що час завершувати, зі зворотним відліком: за 5, 10, 15 або 30 хвилин до кінця
• Слова, що рухаються разом зі стрілками: Memento mori, Carpe diem, Amor fati та інші або ваші власні
• Кожну частину можна вимкнути

Усе налаштовується на телефоні, у налаштуваннях циферблата. Години можна писати як 09:00-12:00 або 9-12. Якщо годинник їх не прочитає, він покаже, яке вікно перевірити.

Циферблат не вібрує: циферблати не можуть робити це за розкладом. Якщо потрібен сигнал, скористайтеся будильниками годинника.

На Forerunner 945 немає української, тому написи на циферблаті будуть мовою годинника: англійською, польською, німецькою або російською. Власні цілі можна писати українською.

Без дозволів, без реклами, без збору даних.

Open source: github.com/vitalikryzhenkous/connectiq-watchface-kit

Незалежний проєкт, не пов'язаний з Garmin.

---

## What's new (1.0.0)
EN: First release. PL: Pierwsze wydanie. DE: Erste Version. UK: Перший реліз.
