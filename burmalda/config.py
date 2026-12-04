"""Настройки из переменных окружения и файла .env (без внешних библиотек)."""
from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def load_env(path: str | Path = ".env") -> None:
    """Читает KEY=VALUE из файла в os.environ; уже заданные переменные не перезаписывает."""
    p = Path(path)
    if not p.is_file():
        return
    for line in p.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        os.environ.setdefault(key.strip(), value.strip().strip('"').strip("'"))


@dataclass(frozen=True)
class Settings:
    gateway_url: str
    gateway_api_key: str
    model: str
    workspace: Path
    data_dir: Path
    telegram_token: str
    telegram_owner_id: str

    @classmethod
    def from_env(cls) -> "Settings":
        load_env()
        env = os.environ
        return cls(
            gateway_url=env.get("GATEWAY_URL", "http://localhost:4000").rstrip("/"),
            gateway_api_key=env.get("GATEWAY_API_KEY", ""),
            model=env.get("MODEL", "main"),
            workspace=Path(env.get("WORKSPACE", ".")).resolve(),
            data_dir=Path(env.get("DATA_DIR", "data")).resolve(),
            telegram_token=env.get("TELEGRAM_BOT_TOKEN", ""),
            telegram_owner_id=env.get("TELEGRAM_OWNER_ID", ""),
        )
