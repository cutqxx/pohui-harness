"""Контракт долговременной памяти. Реализация (векторный поиск и др.) — отдельная задача."""
from __future__ import annotations

from typing import Protocol


class Memory(Protocol):
    def add(self, text: str, metadata: dict | None = None) -> None: ...

    def search(self, query: str, limit: int = 5) -> list[str]: ...
