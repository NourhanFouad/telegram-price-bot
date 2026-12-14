"""Webhook mode and the price list upload."""

from app import create_app
from conftest import RecordingTransport, update


def make_app(tmp_path, price_list, transport):
    path, products = price_list
    from pricelist.store import Store
    from telegram_bot.client import TelegramClient

    store = Store(tmp_path / "web.sqlite")
    store.replace_products(products)
    app = create_app({
        "TESTING": True,
        "DATABASE": str(tmp_path / "web.sqlite"),
        "TELEGRAM_WEBHOOK_SECRET": "s3cret",
        "PRICE_LIST_PATH": path,
        "CLIENT": TelegramClient("token", transport=transport),
        "STORE": store,
    })
    return app


def test_webhook_answers_a_message(tmp_path, price_list, transport):
    app = make_app(tmp_path, price_list, transport)
    client = app.test_client()
    response = client.post("/telegram/webhook", json=update("how much is milk"),
                           headers={"X-Telegram-Bot-Api-Secret-Token": "s3cret"})
    assert response.status_code == 200
    assert "Full Cream Milk" in transport.calls[0]["payload"]["text"]


def test_webhook_refuses_a_wrong_secret(tmp_path, price_list, transport):
    app = make_app(tmp_path, price_list, transport)
    client = app.test_client()
    response = client.post("/telegram/webhook", json=update("hello"),
                           headers={"X-Telegram-Bot-Api-Secret-Token": "nope"})
    assert response.status_code == 403
    assert transport.calls == []


def test_upload_replaces_the_price_list(tmp_path, price_list, transport):
    app = make_app(tmp_path, price_list, transport)
    client = app.test_client()
    csv_bytes = b"name,price\nSaffron 1g,900\n"
    response = client.post("/price-list", data={"file": (__import__("io").BytesIO(csv_bytes), "new.csv")},
                           content_type="multipart/form-data", follow_redirects=True)
    assert b"Imported 1 products" in response.data
    products = app.config["STORE"].products()
    assert products[0]["name_en"] == "Saffron 1g"


def test_index_page_shows_the_loaded_products(tmp_path, price_list, transport):
    app = make_app(tmp_path, price_list, transport)
    page = app.test_client().get("/").data
    assert b"Coffee Beans 1kg" in page
