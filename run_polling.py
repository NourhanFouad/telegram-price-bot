"""Start the bot with long polling: python run_polling.py

Needs TELEGRAM_BOT_TOKEN in the environment. No public URL required.
"""

import os
from pathlib import Path

from pricelist.store import Store
from telegram_bot.client import TelegramClient
from telegram_bot.polling import run_forever

BASE = Path(__file__).parent


def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN", "").strip()
    if not token:
        raise SystemExit(
            "Set TELEGRAM_BOT_TOKEN first. Get one from @BotFather: /newbot, pick a name, "
            "copy the token it prints."
        )
    store = Store(os.environ.get("DATABASE", str(BASE / "instance" / "pricebot.sqlite")))
    price_list = Path(os.environ.get("PRICE_LIST_PATH", BASE / "data" / "price_list.csv"))
    client = TelegramClient(token)
    print("Polling Telegram. Press Ctrl+C to stop.")
    run_forever(client, store, price_list)


if __name__ == "__main__":
    main()
