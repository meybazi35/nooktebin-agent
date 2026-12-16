import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from studio.engine import StudioEngine
from studio.provider import OpenAICompatibleProvider, ProviderConfigurationError, ProviderRequestError
from studio.store import StudioStore


class ProviderTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.store = StudioStore(Path(self.temp.name) / "provider-test.sqlite3")

    def tearDown(self):
        self.temp.cleanup()

    def test_plain_json_response(self):
        result = OpenAICompatibleProvider._decode_response({
            "choices":[{"message":{"content":'{"content":"پاسخ","intent":"critique"}'}}]
        })
        self.assertEqual(result["intent"], "critique")

    def test_fenced_json_response(self):
        result = OpenAICompatibleProvider._decode_response({
            "choices":[{"message":{"content":"```json\n{\"content\":\"پاسخ\"}\n```"}}]
        })
        self.assertEqual(result["content"], "پاسخ")

    def test_requires_credentials_and_secure_endpoint(self):
        missing = OpenAICompatibleProvider(api_key="", model="model")
        with self.assertRaises(ProviderConfigurationError):
            missing.complete("system", {})
        insecure = OpenAICompatibleProvider(api_key="not-real", model="model",
                                             base_url="http://provider.example/v1")
        with self.assertRaises(ProviderConfigurationError):
            insecure.complete("system", {})

    def test_provider_failure_does_not_report_success(self):
        class BrokenProvider:
            enabled = True
            def complete(self, system_prompt, payload):
                raise ProviderRequestError("Provider returned HTTP 429")
        engine = StudioEngine(self.store, BrokenProvider(), max_rounds=1)
        project_id = engine.create_project("provider error check")
        result = engine.deliberate(project_id)
        self.assertEqual(result["status"], "provider_error")
        self.assertEqual(result["messages"], [])
        self.assertIn("429", result["state"]["provider_error"])


if __name__ == "__main__":
    unittest.main()
