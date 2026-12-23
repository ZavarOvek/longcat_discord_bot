**English** | [Українська](README.uk.md)

# 🐈‍⬛ LongCat Discord Bot

[![Tests](https://github.com/ZavarOvek/longcat_discord_bot/actions/workflows/tests.yml/badge.svg)](https://github.com/ZavarOvek/longcat_discord_bot/actions/workflows/tests.yml)
[![Python 3.11+](https://img.shields.io/badge/python-3.11%2B-blue)](https://www.python.org/downloads/)
[![License: MIT](https://img.shields.io/badge/license-MIT-green)](LICENSE)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)

A personal Discord bot in Python: an LLM chat built on **Meituan
LongCat-2.0** (OpenAI-compatible API) with tools and conversation memory,
plus a set of server features (moderation, reminders, polls, levels). It runs
locally and keeps its data in a SQLite file.

## Features

- **LLM chat** on servers, in threads and in DMs, with a conversation memory
  that survives restarts.
- **Tools for the model:** current time, server and user info, a channel's
  recent messages, reminders, polls, dice rolls, and optional wiki and web
  search for fact-checking.
- **ZZZ advisor mode** for Zenless Zone Zero, answering from a local database
  of agents, W-Engines, discs and bangboo.
- **Server commands:** moderation (`/purge` `/timeout` `/kick` `/ban` `/warn`
  and others), reminders that survive restarts (`/remind` `/reminders`), native
  Discord polls (`/poll`), welcome messages and MEE6-style XP levels (`/rank`
  `/leaderboard`). The last two are optional.

Details are in [How the chat works](#how-the-chat-works).

## Requirements

- **Python 3.11+**
- A [LongCat API Platform](https://longcat.chat/platform) key

## Installation

### 1. Create a Discord application

1. Open <https://discord.com/developers/applications> → **New
   Application**.
2. **Bot** tab → **Reset Token** → copy the token (this is your
   `DISCORD_TOKEN`).
3. Further down on the same tab, under **Privileged Gateway Intents**,
   enable both and click Save:
   - **MESSAGE CONTENT INTENT**, without which the bot can't see message text;
   - **SERVER MEMBERS INTENT**, needed for welcome messages and member lookups.

### 2. Invite the bot to a server

**OAuth2 → URL Generator** tab:

- Scopes: `bot` + `applications.commands`.
- Bot Permissions: for your own server, **Administrator** is simplest;
  the minimal set is View Channels, Send Messages, Send Messages in
  Threads, Embed Links, Attach Files, Add Reactions, Read Message History,
  Manage Messages, Moderate Members, Kick Members, Ban Members, Manage
  Channels, Create Polls.
- Open the generated link and add the bot to your server.

### 3. Configure and run

```
:: Windows
py -3 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
:: fill in DISCORD_TOKEN and LONGCAT_API_KEY in .env
py bot.py
```

Linux/macOS: `python3 -m venv .venv && source .venv/bin/activate`, then the
same steps. In PyCharm: Settings → Project → Python Interpreter → select
`.venv`.

Set your server ID in `GUILD_IDS`: slash commands then appear instantly.
Without it, global sync takes up to an hour. To find the
ID: enable Developer Mode (User Settings → Advanced), right-click the
server name → Copy Server ID. For multiple servers, list the IDs
comma-separated.

## How the chat works

- **Triggers:** @mentioning the bot, replying to its message, or any message in
  DMs.
- **Memory:** SQLite, separate for each channel and thread. A request to the
  model includes the most recent messages within `CHAT_HISTORY_TOKEN_LIMIT`
  tokens. LongCat's context window is 1M tokens, but the history is resent with
  every request, so this limit has the biggest effect on daily quota usage.
  `/context` shows how much memory is in use, `/reset` or the 🧹 button clears
  it. On a server only administrators can clear it, since the whole channel
  shares it; in DMs anyone can clear their own conversation.
- **Tools:** the tool-calling loop is capped by `CHAT_MAX_TOOL_ITERATIONS`. On
  the last iteration no tools are offered, so the model has to answer in text.
  The model sees a tool error as text and can try again differently. `WEB_TOOLS_ENABLED=false`
  turns off wiki and web search.
- **Reply presentation:** `EMBED_REPLIES` puts replies in embeds colored by the
  channel's mode, `FOOTER_STATS` adds a footer with the tools called and tokens
  spent, `REPLY_BUTTONS` adds 🔁 (reroll) and 🧹 (forget the conversation).
  Only the author of the question can reroll, and only until someone writes to
  the bot again.
- **Language guard:** with `LANG_GUARD=true`, the bot asks the model once more
  if it replied in Ukrainian. Ukrainian is detected by the letters і/ї/є/ґ, the
  wording of the retry comes from the persona. Turn it on only if your persona
  speaks another language: the bot does not check that itself.
- **ZZZ mode:** `/mode` switches a channel into the ZZZ advisor. The model gets
  ZZZ tools, and data on the entities mentioned in the message is added to the
  prompt automatically (📦 in the footer); Cyrillic spellings and Ukrainian case
  forms are recognized. The mode can also match a bangboo to a team, and it
  warns about CN/West version differences and stale data. The database is local
  JSON under `data/zzz/`. It is not in the repository, generate it first with
  `python -m zzz.build_db`; `/zzz_reload` reloads it without a restart. `/mode` and
  `/zzz_reload` work on servers only and are for
  administrators.
- **Safety:** the LLM deliberately has no moderation tools. Banning, kicking and purging are
  slash commands that check Discord permissions.
- **Quota:** token usage of every request is written to the log
  (`LLM usage: prompt=…, completion=…`), and `/quota` shows the totals for the
  last day and 7 days.
- **Queueing:** each channel processes one request at a time, and the bot marks
  waiting ones with ⏳. A ⏳ with no reply means that the person writes more often
  than once per `USER_COOLDOWN_SECONDS` and the request was skipped. `LLM_MAX_CONCURRENCY` caps concurrent API requests
  across all channels.

## Configuration (.env)

| Variable | Default | What it does |
| --- | --- | --- |
| `DISCORD_TOKEN` | — | bot token (required) |
| `LONGCAT_API_KEY` | — | LongCat API key (required) |
| `LONGCAT_BASE_URL` | `https://api.longcat.chat/openai/v1` | OpenAI-compatible endpoint |
| `LONGCAT_MODEL` | `LongCat-2.0` | model identifier |
| `LONGCAT_MAX_TOKENS` | `2048` | max tokens per reply |
| `LONGCAT_TEMPERATURE` | `0.7` | 0–1 |
| `LONGCAT_THINKING` | `false` | `true`/`false`/empty (don't send the parameter) |
| `CHAT_HISTORY_TOKEN_LIMIT` | `24000` | how much history is sent with each request |
| `CHAT_MAX_TOOL_ITERATIONS` | `6` | cap on tool-loop steps |
| `LLM_MAX_CONCURRENCY` | `2` | concurrent requests to LongCat |
| `USER_COOLDOWN_SECONDS` | `5` | minimum pause between requests of one user (0 = no limit) |
| `CHAT_SYSTEM_PROMPT` | built-in | your own system prompt |
| `PERSONA_FILE` | `persona.toml` | file with the persona texts; if `persona.toml` is absent, built-in texts are used |
| `WEB_TOOLS_ENABLED` | `true` | wiki + web search as LLM tools |
| `EMBED_REPLIES` | `true` | replies as embeds |
| `FOOTER_STATS` | `true` | footer with tools/token stats |
| `REPLY_BUTTONS` | `true` | 🔁/🧹 buttons under a reply |
| `LANG_GUARD` | `false` | `true`/`false`: one more request when a reply comes back in Ukrainian |
| `GUILD_IDS` | — | server IDs for instant command sync |
| `WELCOME_CHANNEL_ID` | — | welcome-message channel (empty = disabled) |
| `LEVELS_ENABLED` | `true` | XP system |
| `DATABASE_PATH` / `LOG_LEVEL` / `LOG_FILE` | `bot.db` / `INFO` / `bot.log` | database file / log level / log file |

### Persona file

The seven service texts the model sees (style rules, the reminder at the end of the prompt, the
memory-reset marker, retry notes and ZZZ headers) have neutral Ukrainian
defaults in `persona.py`. To give the bot its own voice, copy
`persona.example.toml` to `persona.toml` and override any of the keys. The file
is gitignored, and without it the defaults apply. An unknown key, a stray
placeholder or a `PERSONA_FILE` path that doesn't exist stops the bot at startup
with a message that names the problem.

## Structure

```
longcat-discord-bot/
├── bot.py              # entry point: intents, cogs, sync, error handling
├── config.py           # .env loading
├── persona.py          # persona texts: built-in defaults + optional local file
├── database.py         # aiosqlite: history, reminders, warns, XP, channel modes
├── utils.py            # 2000-char splitter, fix_tables, time parsing, dice
├── llm/
│   ├── client.py       # async LongCat client: semaphore, backoff retries
│   ├── memory.py       # system prompt + token-based history trimming
│   └── tools.py        # tool schemas/registry (incl. web tools), agentic loop
├── zzz/
│   ├── db.py           # ZZZ database interface for the LLM (search/describe/auto_context/bangboo)
│   ├── tools.py        # ZZZ mode: prompt and tool schemas
│   └── build_db.py     # offline JSON database generator from hakushin (not needed at runtime)
├── cogs/
│   ├── chat.py          # LLM chat (mention/reply/DM), embeds/buttons, language guard, /reset, /context
│   ├── zzz.py            # /mode, /zzz_reload
│   ├── utility.py  moderation.py  fun.py
│   ├── polls.py  reminders.py  welcome.py  levels.py
└── tests/               # pytest: utils, database, memory, tools, zzz.db, zzz.build_db, chat, levels
```

## Testing

```
:: inside the activated .venv
pip install -r requirements-dev.txt
pytest -q
```

Network calls are mocked. The tests cover
`utils`, `database`, `llm.memory`, `llm.tools`, `zzz.db`, `zzz.build_db`,
`cogs.chat`, `cogs.levels`. No API key or real data needed.

## Troubleshooting

| Symptom | Cause / fix |
| --- | --- |
| `PrivilegedIntentsRequired` on startup | Enable MESSAGE CONTENT + SERVER MEMBERS in the Dev Portal → Bot tab |
| Slash commands don't show up | Set `GUILD_IDS` and restart the bot; reload the Discord client (Ctrl+R). Global sync takes up to 1 hour |
| Bot doesn't respond to replies without a ping | MESSAGE CONTENT INTENT isn't enabled |
| Garbled text in the Windows console | Display-only issue: the full log in `bot.log` is UTF-8. If needed, `set PYTHONIOENCODING=utf-8` |
| `LongCat API 401` | Wrong `LONGCAT_API_KEY` |
| Frequent 429s | Quota/rate limit: backoff retries are already built in; lower `LLM_MAX_CONCURRENCY`, check your quota on the platform |
| `LongCat API 400` mentioning `tools` | The model or endpoint has no function calling; set another model in `LONGCAT_MODEL` |
| Timeout/kick/ban "role too low" | Move the bot's role above the target's: Server Settings → Roles |
| Poll rejected | Discord limits: question ≤300 chars, 2–10 options ≤55 chars each, duration ≤768 hours |

## Changelog

Notable changes are tracked in [`CHANGELOG.md`](CHANGELOG.md).

## Ideas for later

- Reaction roles and auto-role for new members
- `/persona` — switch system prompts on the fly
- Export a channel's conversation to a file (for LongCat's feedback form)
- Daily backup of `bot.db` + curated ZZZ data

## License

[MIT](LICENSE)
