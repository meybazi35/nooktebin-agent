import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from run_cartoon_pose_yolo_inference import build_prediction_frame
from cartoon_pose_dataset import CANONICAL_LANDMARKS

class InferenceAdapterTests(unittest.TestCase):
    def test_normalizes_box_and_landmarks(self):
        boxes = [[10, 20, 90, 180]]
        points = [[[50, 30], [50, 50]] + [[40, 60]] * 13]
        conf = [[.9, .8] + [.7] * 13]
        frame = build_prediction_frame("clip.mp4", 12, 100, 200, boxes, points, conf)
        character = frame["characters"][0]
        self.assertEqual(character["bbox"], [.1, .1, .8, .8])
        self.assertEqual(character["landmarks"]["head_center"]["x"], .5)
        self.assertEqual(len(character["landmarks"]), len(CANONICAL_LANDMARKS))

    def test_low_confidence_point_marked_invisible(self):
        points = [[[20, 20]] * 15]
        frame = build_prediction_frame("x", 0, 100, 100, [[10, 10, 50, 50]], points, [[.1] * 15])
        self.assertEqual(frame["characters"][0]["landmarks"]["head_center"]["visibility"], 0)

    def test_invalid_box_skipped(self):
        frame = build_prediction_frame("x", 0, 100, 100, [[10, 10, 10, 20]], [[[20, 20]] * 15])
        self.assertEqual(frame["characters"], [])

    def test_points_are_clipped_to_frame_bounds(self):
        frame = build_prediction_frame("x", 0, 100, 100, [[0, 0, 100, 100]], [[[-10, 120]] * 15])
        point = frame["characters"][0]["landmarks"]["head_center"]
        self.assertEqual((point["x"], point["y"]), (0, 1))

    def test_empty_predictions_valid_frame(self):
        frame = build_prediction_frame("x", 0, 100, 100, [], [])
        self.assertEqual(frame["characters"], [])

if __name__ == "__main__":
    unittest.main()
