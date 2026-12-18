import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from character_performance import get_character_performance_knowledge, describe_character_performance
from visual_agents.art_direction import run as run_art_direction
from visual_agents.storyboard import run as run_storyboard
from visual_agents.prompt_builder import run as run_prompt_builder

class CharacterPerformanceTests(unittest.TestCase):
    def test_all_core_modules_exist(self):
        k = get_character_performance_knowledge()
        for name in ("body_mechanics","facial_acting","gesture_acting","secondary_motion","lip_sync","timing_spacing","character_continuity","quality_checks"):
            self.assertIn(name, k)
        self.assertEqual(k["schema_version"], "1.0")

    def test_classifies_multimodal_character_performance(self):
        result = describe_character_performance("A smiling character waves, speaks, turns and hair follows")
        for module in ("facial_acting","gesture_acting","lip_sync","body_mechanics","secondary_motion"):
            self.assertIn(module, result["modules"])
        self.assertTrue(result["quality_checks"])

    def test_visual_agents_receive_character_performance_curriculum(self):
        art = run_art_direction({"brief": {"project": "Generic"}})
        self.assertIn("character_performance", art["payload"])
        script = {"payload": {"shot_list": [
            {"time":"0-3s","visual":"A smiling character waves and speaks","camera":"medium eye_level static"},
            {"time":"3-6s","visual":"The character turns and hair follows","camera":"close_up eye_level static"},
            {"time":"6-9s","visual":"The character jumps and lands","camera":"wide low_angle"},
            {"time":"9-12s","visual":"The character listens and nods","camera":"medium eye_level static"}
        ], "script_text": [{"time":"0-3s","dialogue":"Hello"}]}}
        board = run_storyboard({"script": script})
        self.assertIn("character_performance", board["payload"]["panels"][0])
        prompt = run_prompt_builder({"art_direction": art, "storyboard": board})
        self.assertIn("CHARACTER PERFORMANCE", prompt["payload"]["prompt"])
        self.assertEqual(prompt["payload"]["character_performance_curriculum_version"], "1.0")

    def test_fallback_is_useful_for_general_character_shot(self):
        result = describe_character_performance("A character waits")
        self.assertIn("body_mechanics", result["modules"])
        self.assertIn("facial_acting", result["modules"])

if __name__ == "__main__":
    unittest.main()
