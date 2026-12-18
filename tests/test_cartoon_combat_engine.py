import unittest

from tools.cartoon_combat_engine import (
    ARCHETYPES, SAFE_BEATS, build_scene, get_archetypes,
)


class CartoonCombatEngineTests(unittest.TestCase):
    def test_archetypes_are_copy_safe(self):
        data = get_archetypes()
        data["fire"]["palette"].append("changed")
        self.assertNotIn("changed", ARCHETYPES["fire"]["palette"])

    def test_builds_multi_character_scene(self):
        plan = build_scene(["fire", "ice"], duration_seconds=20)
        self.assertEqual(plan["rendering_status"], "plan_only")
        self.assertEqual(len(plan["characters"]), 2)
        self.assertAlmostEqual(sum(x["duration_seconds"] for x in plan["timeline"]), 20)
        finisher = next(x for x in plan["timeline"] if x["beat"] == "finisher_reveal")
        self.assertEqual({x["character"] for x in finisher["finisher_options"]}, {"fire", "ice"})

    def test_rejects_single_character(self):
        with self.assertRaises(ValueError):
            build_scene(["fire"])

    def test_rejects_unknown_character(self):
        with self.assertRaises(ValueError):
            build_scene(["fire", "borrowed_game_character"])

    def test_rejects_unsafe_or_unknown_beat(self):
        with self.assertRaises(ValueError):
            build_scene(["fire", "ice"], beats=["fatality"])

    def test_rejects_invalid_camera(self):
        with self.assertRaises(ValueError):
            build_scene(["fire", "ice"], camera_plan=["weapon_closeup"])

    def test_rejects_excessive_duration(self):
        with self.assertRaises(ValueError):
            build_scene(["fire", "ice"], duration_seconds=121)

    def test_all_default_beats_are_allowlisted(self):
        plan = build_scene(["shadow", "lightning"])
        self.assertTrue(all(item["beat"] in SAFE_BEATS for item in plan["timeline"]))


if __name__ == "__main__":
    unittest.main()
