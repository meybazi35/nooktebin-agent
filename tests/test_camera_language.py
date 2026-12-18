import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from camera_language import get_camera_knowledge, describe_camera
from visual_agents.art_direction import run as run_art_direction
from visual_agents.storyboard import run as run_storyboard
from visual_agents.prompt_builder import run as run_prompt_builder


class CameraLanguageTests(unittest.TestCase):
    def test_curriculum_covers_framing_angles_moves_and_lenses(self):
        knowledge = get_camera_knowledge()
        self.assertIn("close_up", knowledge["shot_sizes"])
        self.assertIn("low_angle", knowledge["angles"])
        self.assertIn("orbit", knowledge["moves"])
        self.assertIn("telephoto", knowledge["lenses_and_focus"])
        self.assertTrue(any("180-degree" in rule for rule in knowledge["selection_rules"]))

    def test_camera_label_gets_actionable_direction(self):
        result = describe_camera("wide low_angle dolly_in")
        self.assertEqual(result["source_label"], "wide low_angle dolly_in")
        self.assertGreaterEqual(len(result["guidance"]), 3)

    def test_all_visual_specialists_receive_camera_language(self):
        script = {"payload": {"shot_list": [
            {"time":"0-3s","visual":"Establish the room","camera":"wide eye_level static"},
            {"time":"3-6s","visual":"Character reacts","camera":"medium close_up"},
            {"time":"6-9s","visual":"Reveal the object","camera":"low_angle dolly_in"},
            {"time":"9-12s","visual":"Show the group","camera":"two_shot tracking"}
        ], "script_text":[]}}
        art = run_art_direction({"brief":{"project":"Noktebin"}})
        board = run_storyboard({"script":script})
        prompt = run_prompt_builder({"art_direction":art,"storyboard":board})
        self.assertIn("camera_language", art["payload"])
        self.assertIn("camera_direction", board["payload"]["panels"][0])
        self.assertIn("CAMERA GRAMMAR", prompt["payload"]["prompt"])
        self.assertIn("180-degree line", prompt["payload"]["prompt"])
        self.assertEqual(prompt["payload"]["camera_curriculum_version"], "1.0")


if __name__ == "__main__":
    unittest.main()
