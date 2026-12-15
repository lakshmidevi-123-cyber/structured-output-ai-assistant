import asyncio
import os
import sys
import unittest
from unittest.mock import patch

from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1]))

from chat_backend import (
    ChatError, ChatResult, ChatSession, ChatConfig, InterruptedStreamError,
    MissingCredentialError, normalize_result, select_provider, collect_stream,
)


from fixture_demo import FixtureProvider


class BackendTests(unittest.TestCase):
    def test_provider_selector_accepts_known_and_rejects_unknown(self):
        self.assertEqual(select_provider("mock").name, "mock")
        with self.assertRaisesRegex(ChatError, "Unknown provider"):
            select_provider("not-a-provider")

    def test_missing_credentials_fail_before_network(self):
        with patch.dict(os.environ, {}, clear=True), patch("chat_backend._post_json") as post:
            with self.assertRaises(MissingCredentialError):
                select_provider("openai")
            with self.assertRaises(MissingCredentialError):
                select_provider("gemini")
            post.assert_not_called()

    def test_fixture_valid_empty_and_exception_responses(self):
        valid = ChatSession(FixtureProvider("valid_text")).send("Where is my request?")
        empty = ChatSession(FixtureProvider("empty_text")).send("Any update?")
        broken = ChatSession(FixtureProvider("exception"))
        self.assertEqual(valid.text, "Your request is in the mock queue.")
        self.assertEqual(empty.text, "The provider returned an empty response.")
        with self.assertRaisesRegex(ChatError, "Fixture provider is unavailable"):
            broken.send("Check the fixture")

    def test_two_conversations_remain_separate(self):
        first, second = ChatSession(select_provider("mock")), ChatSession(select_provider("mock"))
        first.send("first secret phrase")
        second.send("second separate phrase")
        self.assertIn("first secret phrase", str(first.conversation.messages))
        self.assertNotIn("second separate phrase", str(first.conversation.messages))
        self.assertIn("second separate phrase", str(second.conversation.messages))
        self.assertNotIn("first secret phrase", str(second.conversation.messages))

    def test_empty_input_is_a_handled_error(self):
        with self.assertRaisesRegex(ChatError, "cannot be empty"):
            ChatSession(select_provider("mock")).send("  ")

    def test_stream_chunks_combine_and_interruption_is_handled(self):
        self.assertEqual(asyncio.run(collect_stream()), "First second third.")
        with self.assertRaises(InterruptedStreamError):
            asyncio.run(collect_stream(interrupt_after=2))


if __name__ == "__main__":
    unittest.main()
