"""Контракт интерфейса. Канал только принимает текст и показывает ответ; логики агента в нём нет."""
from __future__ import annotations

from typing import Callable, Protocol

# handler(session_id, текст пользователя) -> ответ агента
Handler = Callable[[str, str], str]

# Один владелец — одна сессия на все каналы, поэтому диалог переходит из Telegram в CLI.
OWNER_SESSION = "owner"


class Channel(Protocol):
    def run(self, handler: Handler) -> None: ...
