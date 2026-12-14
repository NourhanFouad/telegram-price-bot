"""Long polling: offset handling, error tolerance and the loop."""

from conftest import RecordingTransport, update
from telegram_bot.client import TelegramClient
from telegram_bot.polling import poll_once, run_forever


def test_poll_once_handles_updates_and_moves_the_offset(store, price_list):
    path, _ = price_list
    transport = RecordingTransport({"getUpdates": {"ok": True, "result": [
        update("/start", update_id=10), update("coffee price", update_id=11)]}})
    client = TelegramClient("token", transport=transport)
    result = poll_once(client, store, path, offset=None)
    assert result["handled"] == 2
    assert result["offset"] == 12
    assert result["error"] is None
    assert [c["method"] for c in transport.calls] == ["getUpdates", "sendMessage", "sendMessage"]


def test_poll_once_reports_an_api_error_without_crashing(store, price_list):
    path, _ = price_list
    transport = RecordingTransport({"getUpdates": {"ok": False, "body": "401 Unauthorized"}})
    client = TelegramClient("bad-token", transport=transport)
    result = poll_once(client, store, path)
    assert result["handled"] == 0
    assert "401" in result["error"]


def test_run_forever_stops_after_the_requested_number_of_loops(store, price_list):
    path, _ = price_list
    transport = RecordingTransport({"getUpdates": {"ok": True, "result": []}})
    client = TelegramClient("token", transport=transport)
    loops = run_forever(client, store, path, sleep=0, max_loops=3)
    assert loops == 3
    assert len([c for c in transport.calls if c["method"] == "getUpdates"]) == 3


def test_dry_run_client_never_calls_the_network(store, price_list):
    path, _ = price_list
    client = TelegramClient("")
    result = client.send_message(123, "hello")
    assert result["dry_run"] is True
    assert result["payload"]["text"] == "hello"
