import os
import sys
import unittest
from unittest.mock import patch

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "tools"))
from llm import LLMConfigurationError, _configuration


class FreeOnlyOmniRouteTests(unittest.TestCase):
    def _env(self, **values):
        env = {
            "NOKTEBIN_LLM_API_KEY": "test-token",
            "NOKTEBIN_LLM_MODEL": "oc/example-free-model",
            "NOKTEBIN_LLM_BASE_URL": "https://gateway.example/v1",
            "NOKTEBIN_LLM_FREE_ONLY": "true",
        }
        env.update(values)
        return patch.dict(os.environ, env, clear=True)

    def test_explicit_free_provider_is_allowed(self):
        with self._env():
            self.assertEqual(
                _configuration(),
                ("test-token", "oc/example-free-model", "https://gateway.example/v1"),
            )

    def test_paid_or_unqualified_model_is_rejected(self):
        for model in ("auto", "gpt-4o", "claude-sonnet", "some-model"):
            with self.subTest(model=model), self._env(NOKTEBIN_LLM_MODEL=model):
                with self.assertRaises(LLMConfigurationError):
                    _configuration()

    def test_free_only_requires_explicit_gateway(self):
        with self._env(NOKTEBIN_LLM_BASE_URL=""):
            with self.assertRaises(LLMConfigurationError):
                _configuration()

    def test_free_only_is_opt_in_for_non_workflow_local_use(self):
        with self._env(NOKTEBIN_LLM_FREE_ONLY="false", NOKTEBIN_LLM_MODEL="my-model"):
            self.assertEqual(_configuration()[1], "my-model")


if __name__ == "__main__":
    unittest.main()
