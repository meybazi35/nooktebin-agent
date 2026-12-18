import unittest

from tools.cartoon_combat_engine import build_scene
from tools.cartoon_combat_match_planner import build_match
from tools.cartoon_combat_prompt_builder import build_shot_prompts
from tools.cartoon_combat_shot_exporter import export_shot_package


class CartoonCombatShotExporterTests(unittest.TestCase):
    def test_exports_portable_shots_and_timeline(self):
        plan = build_shot_prompts(build_scene(["fire", "ice"], duration_seconds=12))
        package = export_shot_package(plan, {"aspect_ratio": "9:16", "frame_rate": 24})
        self.assertEqual(package["package_type"], "provider_neutral_animation_shot_package")
        self.assertEqual(package["rendering_status"], "not_rendered")
        self.assertEqual(package["delivery_defaults"]["aspect_ratio"], "9:16")
        self.assertEqual(package["delivery_defaults"]["frame_rate"], 24)
        self.assertEqual(package["timeline"]["shot_count"], len(plan["shots"]))
        self.assertEqual(package["shots"][0]["shot_id"], "shot-001")
        self.assertIsNone(package["shots"][0]["continuity"]["previous_shot_id"])
        self.assertEqual(package["structural_audit"]["status"], "structurally_valid")

    def test_preserves_team_sides_and_harmless_finisher(self):
        plan = build_shot_prompts(
            build_match(["fire"], ["ice"], duration_seconds=21, winner="ice")
        )
        package = export_shot_package(plan)
        first_cast = package["shots"][0]["cast"]
        self.assertEqual(first_cast[0]["screen_side"], "left")
        self.assertEqual(first_cast[1]["screen_side"], "right")
        finale = package["shots"][-1]
        self.assertEqual(finale["finale"]["selected_finisher"]["character"], "ice")
        self.assertTrue(finale["finale"]["all_characters_unharmed"])

    def test_blocks_invalid_plan(self):
        plan = build_shot_prompts(build_scene(["fire", "ice"]))
        plan["shots"][1]["start_seconds"] = 0
        with self.assertRaises(ValueError):
            export_shot_package(plan)

    def test_rejects_bad_delivery_overrides(self):
        plan = build_shot_prompts(build_scene(["fire", "ice"]))
        with self.assertRaises(ValueError):
            export_shot_package(plan, ["not", "an", "object"])
        with self.assertRaises(ValueError):
            export_shot_package(plan, {"aspect_ratio": ""})


if __name__ == "__main__":
    unittest.main()
