"""Commands and plain questions, through the real handler."""

from conftest import update
from telegram_bot.handlers import handle_update


def test_start_sends_the_welcome(client, store, transport, price_list):
    path, _ = price_list
    handle_update(update("/start"), store, client, path)
    assert transport.calls[0]["method"] == "sendMessage"
    assert "Welcome" in transport.calls[0]["payload"]["text"]


def test_list_sends_the_file_as_a_document(client, store, transport, price_list):
    path, _ = price_list
    handle_update(update("/list"), store, client, path)
    call = transport.calls[0]
    assert call["method"] == "sendDocument"
    assert call["files"]["document"].endswith("price_list.csv")
    assert "price list" in call["payload"]["caption"].lower()


def test_price_question_answers_from_the_list(client, store, transport, price_list):
    path, _ = price_list
    handle_update(update("how much is coffee beans"), store, client, path)
    text = transport.calls[0]["payload"]["text"]
    assert "Coffee Beans 1kg" in text
    assert "450" in text


def test_arabic_question_answers(client, store, transport, price_list):
    path, _ = price_list
    handle_update(update("بكام الشاي"), store, client, path)
    assert "Black Tea 500g" in transport.calls[0]["payload"]["text"]


def test_unknown_product_gets_the_fallback(client, store, transport, price_list):
    path, _ = price_list
    handle_update(update("do you have saffron?"), store, client, path)
    text = transport.calls[0]["payload"]["text"]
    assert "could not find" in text
    assert "saffron" in text


def test_command_with_a_bot_suffix_still_works(client, store, transport, price_list):
    path, _ = price_list
    handle_update(update("/list@NourPriceBot"), store, client, path)
    assert transport.calls[0]["method"] == "sendDocument"


def test_non_text_message_gets_a_polite_answer(client, store, transport, price_list):
    path, _ = price_list
    handle_update({"update_id": 9, "message": {"chat": {"id": 1}, "photo": [{"file_id": "x"}]}},
                  store, client, path)
    assert "only read text" in transport.calls[0]["payload"]["text"]


def test_conversation_is_logged(client, store, transport, price_list):
    path, _ = price_list
    handle_update(update("Hello", chat_id=777), store, client, path)
    logged = store.messages(777)
    assert [row["direction"] for row in logged] == ["in", "out"]


def test_update_without_a_chat_is_ignored(client, store, price_list):
    path, _ = price_list
    assert handle_update({"update_id": 1}, store, client, path) == []
