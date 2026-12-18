import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from audio_intelligence import get_audio_knowledge, plan_audio_cues

class AudioIntelligenceTests(unittest.TestCase):
    def test_all_audio_domains_exist(self):
        k = get_audio_knowledge("meellitoon")
        for key in ("voice_acting","persian_speech","sound_effects","foley_and_ambience","music_direction","mixing_mastering","synchronization","quality_control"):
            self.assertIn(key, k)
        self.assertIn("no generated background music", k["project_profile"]["music"])

    def test_project_profiles_are_separate(self):
        m = get_audio_knowledge("meellitoon")["project_profile"]
        n = get_audio_knowledge("noktebin")["project_profile"]
        self.assertNotEqual(m["voice"], n["voice"])
        self.assertIn("Persian narration", n["voice"])

    def test_cue_planner_adds_voice_and_effects(self):
        plan = plan_audio_cues([
            {"start": 0, "duration": 4, "description": "A character jumps with magic light", "dialogue": "سلام"},
            {"start": 4, "duration": 3, "description": "A data chart appears"}
        ], "noktebin")
        categories = [cue["category"] for cue in plan["cues"]]
        self.assertIn("voice", categories)
        self.assertIn("movement", categories)
        self.assertIn("sfx", categories)
        self.assertIn("duck_music", plan["cues"][0])
        self.assertTrue(plan["requires_human_review"])

    def test_explicit_cue_is_preserved(self):
        plan = plan_audio_cues([{"start": 2, "duration": 1, "soundCue": "soft_transition"}])
        self.assertEqual(plan["cues"][0]["cue"], "soft_transition")

if __name__ == "__main__":
    unittest.main()
