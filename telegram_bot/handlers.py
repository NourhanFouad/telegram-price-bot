"""Turning a Telegram update into a reply.

Commands are handled first (/start, /list, /help), everything else goes to the
same price-list reply logic the WhatsApp bot uses.
"""

from pricelist import intents

WELCOME = (
    "*Welcome to Nour Fresh Market.*\n"
    "Send me a product name and I will tell you the price.\n"
    "/list sends the whole price list as a file."
)

HELP = (
    "Send a product name, in Arabic or English, and I will answer with its price.\n"
    "/list - the full price list as a file\n"
    "/start - this welcome again"
)

LIST_CAPTION = "Our full price list. Prices are in EGP."


def is_command(text, name):
    if not text or not text.startswith("/"):
        return False
    head = text.split()[0][1:].split("@")[0].lower()
    return head == name


def handle_update(update, store, client, price_list_path):
    """Answer one Telegram update. Returns a list of the calls it made."""
    message = (update or {}).get("message") or (update or {}).get("edited_message") or {}
    chat = message.get("chat") or {}
    chat_id = chat.get("id")
    text = (message.get("text") or "").strip()
    if chat_id is None:
        return []

    store.log(chat_id, "in", text)
    calls = []

    if not text:
        reply = "I can only read text messages for now. Send a product name and I will check the price."
        client.send_message(chat_id, reply)
        store.log(chat_id, "out", reply)
        return [{"kind": "text", "body": reply}]

    if is_command(text, "start"):
        client.send_message(chat_id, WELCOME)
        store.log(chat_id, "out", WELCOME)
        return [{"kind": "text", "body": WELCOME}]

    if is_command(text, "help"):
        client.send_message(chat_id, HELP)
        store.log(chat_id, "out", HELP)
        return [{"kind": "text", "body": HELP}]

    if is_command(text, "list"):
        if price_list_path and price_list_path.exists():
            client.send_document(chat_id, str(price_list_path), LIST_CAPTION)
            store.log(chat_id, "out", LIST_CAPTION, kind="document")
            return [{"kind": "document", "body": LIST_CAPTION}]
        reply = "No price list has been uploaded yet. Ask me for a product price instead."
        client.send_message(chat_id, reply)
        store.log(chat_id, "out", reply)
        return [{"kind": "text", "body": reply}]

    replies = intents.compose(text, store.products(),
                              price_list=str(price_list_path) if price_list_path else None)
    for reply in replies:
        if reply["kind"] == "document":
            # A text message cannot carry the file, so send it as a document.
            client.send_document(chat_id, str(price_list_path), reply["body"])
        else:
            client.send_message(chat_id, reply["body"])
        store.log(chat_id, "out", reply["body"], kind=reply["kind"])
        calls.append(reply)
    return calls
