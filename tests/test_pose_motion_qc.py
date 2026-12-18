import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pose_motion_qc import analyze_pose_sequence


class PoseMotionQCTests(unittest.TestCase):
    def test_stable_pose_track_has_no_motion_alerts(self):
        result = analyze_pose_sequence([
            {"frame": 1, "keypoints": {"head": {"x": .5, "y": .2}, "wrist": {"x": .6, "y": .5}}},
            {"frame": 2, "keypoints": {"head": {"x": .51, "y": .2}, "wrist": {"x": .61, "y": .5}}},
            {"frame": 3, "keypoints": {"head": {"x": .52, "y": .2}, "wrist": {"x": .62, "y": .5}}},
        ])
        self.assertEqual(result["status"], "metrics_within_thresholds")
        self.assertEqual(result["measurements"]["transitions_checked"], 2)

    def test_large_joint_displacement_is_flagged(self):
        result = analyze_pose_sequence([
            {"frame": 1, "keypoints": {"wrist": {"x": .1, "y": .1}}},
            {"frame": 2, "keypoints": {"wrist": {"x": .8, "y": .8}}},
        ], max_joint_speed=0.5)
        self.assertIn("high_joint_displacement_rate", {x["code"] for x in result["findings"]})

    def test_low_confidence_is_reported(self):
        result = analyze_pose_sequence([
            {"frame": 1, "keypoints": {"wrist": {"x": .1, "y": .1, "confidence": .1}}},
            {"frame": 2, "keypoints": {"wrist": {"x": .11, "y": .1, "confidence": .1}}},
        ])
        self.assertIn("low_pose_confidence_ratio", {x["code"] for x in result["findings"]})

    def test_short_track_is_uncertain(self):
        result = analyze_pose_sequence([{"frame": 1, "keypoints": {"head": {"x": .5, "y": .5}}}])
        self.assertEqual(result["status"], "insufficient_observations")

    def test_invalid_coordinate_is_ignored(self):
        result = analyze_pose_sequence([
            {"frame": 1, "keypoints": {"head": {"x": 2, "y": .5}}},
            {"frame": 2, "keypoints": {"head": {"x": 2, "y": .5}}},
        ])
        self.assertEqual(result["measurements"]["joint_samples"], 0)

    def test_nonpositive_threshold_is_rejected(self):
        with self.assertRaises(ValueError):
            analyze_pose_sequence([], max_joint_speed=0)


if __name__ == "__main__":
    unittest.main()
