import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from character_performance import get_character_performance_knowledge, describe_character_performance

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

    def test_fallback_is_useful_for_general_character_shot(self):
        result = describe_character_performance("A character waits")
        self.assertIn("body_mechanics", result["modules"])
        self.assertIn("facial_acting", result["modules"])

if __name__ == "__main__":
    unittest.main()
