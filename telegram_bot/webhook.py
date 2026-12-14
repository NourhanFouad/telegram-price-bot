"""Webhook mode for hosts that have a public HTTPS URL."""

from flask import Blueprint, current_app, jsonify, request

from telegram_bot.handlers import handle_update

bp = Blueprint("telegram", __name__)


@bp.post("/telegram/webhook")
def webhook():
    secret = current_app.config.get("TELEGRAM_WEBHOOK_SECRET", "")
    if secret:
        header = request.headers.get("X-Telegram-Bot-Api-Secret-Token", "")
        if header != secret:
            return jsonify({"ok": False, "error": "bad secret token"}), 403
    update = request.get_json(silent=True) or {}
    handle_update(
        update,
        current_app.config["STORE"],
        current_app.config["CLIENT"],
        current_app.config["PRICE_LIST_PATH"],
    )
    return jsonify({"ok": True})
