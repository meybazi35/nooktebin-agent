import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "audio_agents"))
from audio_director import run

class AudioDirectorAgentTests(unittest.TestCase):
    def test_audio_director_returns_reviewable_plan(self):
        result = run({"project":"noktebin","scenes":[
            {"start":0,"duration":5,"description":"A chart and data appear","dialogue":"امروز درباره اقتصاد صحبت می‌کنیم"}
        ]})
        self.assertEqual(result["agent"], "audio-director")
        self.assertTrue(result["requires_human_review"])
        self.assertTrue(result["payload"]["cue_sheet"]["cues"])
        self.assertIn("dialogue intelligibility", result["payload"]["mix_priority"])

    def test_meellitoon_profile_keeps_music_off_by_default_as_direction(self):
        result = run({"project":"meellitoon","scenes":[]})
        self.assertIn("no generated background music", result["payload"]["audio_direction"]["project_profile"]["music"])

if __name__ == "__main__":
    unittest.main()
