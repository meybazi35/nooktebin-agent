import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import video_motion_qc as motion


class VideoMotionQCTests(unittest.TestCase):
    def test_parse_frame_metrics(self):
        text = """
frame:0
lavfi.signalstats.YDIF=0.25
lavfi.scd.score=2.1
frame:1
lavfi.signalstats.YDIF=4.5
lavfi.scd.score=14.0
"""
        differences, scores = motion.parse_frame_metrics(text)
        self.assertEqual(differences, [0.25, 4.5])
        self.assertEqual(scores, [2.1, 14.0])

    @patch.object(motion, "probe_media")
    @patch.object(motion, "_run")
    def test_motion_metrics_are_reported_without_quality_claims(self, run, probe):
        probe.return_value = {
            "duration_seconds": 4.0,
            "streams": [{"codec_type": "video"}],
        }
        run.return_value = (
            "lavfi.signalstats.YDIF=0.1\n"
            "lavfi.signalstats.YDIF=0.2\n"
            "lavfi.signalstats.YDIF=8.0\n"
            "lavfi.scd.score=12.0\n"
        )
        with patch.object(motion.shutil, "which", return_value="/usr/bin/ffmpeg"):
            result = motion.analyze_video_motion("clip.mp4")
        self.assertEqual(result["status"], "analyzed")
        self.assertEqual(result["measurements"]["frame_difference_samples"], 3)
        self.assertEqual(result["measurements"]["candidate_scene_changes"], 1)
        self.assertTrue(any("intentional motion" in item for item in result["limitations"]))

    @patch.object(motion, "probe_media")
    def test_missing_video_stream_is_not_scored(self, probe):
        probe.return_value = {"duration_seconds": 1, "streams": []}
        with patch.object(motion.shutil, "which", return_value="/usr/bin/ffmpeg"):
            result = motion.analyze_video_motion("audio.wav")
        self.assertEqual(result["status"], "no_video_stream")


if __name__ == "__main__":
    unittest.main()
