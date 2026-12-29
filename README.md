# LUX DROP — starter project

This is a starter Telegram Mini App, not a hosted/finished public service.
It includes:
- Telegram bot `/start` with a Web App launch button
- FastAPI backend and SQLite user profiles
- Telegram Web App `initData` verification on the backend
- Mini App interface with Home, Race, Cow, Cases, Inventory, Profile
- Race lane-dodging mini-game and a simple Cow tap game
- Daily fixed virtual reward (1 non-redeemable point)
- 30 case catalog entries with fixed, disclosed rewards

Safety/design scope:
- Points and items are virtual, non-transferable, and have no cash value.
- No deposits, betting, paid random rewards, cash-outs, or gambling mechanics.
- Case entries are catalog/collection items with fixed rewards, not paid chance boxes.
- Telegram Stars payments are intentionally not wired into this starter.

## 1. Install

Python 3.11+ is recommended.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## 2. Configure

Copy `.env.example` to `.env` and set:
- `BOT_TOKEN` — token from BotFather (keep it private)
- `WEBAPP_URL` — public HTTPS URL where the Mini App is hosted
- `BOT_USERNAME` — username without @

Do not paste your token into source code or send it in chat.

## 3. Run locally

For local interface testing:

```bash
uvicorn app:app --reload --host 127.0.0.1 --port 8000
```

Open `http://127.0.0.1:8000` in a browser. Outside Telegram, the app runs in demo mode.
Telegram's Web App button requires a public HTTPS URL. Deploy the app to a host that supports
Python/FastAPI, set `WEBAPP_URL`, then run the bot separately:

```bash
python bot.py
```

Set the same `BOT_TOKEN` and `WEBAPP_URL` for both processes.

## 4. BotFather

- `/mybots` → choose LUX DROP → Bot Settings → Menu Button
- Set the menu button URL to your public `WEBAPP_URL`
- You can also launch it using the `/start` button created by `bot.py`

## 5. Important

This project is a prototype. Before public launch, add rate limits, monitoring, backups,
privacy policy, terms, abuse handling, and hosting secrets management. Never expose `.env`.
