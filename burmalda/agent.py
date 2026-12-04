"""Базовый цикл агента с нативным tool calling."""
from __future__ import annotations

from .llm import LLM
from .sessions import Session
from .tools import ToolRegistry

SYSTEM_PROMPT = (
    "Ты — «бурмалда», персональный ИИ-ассистент владельца. "
    "Отвечай кратко и по делу. Для работы с файлами и системой используй доступные инструменты."
)


class Agent:
    def __init__(self, llm: LLM, tools: ToolRegistry, system_prompt: str = SYSTEM_PROMPT,
                 max_steps: int = 10):
        self.llm = llm
        self.tools = tools
        self.system_prompt = system_prompt
        self.max_steps = max_steps

    def run(self, session: Session, user_text: str) -> str:
        """Один ход: сообщение пользователя -> (вызовы инструментов)* -> финальный ответ."""
        if not session.messages:
            session.messages.append({"role": "system", "content": self.system_prompt})
        session.messages.append({"role": "user", "content": user_text})

        for _ in range(self.max_steps):
            reply = self.llm.chat(session.messages, self.tools.specs())
            session.messages.append(reply)
            calls = reply.get("tool_calls")
            if not calls:
                session.save()
                return reply.get("content") or ""
            for call in calls:
                fn = call["function"]
                result = self.tools.call(fn["name"], fn.get("arguments", ""))
                session.messages.append(
                    {"role": "tool", "tool_call_id": call["id"], "content": result}
                )

        session.save()
        return f"Остановился: превышен лимит шагов ({self.max_steps})."
