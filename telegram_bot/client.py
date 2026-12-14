"""A minimal Telegram Bot API client.

Every call goes through `call(method, payload, files)`, so tests can swap in a
recording transport and assert on the exact requests without touching the
network.
"""

import json
import mimetypes
import os
import urllib.error
import urllib.request
import uuid

API_ROOT = "https://api.telegram.org"


def urllib_transport(token, method, payload, files):
    url = f"{API_ROOT}/bot{token}/{method}"
    if files:
        boundary = uuid.uuid4().hex
        body = bytearray()
        for name, value in payload.items():
            body += f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"\r\n\r\n{value}\r\n".encode()
        for name, path in files.items():
            filename = os.path.basename(path)
            content_type = mimetypes.guess_type(filename)[0] or "application/octet-stream"
            body += (
                f"--{boundary}\r\nContent-Disposition: form-data; name=\"{name}\"; "
                f"filename=\"{filename}\"\r\nContent-Type: {content_type}\r\n\r\n"
            ).encode()
            body += open(path, "rb").read() + b"\r\n"
        body += f"--{boundary}--\r\n".encode()
        request = urllib.request.Request(
            url, data=bytes(body),
            headers={"Content-Type": f"multipart/form-data; boundary={boundary}"}, method="POST",
        )
    else:
        request = urllib.request.Request(
            url, data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"}, method="POST",
        )
    try:
        with urllib.request.urlopen(request, timeout=40) as response:
            return json.loads(response.read().decode("utf-8") or "{}")
    except urllib.error.HTTPError as error:
        return {"ok": False, "status": error.code, "body": error.read().decode("utf-8", "replace")}
    except urllib.error.URLError as error:
        return {"ok": False, "status": 0, "body": str(error)}


class TelegramClient:
    def __init__(self, token="", transport=None):
        self.token = token
        self.transport = transport or urllib_transport

    @property
    def live(self):
        return bool(self.token)

    def call(self, method, payload=None, files=None):
        payload = payload or {}
        if not self.live:
            return {"ok": False, "dry_run": True, "method": method, "payload": payload,
                    "files": list((files or {}).keys())}
        return self.transport(self.token, method, payload, files)

    def send_message(self, chat_id, text):
        return self.call("sendMessage", {"chat_id": chat_id, "text": text,
                                         "parse_mode": "Markdown", "disable_web_page_preview": True})

    def send_document(self, chat_id, path, caption=""):
        return self.call("sendDocument", {"chat_id": chat_id, "caption": caption},
                         files={"document": path})

    def get_updates(self, offset=None, timeout=30):
        payload = {"timeout": timeout, "allowed_updates": json.dumps(["message"])}
        if offset:
            payload["offset"] = offset
        return self.call("getUpdates", payload)

    def set_webhook(self, url, secret_token=""):
        payload = {"url": url}
        if secret_token:
            payload["secret_token"] = secret_token
        return self.call("setWebhook", payload)

    def delete_webhook(self):
        return self.call("deleteWebhook")
