import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_pose_model_contract import CANONICAL_LANDMARKS,FLIP_IDX,validate_contract,file_sha256
class T(unittest.TestCase):
 def base(self): return {"keypoint_names":list(CANONICAL_LANDMARKS),"kpt_shape":[15,3],"flip_idx":list(FLIP_IDX),"bbox_format":"xywh_normalized","checkpoint_sha256":"0"*64,"declaration":"Verified against documented custom checkpoint training schema."}
 def test_valid(self):
  with tempfile.TemporaryDirectory() as d:
   p=Path(d)/"c.json";p.write_text(json.dumps(self.base()));r=validate_contract(p);self.assertTrue(r["valid"]);self.assertEqual(len(r["contract_sha256"]),64)
 def test_wrong_order(self):
  with tempfile.TemporaryDirectory() as d:
   x=self.base();x["keypoint_names"][2],x["keypoint_names"][5]=x["keypoint_names"][5],x["keypoint_names"][2];p=Path(d)/"c.json";p.write_text(json.dumps(x));self.assertFalse(validate_contract(p)["valid"])
 def test_wrong_flip(self):
  with tempfile.TemporaryDirectory() as d:
   x=self.base();x["flip_idx"][2]=2;p=Path(d)/"c.json";p.write_text(json.dumps(x));self.assertFalse(validate_contract(p)["valid"])
 def test_binds_contract_to_exact_checkpoint_hash(self):
  with tempfile.TemporaryDirectory() as d:
   weight=Path(d)/"model.pt";weight.write_bytes(b"checkpoint")
   x=self.base();x["checkpoint_sha256"]=file_sha256(weight)
   p=Path(d)/"c.json";p.write_text(json.dumps(x))
   self.assertTrue(validate_contract(p,weight)["valid"])
   weight.write_bytes(b"changed")
   self.assertFalse(validate_contract(p,weight)["valid"])
 def test_missing_provenance(self):
  with tempfile.TemporaryDirectory() as d:
   x=self.base();x["declaration"]="unknown";p=Path(d)/"c.json";p.write_text(json.dumps(x));self.assertFalse(validate_contract(p)["valid"])
if __name__=="__main__":unittest.main()
