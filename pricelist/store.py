"""A small SQLite store for the price list and the messages we answered."""

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    sku TEXT NOT NULL DEFAULT '',
    name_en TEXT NOT NULL,
    name_ar TEXT NOT NULL DEFAULT '',
    aliases TEXT NOT NULL DEFAULT '',
    price_cents INTEGER NOT NULL,
    currency TEXT NOT NULL DEFAULT 'EGP',
    unit TEXT NOT NULL DEFAULT 'piece',
    category TEXT NOT NULL DEFAULT '',
    is_active INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS messages (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    chat_id TEXT NOT NULL,
    direction TEXT NOT NULL,
    body TEXT NOT NULL DEFAULT '',
    kind TEXT NOT NULL DEFAULT 'text',
    created_at TEXT NOT NULL DEFAULT (datetime('now'))
);
"""


class Store:
    def __init__(self, path):
        self.path = str(path)
        Path(self.path).parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.executescript(SCHEMA)

    def connect(self):
        connection = sqlite3.connect(self.path)
        connection.row_factory = sqlite3.Row
        return connection

    def replace_products(self, products):
        with self.connect() as db:
            db.execute("DELETE FROM products")
            db.executemany(
                "INSERT INTO products (sku, name_en, name_ar, aliases, price_cents, currency, unit, category) "
                "VALUES (:sku, :name_en, :name_ar, :aliases, :price_cents, :currency, :unit, :category)",
                products,
            )

    def products(self):
        with self.connect() as db:
            rows = db.execute("SELECT * FROM products WHERE is_active = 1 ORDER BY name_en").fetchall()
        return [dict(row) for row in rows]

    def log(self, chat_id, direction, body, kind="text"):
        with self.connect() as db:
            db.execute(
                "INSERT INTO messages (chat_id, direction, body, kind) VALUES (?, ?, ?, ?)",
                (str(chat_id), direction, body, kind),
            )

    def messages(self, chat_id):
        with self.connect() as db:
            rows = db.execute(
                "SELECT * FROM messages WHERE chat_id = ? ORDER BY id", (str(chat_id),)
            ).fetchall()
        return [dict(row) for row in rows]
