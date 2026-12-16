import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILDER = ROOT / "tools" / "build_production.py"


class BuildProductionTests(unittest.TestCase):
    def run_builder(self, data):
        with tempfile.TemporaryDirectory() as tmp:
            source = Path(tmp) / "pipeline.json"
            target = Path(tmp) / "props.json"
            source.write_text(json.dumps(data, ensure_ascii=False), encoding="utf-8")
            subprocess.run(
                [sys.executable, str(BUILDER), str(source), str(target)],
                check=True,
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            return json.loads(target.read_text(encoding="utf-8"))

    def test_uses_six_agent_hook_and_beats_without_inventing_full_script(self):
        data = {
            "topic": "موضوع آزمایشی",
            "duration_seconds": 45,
            "agent_order": ["yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo"],
            "outputs": [{
                "agent": "yt-script",
                "payload": {
                    "hook": "این یک هوک آزمایشی است.",
                    "takeaway": "پیش از باور، بررسی کن.",
                    "beats": [
                        {"time": "0-10%", "purpose": "طرح پرسش"},
                        {"time": "10-75%", "purpose": "بررسی شواهد"},
                        {"time": "75-100%", "purpose": "جمع‌بندی"},
                    ],
                },
                "warnings": ["نیازمند بازبینی انسانی"],
            }],
        }
        props = self.run_builder(data)
        self.assertFalse(props["narrationIsCompleteScript"])
        self.assertIn("این یک هوک آزمایشی است.", props["narrationText"])
        self.assertEqual(len(props["scenes"]), 3)
        self.assertEqual(props["scenes"][1]["start"], 4.5)
        self.assertEqual(props["scenes"][1]["end"], 33.75)
        self.assertEqual(props["scenes"][1]["direction"]["cameraMove"], "parallax_drift")
        self.assertEqual(props["scenes"][1]["direction"]["soundCue"], "subtle_data_tick")
        self.assertEqual(props["soundNarrative"]["voiceTrack"], "Farid narration; primary foreground track")
        self.assertTrue(any("complete MP4" in item for item in props["productionQc"]))
        self.assertIn("script_agent_did_not_supply_full_voiceover", props["reviewWarnings"])
        self.assertFalse(props["publicationApproved"])

    def test_prefers_full_script_when_present(self):
        data = {
            "topic": "موضوع",
            "duration_seconds": 30,
            "outputs": [{
                "agent": "yt-script",
                "payload": {
                    "script_text": "متن کامل گویندگی آزمایشی.",
                    "beats": [{"time": "0-100%", "purpose": "نمایش متن"}],
                },
            }],
        }
        props = self.run_builder(data)
        self.assertTrue(props["narrationIsCompleteScript"])
        self.assertEqual(props["narrationText"], "متن کامل گویندگی آزمایشی.")
        self.assertIn("actionEvent", props["scenes"][0]["direction"])


if __name__ == "__main__":
    unittest.main()
