import os
import unittest
from unittest.mock import patch

import ai_provider


class AIProviderTests(unittest.TestCase):
    def tearDown(self):
        ai_provider._host_planner = None

    def test_chatgpt_bridge_is_host_injected(self):
        ai_provider.register_chatgpt_bridge(
            lambda goal, context, frames: {"cuts": []})
        with patch.dict(os.environ, {"EDITOR_AI_PROVIDER": "chatgpt"}):
            self.assertEqual(ai_provider._plan("goal", {}, ()), {"cuts": []})

    def test_chatgpt_without_host_bridge_fails_clearly(self):
        with patch.dict(os.environ, {"EDITOR_AI_PROVIDER": "chatgpt"}):
            with self.assertRaisesRegex(RuntimeError, "ChatGPT bridge is not connected"):
                ai_provider._plan("goal", {}, ())

    def test_unknown_provider_is_rejected(self):
        with patch.dict(os.environ, {"EDITOR_AI_PROVIDER": "unknown"}):
            with self.assertRaisesRegex(ValueError, "Unsupported"):
                ai_provider._plan("goal", {}, ())

    def test_named_account_requires_credentials(self):
        env = {"EDITOR_AI_PROVIDER": "account:muse"}
        with patch.dict(os.environ, env, clear=False):
            for key in ("EDITOR_AI_ACCOUNT_MUSE_API_KEY",
                        "EDITOR_AI_ACCOUNT_MUSE_MODEL",
                        "EDITOR_AI_ACCOUNT_MUSE_URL"):
                os.environ.pop(key, None)
            with self.assertRaisesRegex(RuntimeError, "API key and model"):
                ai_provider._plan("goal", {}, ())


if __name__ == "__main__":
    unittest.main()
