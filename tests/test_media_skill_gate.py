import json
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from media_skill_gate import preflight, postflight
from skill_registry import SkillRegistryError, load_task_skills


class MediaSkillGateTests(unittest.TestCase):
    def test_video_render_profile_loads_all_required_skills(self):
        records, instructions = load_task_skills("video-render")
        self.assertEqual(len(records), 12)
        self.assertTrue(all(item["status"] == "loaded" for item in records))
        self.assertTrue(all(len(item["sha256"]) == 64 for item in records))
        self.assertIn("Independent Video QA", instructions)

    def test_unknown_profile_fails_closed(self):
        with self.assertRaises(SkillRegistryError):
            load_task_skills("not-a-real-task")

    def test_preflight_accepts_complete_render_props(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            props = root / "props.json"
            report_path = root / "out" / "preflight.json"
            props.write_text(json.dumps({
                "durationSeconds": 15,
                "narrationText": "متن آزمایشی",
                "scenes": [{"start": 0, "end": 15, "heading": "آزمایش"}],
                "productionQc": ["خوانایی", "وضوح صدا"],
            }), encoding="utf-8")
            report = preflight(props, report_path)
            self.assertEqual(report["status"], "PREFLIGHT_PASS_HUMAN_REVIEW_REQUIRED")
            self.assertFalse(report["publication_approved"])
            self.assertTrue(report_path.is_file())

    def test_preflight_blocks_missing_narration_or_scenes(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            props = root / "props.json"
            props.write_text(json.dumps({"durationSeconds": 15}), encoding="utf-8")
            with self.assertRaises(RuntimeError):
                preflight(props, root / "out" / "preflight.json")

    def test_postflight_keeps_human_visual_and_audio_reviews_unverified(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            video = root / "test.mp4"
            probe = root / "probe.json"
            video.write_bytes(b"test-mp4-placeholder")
            probe.write_text(json.dumps({
                "format": {"duration": "15.000"},
                "streams": [
                    {"codec_type": "video", "width": 1080, "height": 1920, "r_frame_rate": "30/1"},
                    {"codec_type": "audio", "codec_name": "aac"},
                ],
            }), encoding="utf-8")
            def fake_ffmpeg(cmd, capture_output, text):
                Path(cmd[-1]).write_bytes(b"png-placeholder")
                class Result:
                    returncode = 0
                return Result()
            with patch("media_skill_gate.subprocess.run", side_effect=fake_ffmpeg):
                report = postflight(video, probe, root / "out" / "qa.json", root / "frames")
            self.assertEqual(report["technical_status"], "PASS")
            self.assertEqual(report["human_review"]["full_visual_review"], "UNVERIFIED")
            self.assertEqual(report["human_review"]["persian_pronunciation_and_intelligibility"], "UNVERIFIED")
            self.assertFalse(report["publication_approved"])


if __name__ == "__main__":
    unittest.main()
