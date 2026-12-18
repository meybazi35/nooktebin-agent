import sys,tempfile,json,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from train_cartoon_pose_yolo import validate_training_inputs
class TrainingGateTests(unittest.TestCase):
 def test_missing_local_weights_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/"data.yaml").write_text("path: .\ntrain: train\nval: val\ntest: test\n")
   for n in ("train","val","test"):(root/n).mkdir()
   (root/"ready.json").write_text(json.dumps({"ready":True,"source_video_leakage":False}))
   errors=validate_training_inputs(root/"data.yaml",root/"missing.pt",root/"ready.json")
   self.assertTrue(any("local checkpoint" in e for e in errors))
 def test_valid_local_inputs_pass(self):\n  with tempfile.TemporaryDirectory() as d:\n   root=Path(d);(root/"data.yaml").write_text("path: .\\\\ntrain: train/images\\\\nval: val/images\\\\ntest: test/images\\\\n")\n   for n in ("train","val","test"):\n    (root/n/"images").mkdir(parents=True);(root/n/"labels").mkdir(parents=True)\n    (root/n/"images"/"frame.jpg").write_bytes(b"image");(root/n/"labels"/"frame.txt").write_text("0")\n   (root/"weights.pt").write_bytes(b"placeholder");(root/"ready.json").write_text(json.dumps({"ready":True,"source_video_leakage":False}))\n   self.assertEqual(validate_training_inputs(root/"data.yaml",root/"weights.pt",root/"ready.json"),[])\n def test_failed_readiness_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   root=Path(d);(root/"data.yaml").write_text("path: .\ntrain: train\nval: val\ntest: test\n")
   for n in ("train","val","test"):(root/n).mkdir()
   (root/"weights.pt").write_bytes(b"placeholder")
   (root/"ready.json").write_text(json.dumps({"ready":False,"source_video_leakage":True}))
   errors=validate_training_inputs(root/"data.yaml",root/"weights.pt",root/"ready.json")
   self.assertTrue(any("did not pass" in e for e in errors))
if __name__=="__main__":unittest.main()
