import sys
import unittest
from pathlib import Path
from types import SimpleNamespace

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from run_pose_video_qc import JOINT_NAMES, landmarks_to_observation


class PoseVideoRunnerTests(unittest.TestCase):
    def test_landmarks_map_to_named_normalized_keypoints(self):
        points = [SimpleNamespace(x=.25, y=.75, visibility=.9, presence=.8)]
        result = landmarks_to_observation(12, points)
        self.assertEqual(result["frame"], 12)
        self.assertEqual(result["keypoints"]["nose"]["x"], .25)
        self.assertEqual(result["keypoints"]["nose"]["confidence"], .8)

    def test_coordinates_are_clamped_and_nonfinite_points_skipped(self):
        points = [
            SimpleNamespace(x=-.2, y=1.2, visibility=1.0, presence=1.0),
            SimpleNamespace(x=float("nan"), y=.5, visibility=1.0, presence=1.0),
        ]
        result = landmarks_to_observation(4, points)
        self.assertEqual(result["keypoints"]["nose"]["x"], 0.0)
        self.assertEqual(result["keypoints"]["nose"]["y"], 1.0)
        self.assertNotIn(JOINT_NAMES[1], result["keypoints"])

    def test_missing_confidence_defaults_to_one(self):
        result = landmarks_to_observation(1, [SimpleNamespace(x=.5, y=.5)])
        self.assertEqual(result["keypoints"]["nose"]["confidence"], 1.0)


if __name__ == "__main__":
    unittest.main()
