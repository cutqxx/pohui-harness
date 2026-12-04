"""Клиент LLM. Все вызовы моделей идут ТОЛЬКО через шлюз (LiteLLM Proxy), в обход — нельзя."""
from __future__ import annotations

from typing import Any, Protocol

import requests


class LLMError(RuntimeError):
    pass


class LLM(Protocol):
    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        """Возвращает сообщение ассистента (dict с content и/или tool_calls)."""


class GatewayLLM:
    """OpenAI-совместимый /v1/chat/completions через шлюз, на чистом requests."""

    def __init__(self, base_url: str, api_key: str, model: str, timeout: float = 120.0):
        self.url = f"{base_url.rstrip('/')}/v1/chat/completions"
        self.api_key = api_key
        self.model = model
        self.timeout = timeout

    def chat(self, messages: list[dict], tools: list[dict] | None = None) -> dict:
        payload: dict[str, Any] = {"model": self.model, "messages": messages}
        if tools:
            payload["tools"] = tools
        try:
            resp = requests.post(
                self.url,
                json=payload,
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=self.timeout,
            )
        except requests.RequestException as exc:
            raise LLMError(f"Шлюз недоступен ({self.url}): {exc}") from exc
        if resp.status_code != 200:
            raise LLMError(f"Шлюз вернул {resp.status_code}: {resp.text[:500]}")
        return resp.json()["choices"][0]["message"]
