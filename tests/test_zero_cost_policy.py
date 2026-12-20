import unittest

from core.cost_policy import ProviderSpec, ZeroCostPolicy, evaluate_all


class ZeroCostPolicyTests(unittest.TestCase):
    def setUp(self):
        self.policy = ZeroCostPolicy()

    def provider(self, cost_class, **kwargs):
        return ProviderSpec(
            provider_id="test-provider",
            capabilities=("text",),
            cost_class=cost_class,
            **kwargs,
        )

    def test_local_provider_is_allowed(self):
        result = self.policy.evaluate(self.provider("local"))
        self.assertTrue(result.allowed)

    def test_guaranteed_free_provider_is_allowed(self):
        result = self.policy.evaluate(self.provider("free"))
        self.assertTrue(result.allowed)

    def test_freemium_provider_is_blocked(self):
        result = self.policy.evaluate(self.provider("freemium"))
        self.assertFalse(result.allowed)
        self.assertIn("not guaranteed free", result.reason)

    def test_paid_and_unknown_providers_are_blocked(self):
        for cost in ("paid", "unknown"):
            with self.subTest(cost=cost):
                self.assertFalse(self.policy.evaluate(self.provider(cost)).allowed)

    def test_network_and_credentials_can_be_disabled(self):
        network_provider = self.provider("free", requires_network=True)
        credential_provider = self.provider("local", requires_credentials=True)
        restricted = ZeroCostPolicy(allow_network=False, allow_credentials=False)
        self.assertFalse(restricted.evaluate(network_provider).allowed)
        self.assertFalse(restricted.evaluate(credential_provider).allowed)

    def test_evaluate_all_preserves_order(self):
        results = evaluate_all([
            self.provider("local"),
            self.provider("paid"),
            self.provider("free"),
        ])
        self.assertEqual([r.allowed for r in results], [True, False, True])

    def test_empty_capabilities_rejected(self):
        with self.assertRaises(ValueError):
            ProviderSpec("bad", (), "local")


if __name__ == "__main__":
    unittest.main()
