"""Сессии диалога. Хранятся на диске, поэтому CLI и Telegram продолжают один и тот же диалог."""
from __future__ import annotations

import json
from pathlib import Path


class Session:
    def __init__(self, session_id: str, path: Path):
        self.id = session_id
        self._path = path
        self.messages: list[dict] = []
        if path.is_file():
            self.messages = json.loads(path.read_text(encoding="utf-8"))

    def save(self) -> None:
        self._path.parent.mkdir(parents=True, exist_ok=True)
        self._path.write_text(
            json.dumps(self.messages, ensure_ascii=False, indent=1), encoding="utf-8"
        )


class SessionStore:
    def __init__(self, data_dir: Path):
        self._dir = data_dir / "sessions"

    def get(self, session_id: str) -> Session:
        return Session(session_id, self._dir / f"{session_id}.json")
