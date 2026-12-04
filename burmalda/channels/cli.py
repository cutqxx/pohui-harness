"""CLI-интерфейс."""
from __future__ import annotations

import sys

from . import OWNER_SESSION, Handler

BANNER = "=== БУРМАЛДА === (выход: /exit)"


class CliChannel:
    def run(self, handler: Handler) -> None:
        # Windows-консоль по умолчанию может быть не в UTF-8
        for stream in (sys.stdout, sys.stdin):
            if hasattr(stream, "reconfigure"):
                stream.reconfigure(encoding="utf-8")
        print(BANNER)
        while True:
            try:
                text = input("вы> ").strip()
            except (EOFError, KeyboardInterrupt):
                print()
                return
            if text in ("/exit", "/quit"):
                return
            if not text:
                continue
            try:
                print(f"бурмалда> {handler(OWNER_SESSION, text)}")
            except Exception as exc:  # noqa: BLE001 — не роняем CLI из-за ошибки шлюза
                print(f"бурмалда> [ошибка] {exc}")
