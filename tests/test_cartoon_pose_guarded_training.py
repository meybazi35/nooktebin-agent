import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from train_cartoon_pose_yolo_guarded import validate_training_inputs
from cartoon_pose_model_contract import CANONICAL_LANDMARKS,FLIP_IDX,file_sha256
class T(unittest.TestCase):
 def setup_files(self,root):
  for split in ("train","validation","test"):
   (root/"images"/split).mkdir(parents=True);(root/"images"/split/"one.jpg").write_bytes(b"image")
   (root/"labels"/split).mkdir(parents=True);(root/"labels"/split/"one.txt").write_text("0 0.5 0.5 0.2 0.2 "+" ".join(["0 0 0"]*15))
  data=root/"dataset.yaml";data.write_text("path: "+str(root)+"\ntrain: images/train\nval: images/validation\ntest: images/test\nkpt_shape: [15, 3]\nflip_idx: "+str(list(FLIP_IDX))+"\nnames: {0: cartoon_character}\n")
  weights=root/"local.pt";weights.write_bytes(b"fake local checkpoint")
  ready=root/"readiness.json";ready.write_text(json.dumps({"ready":True,"source_video_leakage":False}))
  contract=root/"contract.json";contract.write_text(json.dumps({"keypoint_names":list(CANONICAL_LANDMARKS),"kpt_shape":[15,3],"flip_idx":FLIP_IDX,"bbox_format":"xywh_normalized","checkpoint_sha256":file_sha256(weights),"declaration":"Verified against custom checkpoint training documentation."}))
  return data,weights,ready,contract
 def test_valid_inputs(self):
  with tempfile.TemporaryDirectory() as d:
   r=validate_training_inputs(*self.setup_files(Path(d)));self.assertTrue(r["valid"],r["errors"]);self.assertEqual(len(r["checkpoint_sha256"]),64)
 def test_failed_readiness_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   a=list(self.setup_files(Path(d)));a[2].write_text(json.dumps({"ready":False,"source_video_leakage":False}));self.assertFalse(validate_training_inputs(*a)["valid"])
 def test_contract_for_different_weights_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   a=list(self.setup_files(Path(d)));a[1].write_bytes(b"replacement checkpoint")
   self.assertFalse(validate_training_inputs(*a)["valid"])
 def test_wrong_flip_blocks(self):
  with tempfile.TemporaryDirectory() as d:
   a=list(self.setup_files(Path(d)));a[0].write_text(a[0].read_text().replace(str(list(FLIP_IDX)),"[0, 1, 2]"));self.assertFalse(validate_training_inputs(*a)["valid"])
if __name__=="__main__":unittest.main()
