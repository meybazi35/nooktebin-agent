import json
import unittest
from unittest.mock import Mock, patch

from core.local_model_client import LocalModelClient, LocalModelError


class LocalModelClientTests(unittest.TestCase):
    def test_remote_endpoint_is_rejected(self):
        with self.assertRaises(ValueError):
            LocalModelClient("https://api.example.com/v1", "model")

    def test_local_endpoint_posts_without_authorization_header(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({
            "choices": [{"message": {"content": json.dumps({"hook": "A clear question"})}}]
        }).encode("utf-8")
        client = LocalModelClient("http://127.0.0.1:1234/v1", "local-model")
        with patch("core.local_model_client.urlopen", return_value=response) as mocked:
            result = client.complete_json("You are a specialist", {"topic": "test"})
        self.assertEqual(result, {"hook": "A clear question"})
        request = mocked.call_args.args[0]
        self.assertIsNone(request.get_header("Authorization"))
        self.assertTrue(request.full_url.endswith("/chat/completions"))

    def test_non_object_response_is_rejected(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({
            "choices": [{"message": {"content": json.dumps(["not", "an", "object"])}}]
        }).encode("utf-8")
        client = LocalModelClient("http://localhost:1234/v1", "local-model")
        with patch("core.local_model_client.urlopen", return_value=response):
            with self.assertRaises(LocalModelError):
                client.complete_json("You are a specialist", {})


if __name__ == "__main__":
    unittest.main()
