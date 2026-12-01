# Channel Auto Caption

A Telegram bot that automatically applies a saved caption and/or inline URL button to videos, documents and audio posted in channels.

Captions support Markdown and dynamic placeholders.

## Commands

- `/start` — show help.
- `/set_cap -1001234567890 Your caption` — set a channel caption.
- `/rmv_cap -1001234567890` — remove the saved caption.
- `/set_btn -1001234567890 Button name | https://t.me/channel` — set a URL button.
- `/rmv_btn -1001234567890` — remove the saved button.

The bot must be an administrator in the target channel with permission to edit messages. Remove an existing caption or button before setting its replacement.

## Dynamic caption variables

Available for all supported media: `{filename}`, `{ext}`, `{mime_type}`.

Video: `{width}`, `{height}`, `{duration}`.

Audio: `{title}`, `{artist}`, `{duration}`.

Unavailable metadata is replaced with an empty value.

## Configuration

Set these environment variables:

- `BOT_TOKEN` — token from BotFather.
- `API_ID` and `API_HASH` — from https://my.telegram.org.
- `DATABASE_URL` — optional database connection URL.

Supported databases:

- MongoDB: `mongodb+srv://...` or `mongodb://...` (uses PyMongo).
- PostgreSQL: `postgresql://...` or `postgres://...`.
- SQLite: defaults to `sqlite:///channel_autocaption.db` when no URL is supplied.

For MongoDB, the database name in the URI is used. If the URI has no database name, `MONGO_DB_NAME` is used (default: `channel_autocaption`).

## Run locally

```bash
pip install -r requirements.txt
python bot.py
```
