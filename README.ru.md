# connectiq-watchface-kit

🇬🇧 [English](README.md) · 🇷🇺 Русский

[![Connect IQ Store](https://img.shields.io/badge/Connect%20IQ-N3on%20Terminal-00FFFF?logo=garmin&logoColor=000)](https://apps.garmin.com/en-US/apps/bf1ea0aa-ea66-4dc3-b44e-e311fd759965)

[![Buy me a coffee](https://img.shields.io/badge/Buy%20me%20a%20coffee-support-FFDD00?logo=buymeacoffee&logoColor=000)](https://buymeacoffee.com/vitaliiryzhenko)

Набор для создания циферблатов Garmin Connect IQ вместе с Claude Code: скилл, slash-команды, скрипты и эталонный проект.

![N3on Terminal](docs/n3on-preview.png)

## Что внутри
| Путь | Что это |
|---|---|
| `.claude/skills/connectiq-watchface/` | Скилл: весь цикл работы, ключевые API, грабли, публикация в стор |
| `.claude/commands/` | `/wf-new`, `/wf-preview`, `/wf-add-device`, `/wf-debug`, `/wf-location`, `/wf-store` |
| `templates/n3on-terminal/` | Эталонный cyberpunk-циферблат (FR945, проверен на часах) |
| `scripts/gen_font.py` | TTF → пиксельный BMFont (`.fnt` + `.png`) без сглаживания |
| `scripts/gen_screen_fonts.py` | Шрифты и иконки N3on для AMOLED-экранов 360, 390, 416 и 454 px |
| `scripts/gen_icon.py` | Иконка лаунчера: пиксельный бот |
| `scripts/preview_n3on.py` | PNG-превью без симулятора |
| [`docs/build-and-run-mac.ru.md`](docs/build-and-run-mac.ru.md) | Сборка, симулятор, sideload, публикация |

## Что нужно
- Claude Code (необязательно: части работают и без него), Python 3.9+ и `pip install pillow`
- Для сборки: VS Code, расширение Monkey C, Connect IQ SDK Manager. Подробнее в [`docs/build-and-run-mac.ru.md`](docs/build-and-run-mac.ru.md).
- Новое: MCP-сервер (`mcp/`), бенчмарк ConnectIQ-Bench (`bench/`) и opt-in датасет (`datasets/`). Подробности в английском README.

## Использование
```bash
git clone https://github.com/vitalikryzhenkous/connectiq-watchface-kit.git
cd connectiq-watchface-kit
claude            # скилл и команды подхватятся из .claude/
```
Примеры:
- `/wf-new минималистичный янтарный аналог для fenix7`
- `/wf-add-device templates/n3on-terminal fr955 fenix7 fr965`
- `/wf-debug <вывод компилятора>`
- `/wf-location Poznań` (локация для теста восхода/заката, офлайн; перед коммитом `/wf-location reset`)
- `/wf-store templates/n3on-terminal`

Новые циферблаты создаются в `faces/<slug>/`.

## Скрипты
```bash
pip install pillow
python3 scripts/gen_font.py --ttf /path/Mono.ttf --size 14 --name term_small --out faces/x/resources/fonts
python3 scripts/gen_icon.py --out faces/x/resources/drawables/launcher_icon.png
python3 scripts/preview_n3on.py templates/n3on-terminal preview.png
```

## Поддержать
Набор бесплатный (MIT). Если он сэкономил тебе время, можно [угостить кофе](https://buymeacoffee.com/vitaliiryzhenko) ☕. Нужен циферблат для клуба, бренда или ивента? Открой issue.

## Эмоции N3o
Бот сам выбирает одну из 8 эмоций по данным циферблата: норма, ночь, батарея, цель, дождь, уведомление, бег, утро.

![N3o](docs/n3o-emotions.png)

## Праздники и фразы
- Праздничные образы включаются по дате: Хэллоуин, Рождество, Новый год, Валентин, Пасха, зимний шарф.
- В первой строке N3o «говорит»: фразы по ситуации на EN/PL/UA/JA или своя фраза, печатаются по буквам при подъёме руки.
- Тема High contrast — для яркого солнца и слабого зрения.

![Фразы](docs/n3o-phrases.png)

## Релиз
Перед публикацией в стор: `/wf-release-check templates/n3on-terminal` (или `python3 scripts/release_check.py templates/n3on-terminal`).

## Безопасность и лицензии
- Код под **MIT** (`LICENSE`). Пиксельные шрифты сделаны из DejaVu Sans Mono, см. `templates/n3on-terminal/resources/fonts/LICENSE-DejaVu.txt`.
- **Никогда не коммить** `developer_key` (`*.der`, `*.pem`). Они уже в `.gitignore`. Потерянный или утёкший ключ означает, что обновить приложение в сторе будет нельзя.
- Форкаешь шаблон, чтобы опубликовать свой циферблат? Сгенерируй **новый UUID** в `manifest.xml`: `python3 -c "import uuid;print(uuid.uuid4().hex)"`.
- Используй только оригинальный дизайн, без чужих логотипов и персонажей. Не ставь «Garmin» в название приложения.

## Магазин
N3on Terminal опубликован в Connect IQ Store: [N3on Terminal](https://apps.garmin.com/en-US/apps/bf1ea0aa-ea66-4dc3-b44e-e311fd759965). Тексты на 4 языках, скриншоты и иконка лежат в `templates/n3on-terminal/store/`.

## Скилл глобально (во всех проектах)
```bash
mkdir -p ~/.claude/skills ~/.claude/commands
ln -s "$PWD/.claude/skills/connectiq-watchface" ~/.claude/skills/connectiq-watchface
ln -s "$PWD"/.claude/commands/wf-*.md ~/.claude/commands/
```
