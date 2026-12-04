# AGENTS.md — проект «бурмалда»

Персональный ИИ-ассистент. Python 3.11+, из внешних библиотек только `requests`. LLM-фреймворки (LangChain и т.п.) запрещены.

## Архитектура
Канал (CLI/Telegram) -> `handler(session_id, text)` -> `Agent.run()` -> `GatewayLLM` -> LiteLLM Proxy -> модель.

- `burmalda/agent.py` — цикл агента (tool calling). Не знает ни про каналы, ни про конкретные инструменты.
- `burmalda/llm.py` — единственное место, где вызывается модель, и только через шлюз. Прямые вызовы API OpenAI запрещены.
- `burmalda/tools/` — инструменты. Новый инструмент: `Tool(...)` + `registry.register()`, подключение в `__main__.build_agent`.
- `burmalda/channels/` — интерфейсы. Канал не содержит логики агента. Все каналы используют сессию `OWNER_SESSION`.
- `burmalda/sessions.py` — история диалога на диске (`data/sessions`), общая для каналов.
- `burmalda/memory/` — контракт долговременной памяти (реализации пока нет).
- `gateway/`, `docker-compose.yml` — LiteLLM Proxy + Postgres.

## Правила
- Ошибки инструментов возвращаются модели текстом, а не падают.
- Файловые инструменты работают только внутри `WORKSPACE`.
- Секреты только в `.env` (в git не попадает), пример — `.env.example`.
- Тесты не должны требовать ключей и сети: используйте `FakeLLM` (см. `tests/test_agent.py`).
- Проверка: `python -m unittest discover -s tests`.
- В интерфейсах название «бурмалда» должно быть на видном месте.
- Кодировка UTF-8; код должен работать на Windows (PowerShell 7+) и Linux.
