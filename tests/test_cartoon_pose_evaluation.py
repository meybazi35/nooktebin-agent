import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cartoon_pose_evaluation import evaluate, iou

class EvaluationTests(unittest.TestCase):
    def setUp(self):
        self.gt = {"frames": [{"source_video": "test.mp4", "frame_index": 1, "characters": [
            {"character_id": "a", "bbox": [.1, .1, .4, .6],
             "landmarks": {"head_center": {"x": .2, "y": .2, "visibility": 1},
                           "neck": {"x": .2, "y": .3, "visibility": 1}}}]}]}

    def test_perfect_prediction_has_perfect_pck(self):
        report = evaluate(self.gt, self.gt)
        self.assertEqual(report["pck"], 1)
        self.assertEqual(report["instance_recall"], 1)
        self.assertEqual(report["instance_precision"], 1)

    def test_bad_landmark_reduces_pck(self):
        pred = {"frames": [{"source_video": "test.mp4", "frame_index": 1, "characters": [
            {"bbox": [.1, .1, .4, .6], "landmarks": {
                "head_center": {"x": .9, "y": .9}, "neck": {"x": .2, "y": .3}}}]}]}
        self.assertLess(evaluate(self.gt, pred)["pck"], 1)

    def test_low_confidence_landmark_counts_as_missing(self):
        pred = {"frames": [{"source_video": "test.mp4", "frame_index": 1, "characters": [
            {"bbox": [.1, .1, .4, .6], "landmarks": {
                "head_center": {"x": .2, "y": .2, "visibility": 0},
                "neck": {"x": .2, "y": .3, "visibility": 1}}}]}]}
        report = evaluate(self.gt, pred)
        self.assertEqual(report["missing_joint_predictions"], 1)
        self.assertEqual(report["pck"], .5)

    def test_extra_detection_counts_as_false_positive(self):
        pred = {"frames": [{"source_video": "test.mp4", "frame_index": 1, "characters": [
            {"bbox": [.1, .1, .4, .6], "landmarks": self.gt["frames"][0]["characters"][0]["landmarks"]},
            {"bbox": [.7, .7, .2, .2], "landmarks": {}}]}]}
        report = evaluate(self.gt, pred)
        self.assertEqual(report["false_positive_instances"], 1)
        self.assertEqual(report["instance_precision"], .5)

    def test_missing_detection_is_counted(self):
        report = evaluate(self.gt, {"frames": []})
        self.assertEqual(report["instance_recall"], 0)
        self.assertEqual(len(report["unmatched_instances"]), 1)

    def test_iou(self):
        self.assertAlmostEqual(iou([0, 0, 1, 1], [0, 0, 1, 1]), 1)

if __name__ == "__main__":
    unittest.main()
