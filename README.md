<div align="center">
    <img width="1392" height="752" alt="wide-github-social-banner-16-9" src="https://github.com/user-attachments/assets/c750807e-a5a3-4e51-8481-510f5d069786" />
    <h3><b>Telegram Bot Base</b></h3>
    <p>A clean async Telegram bot base. Async, sqlite, i18n, CF proxy, ruff.</p>
</div>

<br><br>

# ＃ Features
+ Python 3.15 style with `from __future__ import annotations`, async source, ruff clean
+ pyTelegramBotAPI `AsyncTeleBot`
+ sqlite storage with a small active-record ORM, tables are auto-migrated
+ `User` model and a small `KeyValue` cache with optional TTL
+ i18n: en, fa, ru, tr, so. `/language`
+ inline keyboards with `pack`/`unpack` callback data and the 64-byte check
+ MarkdownV2 escape, `safe_edit`, `typing`, `split_message` helpers
+ CloudFlare worker proxy for restricted countries
+ auto-updater for systemd, OpenRC and runit
+ `.env` only, no `token.txt` file
+ example handler that shows the pattern: command, callback, database

<br><br>

# ＃ Quickstart
Requires Python 3.10+, git, and pip.

```bash
git clone https://github.com/Kourva/tg-bot-base
cd tg-bot-base

python3 -m venv .venv

# Windows: .venv\Scripts\activate
source .venv/bin/activate

pip install -r requirements.txt

cp .env.example .env
```

Set `BOT_TOKEN` in `.env` (from @BotFather). `ADMIN_ID` is optional.

Run it:

```bash
python src/main.py
```

### Environment variables

| Variable | Default | What it does |
|---|---|---|
| `BOT_TOKEN` | none | Bot token from @BotFather. Required |
| `ADMIN_ID` | none | Telegram ID of the admin |
| `DATABASE_PATH` | `src/database/` | SQLite file path. A folder gets `bot.db` inside it |
| `DEFAULT_LANGUAGE` | `en` | Language when Telegram sends no supported language code |
| `PROXY_URL` | none | CloudFlare worker URL |
| `PROXY_SECRET` | none | 64-character shared secret for the worker |

<br><br>

# ＃ Add a new command
The example file `src/bot/handlers/example.py` shows the full pattern:

1. Copy `src/bot/handlers/example.py` to a new file in `src/bot/handlers/`.
2. Write your function that takes `bot: AsyncTeleBot` and registers handlers inside it.
3. Export the function in `src/bot/handlers/__init__.py`.
4. Call the function in `src/bot/register.py`.

Add your texts to every file in `src/i18n/locales/`. Add tables as `Model` classes in `src/database/models.py` and list them in `MODELS`.

<br><br>

# ＃ Proxy for restricted countries
Two options. Use whichever fits your setup.

### CloudFlare worker
Deploy the worker from [Kourva/cloudflare-workers](https://github.com/Kourva/cloudflare-workers), then point the bot at it in `.env`:

```env
PROXY_URL=https://your-worker.workers.dev
PROXY_SECRET=your-shared-secret
```

`PROXY_SECRET` must be 64 characters and must match the secret in the worker. When both values are valid, the bot sends its Telegram API traffic through the worker. Leave them empty to talk to Telegram directly.

### Tor via proxychains
Use TOR as a proxy with `proxychains` to bypass Telegram filtering. Start Tor first, then:

```bash
proxychains -q python src/main.py
```

Renew your Tor identity and IP address when requests get blocked:

```bash
sudo pkill -HUP tor
```

Check that Tor works:

```bash
proxychains curl https://check.torproject.org/api/ip
```

<br><br>

# ＃ Run as a service & auto-update
`scripts/install.sh` installs the bot as a service and sets up a daily auto-update. It supports systemd, OpenRC and runit, and picks whichever is present.

```bash
sudo ./scripts/install.sh
```

What it does:
- creates `.venv` (if missing) and installs `requirements.txt`
- writes service config to `/etc/default/tg-bot`
- installs and starts the service (default name `tg-bot`)
- schedules the updater. A systemd timer at 04:00, or a cron entry in `/etc/cron.d/tg-bot-update` for OpenRC and runit

Set your own repository in `REPO_URL` before you install. Change the defaults in `scripts/install.sh` and `scripts/update.sh`, or pass them as environment variables:

```bash
sudo SERVICE_NAME=mybot REPO_URL=https://github.com/you/mybot.git BRANCH=main ./scripts/install.sh
```

Updates are handled by `scripts/update.sh`. It keeps `.env`, `.venv` and the database, pulls the latest code (`git fetch` + `--ff-only` merge, or a fresh clone + rsync when there is no `.git`), reinstalls requirements and restarts the service.

<br><br>

# ＃ Project layout
```
src/
  main.py           async entry: initialize, database.setup, register, polling
  config.py         .env loader -> global_config
  init.py           AsyncTeleBot + CloudFlare worker proxy
  logger.py         colored logger
  database/         async sqlite wrapper, Model ORM, models (User, KeyValue)
  i18n/             JSON locales and translator
  telegram/         keyboards, MarkdownV2, safe_edit, filters
  bot/
    register.py     registers one handler module per feature
    menus.py        inline menus and welcome text
    handlers/       start, help, language, example
    utils/          user storage, checks
scripts/            install.sh, update.sh
```

<br><br>

# ＃ AI prompt
Copy this prompt into your AI assistant together with the repository:

```text
This repository is an async Telegram bot base. Read the code first, then follow this layout and style exactly.

Layout:
- src/main.py starts the bot: initialize(), database.setup(), register(bot), polling.
- src/config.py loads .env into global_config.
- src/init.py builds AsyncTeleBot and sets the CloudFlare worker proxy.
- src/logger.py gives the logger.
- src/database/ has sqlite.py (async wrapper), model.py (Model ORM), models.py (User, KeyValue, and the MODELS tuple).
- src/i18n/core.py loads JSON catalogs from src/i18n/locales/ and translates dotted keys.
- src/telegram/ has keyboards (inline, pack, unpack), formatting (safe_edit, safe_delete, split_message, typing), markdown escape helpers, filters.
- src/bot/register.py calls every handler function.
- src/bot/menus.py builds inline menus and welcome text.
- src/bot/handlers/ has one file per feature: start.py, help.py, language.py, example.py.
- src/bot/utils/ has storage.py (get_user, translate) and checks.py (is_sudo).

Rules:
- One feature per handler file. Write a function def x_command(bot: AsyncTeleBot) that registers its message handlers and callback handlers inside.
- Export the function in src/bot/handlers/__init__.py and call it in src/bot/register.py.
- Build callback buttons with pack(...) and read call.callback_data with unpack(...). Keep callback data under 64 bytes.
- Put every user-facing text in src/i18n/locales/*.json and use t("key", name=...) in handlers. Add the key to all locales: en, fa, ru, tr, so.
- Access the database only through Model classes in src/database/models.py (create, get, filter, update, delete, save). List new models in MODELS.
- Use safe_edit to edit messages, typing for slow work, and telegram.markdown.escape or the markdown helpers for MarkdownV2 text. Always set parse_mode="MarkdownV2" when you use MarkdownV2.
- Keep everything async. Keep the code ruff clean (E4, E7, E9, F, I, line length 120).
- Do not hardcode tokens or secrets and do not add token files. Read settings from .env through config.py.

Feature to build:
<describe your command, buttons, texts and database fields here>
```

<br><br>

# ＃ <3
Thanks for starring the project! :star:
