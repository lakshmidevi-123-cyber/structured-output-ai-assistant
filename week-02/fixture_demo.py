"""Show the user-facing result for each saved provider response fixture."""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from chat_backend import ChatError, ChatResult, ChatSession, normalize_result


class FixtureProvider:
    name = "fixture"

    def __init__(self, name: str):
        self.data = json.loads((Path(__file__).parent / "fixtures" / "provider_responses.json").read_text(encoding="utf-8"))[name]

    def complete(self, messages):
        if "error" in self.data:
            raise ChatError(self.data["error"])
        return normalize_result(self.name, self.data.get("text"), "MOCK FIXTURE (no network call)")


if __name__ == "__main__":
    for case in ("valid_text", "empty_text", "exception"):
        session = ChatSession(FixtureProvider(case))
        try:
            result: ChatResult = session.send("Could you check my request?")
            print(f"{case}: Assistant [{result.mode}]: {result.text}")
        except ChatError as exc:
            print(f"{case}: [chat error] {exc}")
