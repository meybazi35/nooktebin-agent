import unittest

from core.provider_runtime import classify_endpoint, evaluate_runtime_endpoint


class ProviderRuntimeTests(unittest.TestCase):
    def test_loopback_endpoint_is_local_and_allowed_without_credentials(self):
        spec = classify_endpoint("local-model", "http://127.0.0.1:1234/v1", "text")
        self.assertEqual(spec.cost_class, "local")
        decision = evaluate_runtime_endpoint("local-model", "http://127.0.0.1:1234/v1", "text")
        self.assertTrue(decision.allowed)

    def test_remote_endpoint_is_unknown_and_blocked(self):
        spec = classify_endpoint("remote-model", "https://api.example.com/v1", "text")
        self.assertEqual(spec.cost_class, "unknown")
        decision = evaluate_runtime_endpoint("remote-model", "https://api.example.com/v1", "text")
        self.assertFalse(decision.allowed)
        self.assertIn("not guaranteed free", decision.reason)

    def test_credentials_remain_blocked_by_default(self):
        decision = evaluate_runtime_endpoint(
            "local-model", "http://localhost:1234/v1", "text",
            requires_credentials=True,
        )
        self.assertFalse(decision.allowed)

    def test_plain_http_non_loopback_is_not_local(self):
        spec = classify_endpoint("unsafe", "http://192.168.1.20:1234/v1", "text")
        self.assertEqual(spec.cost_class, "unknown")


if __name__ == "__main__":
    unittest.main()
