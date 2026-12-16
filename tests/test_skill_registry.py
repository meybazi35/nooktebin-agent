import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from skill_registry import TASK_PROFILES, SkillRegistryError, load_task_skills, required_skill_ids


class SkillRegistryTests(unittest.TestCase):
    def test_all_profiles_load_every_required_skill(self):
        for task_type, expected in TASK_PROFILES.items():
            with self.subTest(task_type=task_type):
                records, instructions = load_task_skills(task_type)
                self.assertEqual(tuple(item["skill_id"] for item in records), expected)
                self.assertTrue(all(item["status"] == "loaded" for item in records))
                self.assertTrue(all(len(item["content_sha256"]) == 64 for item in records))
                self.assertTrue(instructions)

    def test_unknown_task_fails_closed(self):
        with self.assertRaises(SkillRegistryError):
            required_skill_ids("made-up-task")

    def test_video_render_profile_contains_independent_gates(self):
        required = set(required_skill_ids("video-render"))
        self.assertIn("motion-design-director", required)
        self.assertIn("persian-audio-qa", required)
        self.assertIn("independent-video-qa", required)
        self.assertIn("agent-watchdog", required)


if __name__ == "__main__":
    unittest.main()
