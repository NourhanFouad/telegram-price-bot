import pytest

from pricelist.store import Store
from telegram_bot.client import TelegramClient

SAMPLE = (
    "sku,name_en,name_ar,aliases,price,currency,unit,category\n"
    "COF-001,Coffee Beans 1kg,بن محمص ١ كيلو,coffee|بن,450.00,EGP,kg,Drinks\n"
    "TEA-010,Black Tea 500g,شاي اسود ٥٠٠ جرام,tea|شاي,95.50,EGP,pack,Drinks\n"
    "DAI-020,Full Cream Milk 1L,لبن كامل الدسم ١ لتر,milk|لبن,42.00,EGP,litre,Dairy\n"
)


class RecordingTransport:
    """Stands in for the Telegram API and records every call."""

    def __init__(self, responses=None):
        self.calls = []
        self.responses = responses or {}

    def __call__(self, token, method, payload, files):
        self.calls.append({"method": method, "payload": payload, "files": files or {}})
        return self.responses.get(method, {"ok": True, "result": {}})


@pytest.fixture
def price_list(tmp_path):
    from pricelist.pricing import parse_price_list

    path = tmp_path / "price_list.csv"
    path.write_text(SAMPLE, encoding="utf-8")
    products, _ = parse_price_list("price_list.csv", SAMPLE.encode())
    return path, products


@pytest.fixture
def store(tmp_path, price_list):
    path, products = price_list
    store = Store(tmp_path / "test.sqlite")
    store.replace_products(products)
    return store


@pytest.fixture
def transport():
    return RecordingTransport()


@pytest.fixture
def client(transport):
    return TelegramClient("test-token", transport=transport)


def update(text, chat_id=12345, update_id=1):
    return {
        "update_id": update_id,
        "message": {
            "message_id": update_id,
            "date": 1730000000,
            "chat": {"id": chat_id, "type": "private"},
            "from": {"id": chat_id, "first_name": "Demo"},
            "text": text,
        },
    }
