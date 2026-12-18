import unittest

from tools.cartoon_combat_engine import build_scene
from tools.cartoon_combat_match_planner import build_match
from tools.cartoon_combat_prompt_builder import build_shot_prompts
from tools.cartoon_combat_plan_auditor import audit_shot_plan


class CartoonCombatPlanAuditorTests(unittest.TestCase):
    def test_accepts_well_formed_scene_plan(self):
        plan = build_shot_prompts(build_scene(["fire", "ice"], duration_seconds=12))
        result = audit_shot_plan(plan)
        self.assertEqual(result["status"], "structurally_valid")
        self.assertEqual(result["shot_count"], len(plan["shots"]))
        self.assertFalse(result["semantic_visual_quality_checked"])

    def test_accepts_team_sides_and_explicit_safe_finisher(self):
        plan = build_shot_prompts(
            build_match(["fire"], ["ice"], duration_seconds=21, winner="ice")
        )
        result = audit_shot_plan(plan)
        self.assertEqual(result["status"], "structurally_valid")

    def test_blocks_broken_previous_shot_reference(self):
        plan = build_shot_prompts(build_scene(["fire", "ice"]))
        plan["shots"][1]["previous_shot_index"] = 999
        result = audit_shot_plan(plan)
        self.assertEqual(result["status"], "blocked")
        self.assertTrue(any("previous_shot_index" in item for item in result["errors"]))

    def test_blocks_timeline_overlap(self):
        plan = build_shot_prompts(build_scene(["fire", "ice"]))
        plan["shots"][1]["start_seconds"] = 0
        result = audit_shot_plan(plan)
        self.assertEqual(result["status"], "blocked")
        self.assertTrue(any("overlaps" in item for item in result["errors"]))

    def test_blocks_unapproved_finisher(self):
        plan = build_shot_prompts(
            build_match(["fire"], ["ice"], duration_seconds=21, winner="ice")
        )
        plan["shots"][-1]["finisher"]["effect"] = "unsafe_effect"
        result = audit_shot_plan(plan)
        self.assertEqual(result["status"], "blocked")
        self.assertTrue(any("unapproved finisher" in item for item in result["errors"]))

    def test_rejects_non_prompt_plan(self):
        self.assertEqual(audit_shot_plan({})["status"], "blocked")


if __name__ == "__main__":
    unittest.main()
