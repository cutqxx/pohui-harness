"""Точка входа: python -m burmalda cli | telegram"""
from __future__ import annotations

import sys

from .agent import Agent
from .channels.cli import CliChannel
from .channels.telegram import TelegramChannel
from .config import Settings
from .llm import GatewayLLM
from .sessions import SessionStore
from .tools import ToolRegistry
from .tools.files import register_file_tools


def build_agent(settings: Settings) -> Agent:
    tools = ToolRegistry()
    register_file_tools(tools, settings.workspace)
    llm = GatewayLLM(settings.gateway_url, settings.gateway_api_key, settings.model)
    return Agent(llm, tools)


def main(argv: list[str]) -> int:
    mode = argv[1] if len(argv) > 1 else "cli"
    settings = Settings.from_env()
    agent = build_agent(settings)
    store = SessionStore(settings.data_dir)

    def handler(session_id: str, text: str) -> str:
        return agent.run(store.get(session_id), text)

    if mode == "cli":
        CliChannel().run(handler)
    elif mode == "telegram":
        TelegramChannel(settings.telegram_token, settings.telegram_owner_id).run(handler)
    else:
        print("Использование: python -m burmalda [cli|telegram]")
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
