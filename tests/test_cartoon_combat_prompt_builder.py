import unittest

from tools.cartoon_combat_engine import build_scene
from tools.cartoon_combat_prompt_builder import SAFE_NEGATIVE, build_shot_prompts


class CartoonCombatPromptBuilderTests(unittest.TestCase):
    def test_compiles_one_prompt_per_timeline_beat(self):
        plan = build_scene(["fire", "ice"], duration_seconds=12)
        result = build_shot_prompts(plan, project="meellitoon")
        self.assertEqual(len(result["shots"]), len(plan["timeline"]))
        self.assertEqual(result["project"], "MeelliToon")
        self.assertEqual(result["rendering_status"], "prompt_plan_only")
        self.assertTrue(result["human_review_required"])

    def test_applies_character_bible_without_changing_archetype_palette(self):
        plan = build_scene(["shadow", "lightning"])
        result = build_shot_prompts(
            plan, character_bible={"shadow": {"display_name": "Violet", "design_lock": "round mask"}}
        )
        shadow = result["shots"][0]["characters"][0]
        self.assertEqual(shadow["display_name"], "Violet")
        self.assertEqual(shadow["design_lock"], "round mask")
        self.assertEqual(shadow["palette"], ["deep purple", "violet", "magenta"])

    def test_includes_safety_negative_prompt(self):
        result = build_shot_prompts(build_scene(["fire", "ice"]))
        self.assertEqual(result["shots"][0]["negative_prompt"], SAFE_NEGATIVE)
        self.assertTrue(any("no blood" in item for item in SAFE_NEGATIVE))

    def test_rejects_non_plan_input(self):
        with self.assertRaises(ValueError):
            build_shot_prompts({"rendering_status": "rendered"})

    def test_rejects_invalid_character_bible(self):
        with self.assertRaises(ValueError):
            build_shot_prompts(build_scene(["fire", "ice"]), character_bible={"fire": "not-an-object"})


if __name__ == "__main__":
    unittest.main()
