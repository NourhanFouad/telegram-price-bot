"""The webhook-mode web app, and the price list upload screen.

Polling mode does not need this process at all; run_polling.py is enough.
"""

import os
from pathlib import Path

from flask import Flask, flash, redirect, render_template, request, url_for

from pricelist.pricing import parse_price_list
from pricelist.store import Store
from telegram_bot.client import TelegramClient
from telegram_bot.webhook import bp as telegram_bp

BASE = Path(__file__).parent
PRICE_LIST_PATH = Path(os.environ.get("PRICE_LIST_PATH", BASE / "data" / "price_list.csv"))


def create_app(config=None):
    app = Flask(__name__, instance_relative_config=True)
    app.config.from_mapping(
        SECRET_KEY=os.environ.get("SECRET_KEY", "demo-key-not-for-production"),
        DATABASE=os.environ.get("DATABASE", str(Path(app.instance_path) / "pricebot.sqlite")),
        TELEGRAM_BOT_TOKEN=os.environ.get("TELEGRAM_BOT_TOKEN", ""),
        TELEGRAM_WEBHOOK_SECRET=os.environ.get("TELEGRAM_WEBHOOK_SECRET", ""),
        PRICE_LIST_PATH=PRICE_LIST_PATH,
    )
    if config:
        app.config.update(config)
    os.makedirs(app.instance_path, exist_ok=True)

    store = app.config.get("STORE") or Store(app.config["DATABASE"])
    app.config["STORE"] = store
    app.config.setdefault("CLIENT", TelegramClient(app.config["TELEGRAM_BOT_TOKEN"]))
    app.register_blueprint(telegram_bp)

    @app.get("/")
    def index():
        return render_template(
            "index.html",
            products=store.products(),
            live=app.config["CLIENT"].live,
            price_list=app.config["PRICE_LIST_PATH"],
        )

    @app.post("/price-list")
    def upload():
        upload_file = request.files.get("file")
        if upload_file is None or not upload_file.filename:
            flash("Choose a CSV or Excel file first.", "error")
            return redirect(url_for("index"))
        try:
            products, skipped = parse_price_list(upload_file.filename, upload_file.read())
        except ValueError as error:
            flash(str(error), "error")
            return redirect(url_for("index"))
        if not products:
            flash("No usable rows in that file.", "error")
            return redirect(url_for("index"))
        store.replace_products(products)
        app.config["PRICE_LIST_PATH"].parent.mkdir(parents=True, exist_ok=True)
        app.config["PRICE_LIST_PATH"].write_text(
            "sku,name_en,name_ar,aliases,price,currency,unit,category\n"
            + "\n".join(
                f"{p['sku']},{p['name_en']},{p['name_ar']},{p['aliases']},"
                f"{p['price_cents'] / 100:.2f},{p['currency']},{p['unit']},{p['category']}"
                for p in products
            ),
            encoding="utf-8",
        )
        flash(f"Imported {len(products)} products, skipped {skipped}.", "success")
        return redirect(url_for("index"))

    @app.get("/health")
    def health():
        return {"status": "ok", "products": len(store.products())}

    return app


if __name__ == "__main__":
    create_app().run(host="127.0.0.1", port=5006)
