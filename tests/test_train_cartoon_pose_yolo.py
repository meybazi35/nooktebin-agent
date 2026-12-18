import json
import sys
import tempfile
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from train_cartoon_pose_yolo import validate_training_inputs

class TrainingGateTests(unittest.TestCase):
    def make_inputs(self, root, ready=True):
        yaml_text = f"path: {root.as_posix()}\\ntrain: train/images\\nval: val/images\\ntest: test/images\\n"
        (root / "data.yaml").write_text(yaml_text)
        for name in ("train", "val", "test"):
            (root / name / "images").mkdir(parents=True)
            (root / name / "labels").mkdir()
            (root / name / "images" / "frame.jpg").write_bytes(b"image")
            (root / name / "labels" / "frame.txt").write_text("0")
        (root / "weights.pt").write_bytes(b"placeholder")
        (root / "ready.json").write_text(json.dumps({"ready": ready, "source_video_leakage": not ready}))

    def test_missing_local_weights_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_inputs(root)
            errors = validate_training_inputs(root / "data.yaml", root / "missing.pt", root / "ready.json")
            self.assertTrue(any("local checkpoint" in error for error in errors))

    def test_valid_local_inputs_pass(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_inputs(root)
            self.assertEqual(validate_training_inputs(root / "data.yaml", root / "weights.pt", root / "ready.json"), [])

    def test_failed_readiness_blocks(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self.make_inputs(root, ready=False)
            errors = validate_training_inputs(root / "data.yaml", root / "weights.pt", root / "ready.json")
            self.assertTrue(any("did not pass" in error for error in errors))

if __name__ == "__main__":
    unittest.main()
