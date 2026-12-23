[English](README.md) | **Українська**

# 🐈‍⬛ LongCat Discord Bot

[![Tests](https://github.com/ZavarOvek/longcat_discord_bot/actions/workflows/tests.yml/badge.svg)](https://github.com/ZavarOvek/longcat_discord_bot/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

Персональний Discord-бот на Python: LLM-чат на базі **Meituan LongCat-2.0** (OpenAI-сумісний API) з інструментами й пам'яттю розмов і набір серверних
функцій (модерація, нагадування, опитування, рівні). Запускається локально,
дані зберігає у файлі SQLite.

## Можливості

- **LLM-чат** на серверах, у гілках і в DM, з пам'яттю розмови, яка переживає
  рестарт.
- **Інструменти для моделі:** поточний час, інфо про сервер і користувача,
  останні повідомлення каналу, нагадування, опитування, кубики, а також
  опційні вікі й веб-пошук для перевірки фактів.
- **Режим ZZZ-радника** для Zenless Zone Zero: відповіді з локальної бази
  агентів, W-Engine, дисків і банбу.
- **Серверні команди:** модерація (`/purge` `/timeout` `/kick` `/ban` `/warn`
  та інші), нагадування, що переживають рестарт (`/remind` `/reminders`),
  нативні опитування Discord (`/poll`), привітання новачків і XP-рівні на
  кшталт MEE6 (`/rank` `/leaderboard`). Останні два опційні.

Подробиці в розділі [Як працює чат](#як-працює-чат).

## Вимоги

- **Python 3.11+**
- Ключ [LongCat API Platform](https://longcat.chat/platform)

## Встановлення

### 1. Створення Discord-застосунку

1. Відкрити <https://discord.com/developers/applications> → **New Application**.
2. Вкладка **Bot** → **Reset Token** → скопіювати токен (це `DISCORD_TOKEN`).
3. Там само нижче, у **Privileged Gateway Intents**, увімкнути обидва пункти
   і натиснути Save:
   - **MESSAGE CONTENT INTENT**, без якого бот не бачить тексту повідомлень;
   - **SERVER MEMBERS INTENT**, потрібний для привітань новачків і пошуку
     учасників.

### 2. Запрошення бота на сервер

Вкладка **OAuth2 → URL Generator**:

- Scopes: `bot` + `applications.commands`.
- Bot Permissions: для власного сервера найпростіше вибрати
  **Administrator**; мінімальний набір — View Channels, Send Messages, Send
  Messages in Threads, Embed Links, Attach Files, Add Reactions, Read
  Message History, Manage Messages, Moderate Members, Kick Members, Ban
  Members, Manage Channels, Create Polls.
- Відкрити згенероване посилання і додати бота на сервер.

### 3. Налаштування і запуск

```
:: Windows
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
:: заповнити DISCORD_TOKEN і LONGCAT_API_KEY у .env
py bot.py
```

Linux/macOS: `python3 -m venv .venv && source .venv/bin/activate`, далі так
само. У PyCharm: Settings → Project → Python Interpreter → обрати `.venv`.

ID сервера варто вписати в `GUILD_IDS`: тоді slash-команди з'являються
миттєво. Без цього глобальна синхронізація триває до години.
Дізнатися ID: увімкнути Developer Mode (User Settings → Advanced), клацнути
правою кнопкою на назві сервера → Copy Server ID. Для кількох серверів ID
достатньо перелічити через кому.

## Як працює чат

- **Тригери:** @згадка бота, реплай на його повідомлення або будь-яке
  повідомлення в DM.
- **Пам'ять:** SQLite, окремо для кожного каналу й гілки. У запит до моделі
  йдуть останні повідомлення в межах `CHAT_HISTORY_TOKEN_LIMIT` токенів. Вікно
  LongCat має 1M токенів, але історія пересилається з кожним запитом, тож цей
  ліміт найбільше впливає на витрату денної квоти. `/context` показує обсяг
  пам'яті, `/reset` або кнопка 🧹 її очищає. На сервері це може зробити лише
  адміністратор, бо пам'ять спільна для всього каналу; у DM кожен очищає свою
  розмову.
- **Інструменти:** tool-цикл обмежений `CHAT_MAX_TOOL_ITERATIONS`. На останній
  ітерації інструменти не передаються, і модель мусить відповісти текстом.
  Помилку інструмента модель бачить як текст і може спробувати інакше.
  `WEB_TOOLS_ENABLED=false` вимикає вікі й веб-пошук.
- **Оформлення відповідей:** `EMBED_REPLIES` вмикає ембеди з кольором за
  режимом каналу, `FOOTER_STATS` додає футер із викликаними інструментами й
  витраченими токенами, `REPLY_BUTTONS` додає кнопки 🔁 (переролити) і 🧹
  (забути розмову). Переролити може лише автор запиту й лише доти, доки боту
  не написали знову.
- **Перевірка мови:** з `LANG_GUARD=true` бот один раз перепитує модель, якщо
  вона відповіла українською. Українську він впізнає за літерами і/ї/є/ґ, текст
  повторного запиту береться з персони. Вмикати це варто, лише якщо персона
  говорить іншою мовою: сам бот цього не перевіряє.
- **Режим ZZZ:** `/mode` перемикає канал у ZZZ-радника. Модель отримує
  ZZZ-інструменти, а дані про згадані в повідомленні сутності додаються до
  промпта автоматично (позначка 📦 у футері); назви кирилицею та у відмінках бот
  розпізнає. Радник також добирає банбу під склад команди й попереджає про
  розбіжності CN/West та застарілі дані. База складається з локальних JSON у
  `data/zzz/`. У репозиторії їх немає, спершу їх треба згенерувати командою
  `python -m zzz.build_db`; `/zzz_reload` перечитує базу без рестарту. `/mode` і
  `/zzz_reload` працюють лише на сервері й доступні адміністраторам.
- **Безпека:** інструментів модерації у LLM навмисно немає. Банити, кікати й чистити
  канал можна лише slash-командами, які перевіряють права Discord.
- **Квота:** використання токенів кожного запиту пишеться в лог
  (`LLM usage: prompt=…, completion=…`), `/quota` показує витрати за добу й за
  7 днів.
- **Черга:** один канал обробляє один запит за раз, на запити в черзі бот
  ставить ⏳. Та сама ⏳ без відповіді означає, що людина пише частіше, ніж раз на
  `USER_COOLDOWN_SECONDS`, і запит пропущено. `LLM_MAX_CONCURRENCY` обмежує кількість одночасних запитів до API
  з усіх каналів.

## Налаштування (.env)

| Змінна | Типово | Що робить |
| --- | --- | --- |
| `DISCORD_TOKEN` | — | токен бота (обов'язково) |
| `LONGCAT_API_KEY` | — | ключ LongCat (обов'язково) |
| `LONGCAT_BASE_URL` | `https://api.longcat.chat/openai/v1` | OpenAI-сумісний ендпоінт |
| `LONGCAT_MODEL` | `LongCat-2.0` | ідентифікатор моделі |
| `LONGCAT_MAX_TOKENS` | `2048` | максимум токенів на відповідь |
| `LONGCAT_TEMPERATURE` | `0.7` | 0–1 |
| `LONGCAT_THINKING` | `false` | `true`/`false`/порожньо (не надсилати параметр) |
| `CHAT_HISTORY_TOKEN_LIMIT` | `24000` | скільки історії їде в кожен запит |
| `CHAT_MAX_TOOL_ITERATIONS` | `6` | ліміт кроків tool-циклу |
| `LLM_MAX_CONCURRENCY` | `2` | одночасні запити до LongCat |
| `USER_COOLDOWN_SECONDS` | `5` | мінімальна пауза між запитами одного користувача (0 = без обмеження) |
| `CHAT_SYSTEM_PROMPT` | вбудований | свій системний промпт |
| `PERSONA_FILE` | `persona.toml` | файл з текстами персони; якщо `persona.toml` немає, діють вбудовані тексти |
| `WEB_TOOLS_ENABLED` | `true` | вікі + веб-пошук як інструменти LLM |
| `EMBED_REPLIES` | `true` | відповіді в ембедах |
| `FOOTER_STATS` | `true` | футер зі статистикою тулів/токенів |
| `REPLY_BUTTONS` | `true` | кнопки 🔁/🧹 під відповіддю |
| `LANG_GUARD` | `false` | `true`/`false`: один повторний запит, коли відповідь прийшла українською |
| `GUILD_IDS` | — | ID серверів для миттєвого sync команд |
| `WELCOME_CHANNEL_ID` | — | канал привітань (порожньо = вимкнено) |
| `LEVELS_ENABLED` | `true` | XP-система |
| `DATABASE_PATH` / `LOG_LEVEL` / `LOG_FILE` | `bot.db` / `INFO` / `bot.log` | файл бази / рівень логування / файл логу |

### Файл персони

Сім службових текстів, які бачить модель (правила оформлення, нагадування
в кінці промпта, позначка про очищення пам'яті, тексти ретраїв і шапки ZZZ), мають
нейтральні українські дефолти в `persona.py`. Щоб дати боту власний голос,
треба скопіювати `persona.example.toml` у `persona.toml` і перевизначити потрібні ключі. Файл
у `.gitignore`, а без нього працюють дефолти. Невідомий ключ, чужий плейсхолдер
або шлях у `PERSONA_FILE`, за яким немає файлу, зупиняють бота на старті з
повідомленням, що саме не так.

## Структура

```
longcat-discord-bot/
├── bot.py              # точка входу: інтенти, cogs, sync, обробка помилок
├── config.py           # завантаження .env
├── persona.py          # тексти персони: вбудовані дефолти + необов'язковий локальний файл
├── database.py         # aiosqlite: історія, нагадування, warn, XP, режими каналів
├── utils.py            # сплітер 2000 символів, fix_tables, парсинг часу, кубики
├── llm/
│   ├── client.py       # async LongCat-клієнт: семафор, ретраї з бекофом
│   ├── memory.py       # системний промпт + тримінг історії за токенами
│   └── tools.py        # схеми/реєстр інструментів (з веб-тулами), агентний цикл
├── zzz/
│   ├── db.py           # інтерфейс до ZZZ-баз для LLM (search/describe/auto_context/bangboo)
│   ├── tools.py        # ZZZ-режим: промпт і схеми інструментів
│   └── build_db.py     # офлайн-генератор JSON-баз із hakushin (у ран-таймі не потрібен)
├── cogs/
│   ├── chat.py         # LLM-чат (згадка/реплай/DM), ембеди/кнопки, мовний вартовий, /reset, /context
│   ├── zzz.py          # /mode, /zzz_reload
│   ├── utility.py  moderation.py  fun.py
│   ├── polls.py  reminders.py  welcome.py  levels.py
└── tests/              # pytest: utils, database, memory, tools, zzz.db, zzz.build_db, chat, levels
```

## Тести

```
:: у активованому .venv
pip install -r requirements-dev.txt
pytest -q
```

Мережеві виклики в тестах замокані. Покрито `utils`,
`database`, `llm.memory`, `llm.tools`, `zzz.db`, `zzz.build_db`, `cogs.chat`,
`cogs.levels`. Ключ і реальні дані для тестів не потрібні.

## Траблшутінг

| Симптом | Причина / рішення |
| --- | --- |
| `PrivilegedIntentsRequired` при старті | Увімкнути MESSAGE CONTENT + SERVER MEMBERS у Dev Portal → Bot |
| Slash-команди не з'являються | Вписати `GUILD_IDS` і перезапустити бота; перезавантажити клієнт Discord (Ctrl+R). Глобальний sync — до 1 години |
| Бот не реагує на реплаї без пінга | Не ввімкнений MESSAGE CONTENT INTENT |
| Кракозябри в консолі Windows | Лише відображення: повний лог у `bot.log` (UTF-8). За бажання `set PYTHONIOENCODING=utf-8` |
| `LongCat API 401` | Неправильний `LONGCAT_API_KEY` |
| Часті 429 | Квота/ліміт запитів: ретраї з бекофом уже вбудовані; зменшити `LLM_MAX_CONCURRENCY`, перевірити квоту на платформі |
| `LongCat API 400` зі згадкою `tools` | Модель або ендпоінт не підтримує function calling; потрібна інша модель у `LONGCAT_MODEL` |
| Timeout/kick/ban «роль нижча» | Підняти роль бота вище цілі: Server Settings → Roles |
| Опитування відхилено | Ліміти Discord: питання ≤300 символів, 2–10 варіантів ≤55 символів, тривалість ≤768 год |

## Changelog

Історія значних змін — у [`CHANGELOG.md`](CHANGELOG.md).

## Ідеї на потім

- Reaction roles і авто-роль новачкам
- `/persona` — перемикання системних промптів на льоту
- Експорт розмови каналу у файл (для фідбек-форми LongCat)
- Щоденний бекап `bot.db` + curated-даних ZZZ

## Ліцензія

[MIT](LICENSE)
