import json
import tempfile
import unittest
from pathlib import Path

from burmalda.agent import Agent
from burmalda.sessions import SessionStore
from burmalda.tools import ToolRegistry
from burmalda.tools.files import register_file_tools


class FakeLLM:
    """Отдаёт заранее заданные ответы — тесты не требуют ключа и сети."""

    def __init__(self, replies):
        self.replies = list(replies)
        self.seen = []

    def chat(self, messages, tools=None):
        self.seen.append(list(messages))
        return self.replies.pop(0)


def tool_call(name, args, call_id="c1"):
    return {"role": "assistant", "content": None, "tool_calls": [
        {"id": call_id, "type": "function",
         "function": {"name": name, "arguments": json.dumps(args)}}]}


class AgentLoopTest(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        (self.tmp / "hello.txt").write_text("привет из файла", encoding="utf-8")
        self.tools = ToolRegistry()
        register_file_tools(self.tools, self.tmp)
        self.store = SessionStore(self.tmp / "data")

    def test_tool_call_then_answer(self):
        llm = FakeLLM([tool_call("read_file", {"path": "hello.txt"}),
                       {"role": "assistant", "content": "В файле: привет из файла"}])
        answer = Agent(llm, self.tools).run(self.store.get("s"), "прочитай hello.txt")
        self.assertEqual(answer, "В файле: привет из файла")
        tool_msg = [m for m in llm.seen[1] if m["role"] == "tool"][0]
        self.assertEqual(tool_msg["content"], "привет из файла")

    def test_path_outside_workspace_is_refused(self):
        out = self.tools.call("read_file", json.dumps({"path": "../secret"}))
        self.assertIn("вне рабочей папки", out)

    def test_unknown_tool_returns_error_text(self):
        self.assertIn("неизвестный", self.tools.call("nope", "{}"))

    def test_step_limit(self):
        llm = FakeLLM([tool_call("list_dir", {}, f"c{i}") for i in range(3)])
        answer = Agent(llm, self.tools, max_steps=3).run(self.store.get("s"), "цикл")
        self.assertIn("лимит шагов", answer)

    def test_session_persists_between_calls(self):
        llm = FakeLLM([{"role": "assistant", "content": "1"}, {"role": "assistant", "content": "2"}])
        agent = Agent(llm, self.tools)
        agent.run(self.store.get("owner"), "первое")
        agent.run(self.store.get("owner"), "второе")  # новый объект Session читает файл
        roles = [m["role"] for m in llm.seen[1]]
        self.assertEqual(roles, ["system", "user", "assistant", "user"])


if __name__ == "__main__":
    unittest.main()
