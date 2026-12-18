import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from lipsync_timing_qc import analyze_lipsync_timing


class LipSyncTimingQCTests(unittest.TestCase):
    def test_aligned_phrase_onsets_pass(self):
        result = analyze_lipsync_timing([1.0, 2.0, 3.0], [1.04, 1.96, 3.08])
        self.assertEqual(result["status"], "metrics_within_thresholds")
        self.assertEqual(result["measurements"]["match_rate_percent"], 100.0)

    def test_unmatched_speech_and_extra_mouth_events_are_flagged(self):
        result = analyze_lipsync_timing([1.0, 2.0], [1.02, 5.0])
        codes = {item["code"] for item in result["findings"]}
        self.assertIn("speech_onsets_without_matching_mouth_event", codes)
        self.assertIn("unmatched_mouth_motion_events", codes)

    def test_no_speech_annotations_is_uncertain(self):
        result = analyze_lipsync_timing([], [1.0])
        self.assertEqual(result["status"], "insufficient_annotations")

    def test_negative_or_nonfinite_timestamps_are_rejected(self):
        with self.assertRaises(ValueError):
            analyze_lipsync_timing([float("nan")], [1.0])


if __name__ == "__main__":
    unittest.main()
