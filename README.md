# Telegram price list bot

A Telegram bot that answers customer questions from a shop's price list: it
greets people with `/start`, answers "how much is X" in Arabic or English,
sends the whole list with `/list`, and says plainly when it does not know a
product.

It runs by long polling, so it needs **no public URL and no tunnel** — just a
bot token. A webhook mode is included for hosts that already have HTTPS.

## Getting a token (the whole job, three lines)

1. Open Telegram, message **@BotFather**, send `/newbot`.
2. Give it a name and a username ending in `bot` (for example `NourPriceBot`).
3. Copy the token it prints and put it in your shell: `export TELEGRAM_BOT_TOKEN=123456:ABC...`

Then `python run_polling.py`. Nothing else to register, no verification, no
phone number.

## What works

- **Long polling** (`python run_polling.py`): asks Telegram for updates,
  answers them, keeps the offset so a restart does not re-answer old messages.
  A failed poll is reported and the loop keeps going instead of dying.
- **Webhook mode** (`python app.py`): `POST /telegram/webhook`, with an optional
  `X-Telegram-Bot-Api-Secret-Token` check. Point Telegram at it with
  `setWebhook`.
- **Commands**: `/start` (short welcome), `/help`, `/list` (sends the price
  list file as a document), and `/list@YourBot` with the bot suffix Telegram
  sometimes adds in groups.
- **Plain text questions** go through the same matching as the WhatsApp bot:
  Arabic normalisation, aliases and fuzzy matching, so "بكام الشاي",
  "coffee beans" and "cofee beens" all land on the right product.
- **Not-found fallback** that names real products from the list instead of
  guessing.
- **Price list import** from CSV or Excel, columns recognised in English or
  Arabic, through the upload screen at `/` (webhook mode) or the same
  `pricelist.pricing` functions in your own script.
- **Conversation log** in SQLite, so you can see what people asked.

## What needs a real token

- Anything at all reaching Telegram: without `TELEGRAM_BOT_TOKEN` the client
  runs in dry-run mode and returns the exact request it would have made. The
  tests use that path plus a recording transport, so they never touch the
  network.
- `/list` sends `data/price_list.csv` — the file is uploaded to Telegram as a
  document, so no public link is needed (unlike the WhatsApp version).
- Group privacy mode, rate limits and a bot avatar are Telegram account
  settings, not code; the README cannot set them for you.

## Run it

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt

export TELEGRAM_BOT_TOKEN=123456:ABC...     # from @BotFather
python run_polling.py                       # long polling, no public URL

# or, for a host with HTTPS:
export TELEGRAM_WEBHOOK_SECRET=choose-something
python app.py                               # http://127.0.0.1:5006
```

Upload a price list at `http://127.0.0.1:5006/`; it replaces the current list
and becomes the file `/list` sends.

## Tests

```bash
PYTHONPATH=. pytest -q
```

42 tests: matching (Arabic, English, aliases, typos, honest misses), intent and
reply text, the command handlers, long polling (offset, errors, loop), webhook
mode with and without the secret, CSV/Excel import, and the upload screen.

## Layout

```
pricelist/
  matcher.py     Arabic/English normalisation and fuzzy matching
  pricing.py     CSV/Excel import and price parsing
  intents.py     intent detection and reply text
  store.py       SQLite price list and message log
telegram_bot/
  client.py      Bot API client (sendMessage, sendDocument, getUpdates, setWebhook)
  handlers.py    /start, /help, /list and plain questions
  polling.py     long polling loop
  webhook.py     webhook mode blueprint
app.py           webhook-mode web app and price list upload
run_polling.py   the polling entry point
data/            sample price list, and the file /list sends
tests/
```

## A note on the shared code

`pricelist/` is the same matching, import and reply logic as
`whatsapp-price-bot`, kept in step by hand. A shared installable package would
mean a PyPI release or a git dependency on the other repository, and neither is
right for a client who clones one repo and wants it to run.

The shop in the sample data ("Nour Fresh Market") is invented sample data, not
a real business.
