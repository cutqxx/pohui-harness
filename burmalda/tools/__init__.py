"""Контракт инструментов. Новый инструмент = Tool + register() — ядро менять не нужно."""
from __future__ import annotations

import json
from dataclasses import dataclass
from typing import Any, Callable


@dataclass(frozen=True)
class Tool:
    name: str
    description: str
    parameters: dict[str, Any]  # JSON Schema объекта аргументов
    func: Callable[..., str]

    def spec(self) -> dict:
        """Описание в формате OpenAI tool calling."""
        return {
            "type": "function",
            "function": {
                "name": self.name,
                "description": self.description,
                "parameters": self.parameters,
            },
        }


class ToolRegistry:
    def __init__(self) -> None:
        self._tools: dict[str, Tool] = {}

    def register(self, tool: Tool) -> None:
        if tool.name in self._tools:
            raise ValueError(f"Инструмент уже зарегистрирован: {tool.name}")
        self._tools[tool.name] = tool

    def specs(self) -> list[dict]:
        return [t.spec() for t in self._tools.values()]

    def call(self, name: str, raw_arguments: str) -> str:
        """Выполняет инструмент. Ошибки возвращаются текстом, чтобы модель могла их исправить."""
        tool = self._tools.get(name)
        if tool is None:
            return f"ОШИБКА: неизвестный инструмент '{name}'"
        try:
            args = json.loads(raw_arguments or "{}")
        except json.JSONDecodeError as exc:
            return f"ОШИБКА: аргументы не являются корректным JSON: {exc}"
        try:
            return str(tool.func(**args))
        except Exception as exc:  # noqa: BLE001 — любая ошибка инструмента уходит модели
            return f"ОШИБКА: {type(exc).__name__}: {exc}"
