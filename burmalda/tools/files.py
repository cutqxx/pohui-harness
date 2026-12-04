"""Файловые инструменты. Доступ ограничен рабочей папкой (workspace)."""
from __future__ import annotations

from pathlib import Path

from . import Tool, ToolRegistry

MAX_READ_CHARS = 20_000


def _resolve(root: Path, rel: str) -> Path:
    path = (root / rel).resolve()
    if path != root and root not in path.parents:
        raise PermissionError(f"Путь вне рабочей папки: {rel}")
    return path


def register_file_tools(registry: ToolRegistry, root: Path) -> None:
    root = root.resolve()

    def read_file(path: str) -> str:
        text = _resolve(root, path).read_text(encoding="utf-8", errors="replace")
        if len(text) > MAX_READ_CHARS:
            return text[:MAX_READ_CHARS] + f"\n...[обрезано, всего {len(text)} символов]"
        return text

    def list_dir(path: str = ".") -> str:
        target = _resolve(root, path)
        entries = sorted(target.iterdir(), key=lambda p: (p.is_file(), p.name))
        return "\n".join(e.name + ("/" if e.is_dir() else "") for e in entries) or "(пусто)"

    registry.register(Tool(
        name="read_file",
        description="Прочитать текстовый файл из рабочей папки.",
        parameters={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Относительный путь"}},
            "required": ["path"],
        },
        func=read_file,
    ))
    registry.register(Tool(
        name="list_dir",
        description="Показать содержимое каталога рабочей папки (папки помечены /).",
        parameters={
            "type": "object",
            "properties": {"path": {"type": "string", "description": "Относительный путь, по умолчанию '.'"}},
        },
        func=list_dir,
    ))
