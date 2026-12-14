"""Long polling: no public URL, no webhook, no tunnel.

`python run_polling.py` asks Telegram for updates, answers them and repeats.
The offset is kept in memory and in the store's log, so a restart does not
re-answer messages Telegram still holds.
"""

import time

from telegram_bot.client import TelegramClient
from telegram_bot.handlers import handle_update


def poll_once(client, store, price_list_path, offset=None, timeout=25):
    response = client.get_updates(offset=offset, timeout=timeout)
    if not response.get("ok"):
        return {"handled": 0, "offset": offset, "error": response.get("body") or response}
    updates = response.get("result") or []
    handled = 0
    next_offset = offset
    for update in updates:
        update_id = update.get("update_id")
        if update_id is not None:
            next_offset = max(next_offset or 0, update_id + 1)
        handle_update(update, store, client, price_list_path)
        handled += 1
    return {"handled": handled, "offset": next_offset, "error": None}


def run_forever(client, store, price_list_path, timeout=25, sleep=1.0, max_loops=None):
    offset = None
    loops = 0
    while True:
        result = poll_once(client, store, price_list_path, offset=offset, timeout=timeout)
        if result["offset"] is not None:
            offset = result["offset"]
        loops += 1
        if max_loops is not None and loops >= max_loops:
            return loops
        time.sleep(sleep)
