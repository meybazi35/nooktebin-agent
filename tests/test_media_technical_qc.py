import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import media_technical_qc as qc


class MediaTechnicalQCTests(unittest.TestCase):
    @patch.object(qc, "probe_media")
    @patch.object(qc, "_run")
    def test_audio_reports_technical_measurements_without_semantic_claims(self, run, probe):
        probe.return_value = {
            "path_name": "voice.wav", "duration_seconds": 12.0, "size_bytes": 1000,
            "streams": [{
                "codec_type": "audio", "codec_name": "pcm_s16le",
                "sample_rate": "44100", "channels": 2, "channel_layout": "stereo",
            }],
        }
        run.return_value = "Peak level dB: -1.2\nRMS level dB: -22.5\nsilence_start: 2.0\n"
        with patch.object(qc.shutil, "which", return_value="/usr/bin/ffmpeg"):
            result = qc.analyze_audio("voice.wav")
        self.assertEqual(result["status"], "analyzed")
        self.assertEqual(result["measurements"]["sample_rate_hz"], 44100)
        self.assertEqual(result["measurements"]["peak_db"], -1.2)
        self.assertEqual(result["measurements"]["silence_segment_count"], 1)
        self.assertTrue(any("pronunciation" in item for item in result["limitations"]))

    @patch.object(qc, "probe_media")
    @patch.object(qc, "_run")
    def test_video_detects_possible_black_and_freeze_segments(self, run, probe):
        probe.return_value = {
            "path_name": "draft.mp4", "duration_seconds": 15.0, "size_bytes": 1000,
            "streams": [{
                "codec_type": "video", "codec_name": "h264",
                "avg_frame_rate": "30/1", "width": 1080, "height": 1920,
                "pix_fmt": "yuv420p",
            }],
        }
        run.return_value = "black_start:0 black_end:1\nfreeze_start:3 freeze_end:5\n"
        with patch.object(qc.shutil, "which", return_value="/usr/bin/ffmpeg"):
            result = qc.analyze_video("draft.mp4")
        self.assertEqual(result["measurements"]["fps"], 30.0)
        self.assertEqual(result["measurements"]["black_segment_count"], 1)
        self.assertEqual(result["measurements"]["freeze_segment_count"], 1)
        self.assertEqual(result["status"], "analyzed")

    @patch.object(qc, "probe_media")
    def test_missing_audio_stream_is_not_scored(self, probe):
        probe.return_value = {"path_name": "silent.mp4", "duration_seconds": 2, "size_bytes": 2, "streams": []}
        with patch.object(qc.shutil, "which", return_value="/usr/bin/ffmpeg"):
            result = qc.analyze_audio("silent.mp4")
        self.assertEqual(result["status"], "no_audio_stream")

    def test_frame_rate_ratio(self):
        self.assertAlmostEqual(qc._ratio("30000/1001"), 29.97002997, places=5)


if __name__ == "__main__":
    unittest.main()
