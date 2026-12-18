import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_pose_training_readiness import audit_split
class ReadinessTests(unittest.TestCase):
 def sample(self):
  f=lambda v,i:{"source_video":v,"frame_index":i,"characters":[{"character_id":"c","landmarks":{"head_center":{"x":.2,"y":.2,"visibility":1}}}]}
  return {"splits":{"train":[f("a",0)],"validation":[f("b",0)],"test":[f("c",0)]}}
 def test_clean_grouped_split_ready(self):
  r=audit_split(self.sample(),min_instances=1,min_videos=1,min_landmark_observations=1)
  self.assertTrue(r["ready"]);self.assertFalse(r["source_video_leakage"])
 def test_detects_source_video_leakage(self):
  d=self.sample();d["splits"]["test"].append(d["splits"]["train"][0])
  r=audit_split(d);self.assertFalse(r["ready"]);self.assertTrue(r["source_video_leakage"])
 def test_empty_split_blocks(self):
  d=self.sample();d["splits"]["validation"]=[]
  self.assertFalse(audit_split(d)["ready"])
if __name__=="__main__":unittest.main()
