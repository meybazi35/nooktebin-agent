import unittest
import tempfile
import json
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "audio_agents"))
from audio_director import run, run_with_telemetry

class AudioDirectorAgentTests(unittest.TestCase):
    # Telemetry stores compact audit rule IDs, never the full cue-sheet payload.
    def test_audio_director_returns_reviewable_plan(self):
        result = run({"project":"noktebin","scenes":[
            {"start":0,"duration":5,"description":"A chart and data appear","dialogue":"امروز درباره اقتصاد صحبت می‌کنیم"}
        ]})
        self.assertEqual(result["agent"], "audio-director")
        self.assertTrue(result["requires_human_review"])
        self.assertTrue(result["payload"]["cue_sheet"]["cues"])
        self.assertIn("dialogue intelligibility", result["payload"]["mix_priority"])

    def test_audio_run_can_be_recorded_without_persisting_audio_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "audio-events.jsonl"
            result = run_with_telemetry({"project": "noktebin", "scenes": []}, path, run_id="audio-42")
            self.assertTrue(result["telemetry"]["event_written"])
            event = json.loads(path.read_text(encoding="utf-8").strip())
            self.assertEqual(event["run_id"], "audio-42")
            self.assertEqual(event["reports"][0]["agent"], "audio-director")
            cue_check = next(item for item in event["reports"][0]["findings"] if item["rule_id"] == "audio.cue_sheet")
            self.assertEqual(cue_check["status"], "pass")
            self.assertNotIn("\"cue_sheet\":", path.read_text(encoding="utf-8"))
            self.assertEqual(event["semantic_review"], "not_performed")

    def test_meellitoon_profile_keeps_music_off_by_default_as_direction(self):
        result = run({"project":"meellitoon","scenes":[]})
        self.assertIn("no generated background music", result["payload"]["audio_direction"]["project_profile"]["music"])

if __name__ == "__main__":
    unittest.main()
