import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from animation_intelligence import analyze_animation_signals


def obs(frame, x):
    return {"frame": frame, "keypoints": {"wrist": {"x": x, "y": .5, "confidence": .99}}}


class AnimationIntelligenceTests(unittest.TestCase):
    def test_detects_possible_anticipation_then_main_motion(self):
        report = analyze_animation_signals([obs(0, .5), obs(1, .47), obs(2, .62), obs(3, .78)])
        codes = {item["code"] for item in report["review_prompts"]}
        self.assertIn("possible_anticipation", codes)

    def test_detects_follow_through_and_settle(self):
        report = analyze_animation_signals([
            obs(0, .1), obs(1, .3), obs(2, .65), obs(3, .78), obs(4, .82), obs(5, .83)
        ])
        metrics = report["joint_metrics"]["wrist"]
        self.assertTrue(metrics["possible_follow_through"])
        self.assertTrue(metrics["possible_settle"])

    def test_detects_curved_path_proxy(self):
        report = analyze_animation_signals([
            {"frame": 0, "keypoints": {"wrist": {"x": .1, "y": .1}}},
            {"frame": 1, "keypoints": {"wrist": {"x": .5, "y": .8}}},
            {"frame": 2, "keypoints": {"wrist": {"x": .9, "y": .1}}},
        ])
        self.assertTrue(report["joint_metrics"]["wrist"]["curved_path_signal"])

    def test_short_tracks_are_not_scored(self):
        report = analyze_animation_signals([obs(0, .1), obs(1, .2)])
        self.assertEqual(report["status"], "insufficient_track_data")
        self.assertTrue(report["human_review_required"])


if __name__ == "__main__":
    unittest.main()
