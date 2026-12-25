import io
import json
import unittest
from unittest.mock import patch

import helium


class GoogleHelium(unittest.TestCase):
    def mocked_reply(self, **overrides):
        reply = {
            "model": helium.MODEL,
            "provider": helium.PROVIDER,
            "choices": [{"message": {"content": "Purple"}, "finish_reason": "stop"}],
            **overrides,
        }
        return io.BytesIO(json.dumps(reply).encode())

    def test_pinned_request(self):
        with patch.object(helium, "urlopen", return_value=self.mocked_reply()) as call:
            result = helium.answer("What colour?", "test-key")
        payload = json.loads(call.call_args.args[0].data)
        self.assertEqual(payload["model"], "google/gemini-helium")
        self.assertEqual(payload["provider"]["only"], ["google-ai-studio"])
        self.assertIs(payload["provider"]["allow_fallbacks"], False)
        self.assertNotIn("tools", payload)
        self.assertEqual(result["answer"], "Purple")

    def test_rejects_different_routes(self):
        for override in ({"model": "google/gemini-4-hydrogen"}, {"provider": "Google"}):
            with patch.object(
                helium, "urlopen", return_value=self.mocked_reply(**override)
            ):
                with self.assertRaisesRegex(ValueError, "different model or provider"):
                    helium.answer("What colour?", "test-key")
