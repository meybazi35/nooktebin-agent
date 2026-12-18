import unittest

from tools.cartoon_combat_match_planner import build_match


class CartoonCombatMatchPlannerTests(unittest.TestCase):
    def test_two_vs_two_match(self):
        plan = build_match(["fire", "shadow"], ["ice", "lightning"], 35, winner="fire")
        self.assertEqual(len(plan["teams"]["team_a"]), 2)
        self.assertEqual(len(plan["teams"]["team_b"]), 2)
        finale = plan["timeline"][-1]
        self.assertEqual(finale["finisher"]["character"], "fire")
        self.assertIn("unharmed", finale["finisher"]["resolution"])

    def test_no_finisher_without_explicit_winner(self):
        plan = build_match(["fire"], ["ice"])
        self.assertNotIn("finisher", plan["timeline"][-1])

    def test_rejects_duplicate_team_member(self):
        with self.assertRaises(ValueError):
            build_match(["fire"], ["fire"])

    def test_rejects_unknown_winner(self):
        with self.assertRaises(ValueError):
            build_match(["fire"], ["ice"], winner="shadow")

    def test_rejects_oversized_team(self):
        with self.assertRaises(ValueError):
            build_match(["fire", "shadow", "ice", "lightning"], ["ice"])

    def test_rejects_duration_outside_limits(self):
        with self.assertRaises(ValueError):
            build_match(["fire"], ["ice"], duration_seconds=5)


if __name__ == "__main__":
    unittest.main()
