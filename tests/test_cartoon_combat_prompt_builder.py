import unittest

from tools.cartoon_combat_engine import build_scene
from tools.cartoon_combat_match_planner import build_match
from tools.cartoon_combat_prompt_builder import (
    SAFE_NEGATIVE, build_match_prompt_plan, build_shot_prompts,
)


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

    def test_compiles_multi_team_match_and_filters_active_participants(self):
        plan = build_match(["fire", "ice"], ["shadow", "lightning"], duration_seconds=28)
        result = build_shot_prompts(plan, project="noktebin")
        active = next(item for item in result["shots"] if item["beat"] == "alternating_flourish")
        self.assertEqual({item["archetype"] for item in active["characters"]},
                         {"fire", "ice", "shadow", "lightning"})
        self.assertEqual(active["characters"][0]["team"], "team_a")
        self.assertEqual(active["characters"][2]["team"], "team_b")
        self.assertEqual(result["project"], "Noktebin")

    def test_preserves_explicit_winner_finisher_in_final_shot(self):
        plan = build_match(["fire"], ["ice"], duration_seconds=21, winner="ice")
        result = build_shot_prompts(plan)
        finale = result["shots"][-1]
        self.assertEqual(finale["finisher"]["character"], "ice")
        self.assertEqual(finale["finisher"]["effect"], "crystal_confetti_release")
        self.assertIn("Explicit harmless finale", finale["prompt"])
        self.assertIn("unharmed", finale["prompt"])

    def test_does_not_invent_winner_when_match_has_none(self):
        plan = build_match(["shadow"], ["lightning"], duration_seconds=21)
        result = build_shot_prompts(plan)
        finale = result["shots"][-1]
        self.assertIsNone(finale["finisher"])
        self.assertEqual(finale["finisher_options"], [])
        self.assertNotIn("Explicit harmless finale", finale["prompt"])

    def test_preserves_scene_finisher_options_without_selecting_one(self):
        plan = build_scene(["fire", "ice"])
        finale = next(item for item in build_shot_prompts(plan)["shots"]
                      if item["beat"] == "finisher_reveal")
        self.assertEqual(len(finale["finisher_options"]), 2)
        self.assertIsNone(finale["finisher"])
        self.assertIn("do not imply a winner", finale["prompt"])

    def test_one_call_pipeline_returns_match_and_shot_plans(self):
        result = build_match_prompt_plan(
            ["fire", "ice"], ["shadow"], duration_seconds=24,
            winner="fire", project="meellitoon",
            character_bible={"fire": {"design_lock": "gold shoulder emblem"}},
        )
        self.assertEqual(result["project"], "MeelliToon")
        self.assertEqual(result["match_plan"]["winner"], "fire")
        self.assertEqual(len(result["shots"]), 7)
        finale = result["shots"][-1]
        self.assertEqual(finale["finisher"]["character"], "fire")
        self.assertEqual(finale["characters"][0]["design_lock"], "gold shoulder emblem")

    def test_preserves_team_screen_sides_and_shot_continuity(self):
        plan = build_match(["fire"], ["ice"], duration_seconds=21)
        shots = build_shot_prompts(plan)["shots"]
        self.assertEqual(shots[0]["characters"][0]["screen_side"], "left")
        self.assertEqual(shots[0]["characters"][1]["screen_side"], "right")
        self.assertIsNone(shots[0]["previous_shot_index"])
        self.assertEqual(shots[1]["previous_shot_index"], shots[0]["index"])
        self.assertIn("Match the previous shot", shots[1]["continuity_instruction"])

    def test_rejects_non_plan_input(self):
        with self.assertRaises(ValueError):
            build_shot_prompts({"rendering_status": "rendered"})

    def test_rejects_invalid_character_bible(self):
        with self.assertRaises(ValueError):
            build_shot_prompts(build_scene(["fire", "ice"]), character_bible={"fire": "not-an-object"})


if __name__ == "__main__":
    unittest.main()
