import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import llm


class LocalLLMConfigurationTests(unittest.TestCase):
    def test_loopback_model_needs_no_api_key(self):
        env = {
            "NOKTEBIN_LLM_BASE_URL": "http://127.0.0.1:1234/v1",
            "NOKTEBIN_LLM_MODEL": "local-model",
        }
        with patch.dict("os.environ", env, clear=True):
            self.assertTrue(llm.is_enabled())
            config = llm._configuration()
        self.assertEqual(config, ("", "local-model", "http://127.0.0.1:1234/v1"))

    def test_remote_endpoint_without_key_is_disabled(self):
        env = {
            "NOKTEBIN_LLM_BASE_URL": "https://api.example.com/v1",
            "NOKTEBIN_LLM_MODEL": "remote-model",
        }
        with patch.dict("os.environ", env, clear=True):
            self.assertFalse(llm.is_enabled())
            self.assertIsNone(llm._configuration())

    def test_remote_endpoint_with_key_is_detected_but_pipeline_policy_must_gate_it(self):
        env = {
            "NOKTEBIN_LLM_BASE_URL": "https://api.example.com/v1",
            "NOKTEBIN_LLM_MODEL": "remote-model",
            "NOKTEBIN_LLM_API_KEY": "test-key",
        }
        with patch.dict("os.environ", env, clear=True):
            self.assertTrue(llm.is_enabled())
            self.assertEqual(llm._configuration()[0], "test-key")


if __name__ == "__main__":
    unittest.main()
