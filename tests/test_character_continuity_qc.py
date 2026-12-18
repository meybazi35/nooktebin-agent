import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from character_continuity_qc import analyze_character_track


class CharacterContinuityQCTests(unittest.TestCase):
    def test_stable_track_stays_within_thresholds(self):
        result = analyze_character_track([
            {"frame": 1, "bbox": {"x": .10, "y": .10, "w": .20, "h": .30}, "appearance_similarity": .9},
            {"frame": 2, "bbox": {"x": .12, "y": .11, "w": .20, "h": .30}, "appearance_similarity": .88},
        ])
        self.assertEqual(result["status"], "metrics_within_thresholds")
        self.assertEqual(result["measurements"]["transitions_checked"], 1)

    def test_large_position_and_scale_changes_are_flagged(self):
        result = analyze_character_track([
            {"frame": 1, "bbox": {"x": .05, "y": .05, "w": .10, "h": .10}},
            {"frame": 2, "bbox": {"x": .50, "y": .50, "w": .30, "h": .30}},
        ])
        codes = {item["code"] for item in result["findings"]}
        self.assertIn("large_center_displacement", codes)
        self.assertIn("large_scale_change", codes)

    def test_low_external_similarity_is_flagged(self):
        result = analyze_character_track([
            {"frame": 1, "bbox": {"x": .1, "y": .1, "w": .2, "h": .2}},
            {"frame": 2, "bbox": {"x": .1, "y": .1, "w": .2, "h": .2}, "appearance_similarity": .2},
        ])
        self.assertIn("low_external_identity_similarity", {x["code"] for x in result["findings"]})

    def test_invalid_boxes_produce_uncertain_short_track(self):
        result = analyze_character_track([{"frame": 1, "bbox": {"x": 2, "y": 0, "w": .1, "h": .1}}])
        self.assertEqual(result["status"], "insufficient_observations")
        self.assertEqual(result["findings"][0]["severity"], "uncertain")

    def test_similarity_outside_range_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_character_track([
                {"frame": 1, "bbox": {"x": .1, "y": .1, "w": .2, "h": .2}},
                {"frame": 2, "bbox": {"x": .1, "y": .1, "w": .2, "h": .2}, "appearance_similarity": 1.5},
            ])


if __name__ == "__main__":
    unittest.main()
