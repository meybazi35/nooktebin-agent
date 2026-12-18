import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from action_motion import get_action_knowledge, describe_action
from visual_agents.storyboard import run as run_storyboard
from visual_agents.prompt_builder import run as run_prompt_builder
from visual_agents.art_direction import run as run_art_direction

class ActionMotionTests(unittest.TestCase):
    def test_library_has_motion_phases_and_families(self):
        knowledge = get_action_knowledge()
        self.assertEqual(knowledge["schema_version"], "1.0")
        self.assertIn("anticipation", knowledge["principles"])
        self.assertIn("team_choreography", knowledge["action_families"])
        self.assertAlmostEqual(sum(x["share"] for x in knowledge["timing_beats"]), 1.0)

    def test_describe_action_classifies_fantasy_and_team_beats(self):
        result = describe_action("ninja sword jump and team combo")
        self.assertIn("fantasy_weapon_performance", result["families"])
        self.assertIn("locomotion", result["families"])
        self.assertIn("team_choreography", result["families"])
        self.assertTrue(result["non_graphic"])

    def test_visual_agents_receive_action_motion_knowledge(self):
        script = {"payload": {"shot_list": [
            {"time":"0-3s","visual":"Ninja jumps and reveals a fantasy sword","camera":"wide eye_level static"},
            {"time":"3-6s","visual":"Ninja performs a side dodge","camera":"medium_wide tracking"},
            {"time":"6-9s","visual":"Three heroes perform a synchronized team combo","camera":"wide low_angle"},
            {"time":"9-12s","visual":"The group settles into a final pose","camera":"two_shot static"}
        ], "script_text":[]}}
        art = run_art_direction({"brief":{"project":"Noktebin"}})
        board = run_storyboard({"script":script})
        prompt = run_prompt_builder({"art_direction":art,"storyboard":board})
        self.assertIn("action_motion", art["payload"])
        self.assertIn("action_direction", board["payload"]["panels"][0])
        self.assertIn("ACTION ANIMATION GRAMMAR", prompt["payload"]["prompt"])
        self.assertIn("non-graphic", prompt["payload"]["prompt"].lower())

if __name__ == "__main__":
    unittest.main()
