# N3on Terminal — Connect IQ Store listing

## Form fields
| Field | Value |
|---|---|
| App type | Watch face |
| Title | N3on Terminal |
| Price | Free |
| Supported devices | Forerunner 945, Forerunner 945 LTE, Forerunner 745. From 1.1.0, only the models that passed the simulator check: Forerunner 165, 165 Music, 265, 265S, 570 42mm, 570 47mm, 965, 970 |
| Permissions | None |
| Cover image (500x500) | `cover-500.png` (or the bot `icon-500.png`) |
| Hero image (1440x720) | `hero-1440x720.png` |
| Category | Geek (or Retro) |
| Collects user data / ANT+ / regional limits | No / No / No |
| Monetization | No (the app doesn't ask for tips) |
| App migration to new devices | No (each screen size has its own fonts) |
| Screenshots | `screenshots/*-240.png` (native) or `*-round.png` |
| Store page | https://apps.garmin.com/en-US/apps/bf1ea0aa-ea66-4dc3-b44e-e311fd759965 |
| Source / support URL | https://github.com/vitalikryzhenkous/connectiq-watchface-kit |

---

## EN (default)
**Short:** Cyberpunk terminal watch face with a pixel bot that reacts to your day.

A retro-futuristic command line on your wrist. Glitched neon time, scanlines and a tiny original pixel robot that sleeps after sunset, cheers when you hit your step goal and looks tired when the battery is low.

Shows:
• Time (follows your 12/24h setting) and date
• Weather with icon (temperature in your units)
• Sunrise and sunset, calculated on the watch
• Steps and battery
• Phone connection status
• 8 bot emotions: rain, notifications, running, morning coffee and more
• Holiday looks: Halloween, Christmas, New Year, Valentine's Day, Easter, winter scarf
• N3o talks: short phrases that react to your day, typed in on wrist raise (EN, PL, UA, JA) or your own phrase
• High contrast theme for bright sun and low vision

Settings (Garmin Connect app → Connect IQ):
• Themes: Neon, Amber CRT, Green terminal, High contrast
• Scanlines on/off, glitch (always / on wrist raise / off), bot on/off, bot emotions on/off, holiday looks on/off
• What the bot says (auto / my phrase / mixed), bot language, my phrase, typing animation
• Latitude/Longitude for sunrise and sunset (0 = automatic)

Battery friendly: animation only while the watch is awake.
Weather needs a phone sync. Sunrise/sunset needs one known position: do any GPS activity once, or set Latitude/Longitude in the settings. Until then it shows "no gps fix".

Open source: want to build your own watch face? The full project, plus a Claude Code skill and commands for making Connect IQ faces, is free on GitHub: github.com/vitalikryzhenkous/connectiq-watchface-kit

Not affiliated with or endorsed by Garmin.

---

## PL
**Krótko:** Cyberpunkowa tarcza w stylu terminala z pikselowym robotem, który reaguje na Twój dzień.

Retro-futurystyczny wiersz poleceń na nadgarstku. Neonowy czas z efektem glitch, linie skanowania i mały, oryginalny pikselowy robot: zasypia po zachodzie słońca, cieszy się po osiągnięciu celu kroków i jest zmęczony przy słabej baterii.

Wyświetla:
• Godzinę (zgodnie z ustawieniem 12/24 h) i datę
• Pogodę z ikoną
• Wschód i zachód słońca, liczone na zegarku
• Kroki i baterię
• Status połączenia z telefonem
• 8 emocji robota: deszcz, powiadomienia, bieg, poranna kawa i więcej
• Świąteczne stroje: Halloween, Boże Narodzenie, Nowy Rok, Walentynki, Wielkanoc, zimowy szalik
• N3o mówi: krótkie zdania reagujące na Twój dzień, wpisywane po podniesieniu ręki (EN, PL, UA, JA) lub Twoje własne
• Motyw wysokiego kontrastu na mocne słońce i słabszy wzrok

Ustawienia (Garmin Connect → Connect IQ): 4 motywy (Neon, Amber CRT, Green terminal, wysoki kontrast); linie skanowania, robot, emocje robota, stroje świąteczne — wł./wył.; glitch (zawsze / po podniesieniu ręki / wył.); co mówi robot (auto / moje zdanie / mieszane), język robota, własne zdanie, animacja pisania; szerokość/długość geograficzna dla wschodu i zachodu (0 = auto). Jeśli widać „no gps fix”, uruchom raz dowolną aktywność z GPS lub wpisz współrzędne.

Oszczędza baterię: animacje tylko, gdy zegarek jest aktywny.

Open source: chcesz zrobić własną tarczę? Cały projekt oraz skill i komendy Claude Code do tworzenia tarcz Connect IQ: github.com/vitalikryzhenkous/connectiq-watchface-kit

Projekt niezależny, niepowiązany z firmą Garmin.

---

## DE
**Kurz:** Cyberpunk-Terminal-Zifferblatt mit einem Pixel-Roboter, der auf deinen Tag reagiert.

Eine retro-futuristische Kommandozeile am Handgelenk. Neon-Uhrzeit mit Glitch-Effekt, Scanlines und ein kleiner, eigens gestalteter Pixel-Roboter: Er schläft nach Sonnenuntergang, jubelt bei erreichtem Schrittziel und wirkt müde bei schwachem Akku.

Anzeige:
• Uhrzeit (folgt der 12/24-h-Einstellung) und Datum
• Wetter mit Symbol
• Sonnenauf- und -untergang, direkt auf der Uhr berechnet
• Schritte und Akku
• Verbindungsstatus zum Smartphone
• 8 Roboter-Emotionen: Regen, Benachrichtigungen, Laufen, Morgenkaffee und mehr
• Feiertags-Looks: Halloween, Weihnachten, Neujahr, Valentinstag, Ostern, Winterschal
• N3o spricht: kurze Sätze passend zu deinem Tag, beim Handgelenk-Heben eingetippt (EN, PL, UA, JA) oder dein eigener Satz
• Hochkontrast-Theme für grelle Sonne und schwächere Augen

Einstellungen (Garmin Connect → Connect IQ): 4 Themes (Neon, Amber CRT, Green terminal, Hochkontrast); Scanlines, Roboter, Roboter-Emotionen, Feiertags-Looks — ein/aus; Glitch (immer / beim Handgelenk-Heben / aus); was der Roboter sagt (auto / mein Satz / gemischt), Sprache, eigener Satz, Tipp-Animation; Breiten-/Längengrad für Sonnenauf- und -untergang (0 = automatisch). Steht „no gps fix“ da: einmal eine GPS-Aktivität starten oder Koordinaten eintragen.

Akkuschonend: Animationen nur, wenn die Uhr aktiv ist.

Open Source: Eigenes Zifferblatt bauen? Das komplette Projekt plus Claude-Code-Skill und Befehle für Connect-IQ-Zifferblätter: github.com/vitalikryzhenkous/connectiq-watchface-kit

Unabhängiges Projekt, nicht mit Garmin verbunden.

---

## UK
**Коротко:** Кіберпанк-циферблат у стилі терміналу з піксельним роботом, який реагує на ваш день.

Ретрофутуристичний командний рядок на зап'ясті. Неоновий час з glitch-ефектом, scanlines і маленький оригінальний піксельний робот: засинає після заходу сонця, радіє, коли виконано ціль кроків, і втомлений, коли батарея сідає.

Показує:
• Час (за налаштуванням 12/24 год) і дату
• Погоду з іконкою
• Схід і захід сонця, розраховані на годиннику
• Кроки і батарею
• Статус з'єднання з телефоном
• 8 емоцій робота: дощ, сповіщення, біг, ранкова кава та інше
• Святкові образи: Хелловін, Різдво, Новий рік, День закоханих, Великдень, зимовий шарф
• N3o говорить: короткі фрази, що реагують на ваш день, друкуються при піднятті руки (EN, PL, UA, JA) або ваша власна фраза
• Тема високого контрасту для яскравого сонця та слабшого зору

Налаштування (Garmin Connect → Connect IQ): 4 теми (Neon, Amber CRT, Green terminal, високий контраст); scanlines, робот, емоції робота, святкові образи — увімк./вимк.; glitch (завжди / при піднятті руки / вимк.); що каже робот (авто / моя фраза / змішано), мова робота, власна фраза, анімація друку; широта/довгота для сходу й заходу сонця (0 = авто). Якщо видно «no gps fix», запустіть будь-яку GPS-активність або введіть координати.

Економить батарею: анімація лише коли годинник активний.

Open source: хочете зробити власний циферблат? Увесь проєкт, а також skill і команди Claude Code для створення циферблатів Connect IQ: github.com/vitalikryzhenkous/connectiq-watchface-kit

Незалежний проєкт, не пов'язаний з Garmin.

---

## What's new (1.1.0)
EN: AMOLED Forerunner models: sharp fonts for each screen size and a dim always-on screen with the time and date.
PL: Modele Forerunner z ekranem AMOLED: ostre czcionki dla każdego rozmiaru ekranu i przyciemniony ekran always-on z godziną i datą.
DE: Forerunner-Modelle mit AMOLED: scharfe Schriften für jede Displaygröße und ein gedimmter Always-on-Bildschirm mit Uhrzeit und Datum.
UK: Моделі Forerunner з AMOLED: чіткі шрифти для кожного розміру екрана та приглушений always-on екран із часом і датою.

## What's new (1.0.1)
EN: More weather conditions show the right icon (chance of snow or rain, storms, sand). Setting names in Polish and German. My phrase accepts Russian and German letters; characters the watch can't draw are replaced. Weather is read once a minute instead of every second.
PL: Więcej warunków pogodowych z właściwą ikoną (możliwy śnieg lub deszcz, burze, piasek). Nazwy ustawień po polsku i niemiecku. Własne zdanie obsługuje litery rosyjskie i niemieckie; znaki, których zegarek nie umie narysować, są zastępowane. Pogoda odczytywana raz na minutę zamiast co sekundę.
DE: Mehr Wetterlagen mit passendem Symbol (Schnee oder Regen möglich, Stürme, Sand). Namen der Einstellungen auf Polnisch und Deutsch. „Mein Satz“ kann russische und deutsche Buchstaben; nicht darstellbare Zeichen werden ersetzt. Das Wetter wird einmal pro Minute statt jede Sekunde gelesen.
UK: Більше погодних умов із правильною іконкою (можливий сніг або дощ, шторми, пісок). Назви налаштувань польською та німецькою. Власна фраза підтримує російські та німецькі літери; символи, які годинник не може намалювати, замінюються. Погода зчитується раз на хвилину, а не щосекунди.

## What's new (1.0.0)
EN: First release. PL: Pierwsze wydanie. DE: Erste Version. UK: Перший реліз.
