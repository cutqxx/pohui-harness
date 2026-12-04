"""Telegram-бот на чистом requests (long polling). Отвечает только владельцу."""
from __future__ import annotations

import time

import requests

from . import OWNER_SESSION, Handler

TG_LIMIT = 4000  # лимит Telegram — 4096 символов


class TelegramChannel:
    def __init__(self, token: str, owner_id: str, poll_timeout: int = 30):
        if not token or not owner_id:
            raise ValueError("Нужны TELEGRAM_BOT_TOKEN и TELEGRAM_OWNER_ID")
        self.api = f"https://api.telegram.org/bot{token}"
        self.owner_id = str(owner_id)
        self.poll_timeout = poll_timeout

    def _send(self, chat_id: str, text: str) -> None:
        for i in range(0, len(text) or 1, TG_LIMIT):
            requests.post(f"{self.api}/sendMessage",
                          json={"chat_id": chat_id, "text": text[i:i + TG_LIMIT] or "…"},
                          timeout=30)

    def run(self, handler: Handler) -> None:
        print("БУРМАЛДА: Telegram-бот запущен")
        offset = 0
        while True:
            try:
                resp = requests.get(f"{self.api}/getUpdates", timeout=self.poll_timeout + 10,
                                    params={"timeout": self.poll_timeout, "offset": offset})
                updates = resp.json().get("result", [])
            except (requests.RequestException, ValueError):
                time.sleep(3)
                continue
            for upd in updates:
                offset = upd["update_id"] + 1
                msg = upd.get("message") or {}
                chat_id = str(msg.get("chat", {}).get("id", ""))
                text = msg.get("text")
                if not text or chat_id != self.owner_id:
                    continue
                if text == "/start":
                    self._send(chat_id, "Бурмалда на связи.")
                    continue
                try:
                    self._send(chat_id, handler(OWNER_SESSION, text))
                except Exception as exc:  # noqa: BLE001
                    self._send(chat_id, f"Бурмалда: ошибка — {exc}")
