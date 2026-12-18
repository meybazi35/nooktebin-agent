import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_pose_model_release_gate import assess
class T(unittest.TestCase):
 def report(self):
  return {"status":"evaluated","evaluation_split":"test","held_out_test_claimed":True,
   "ground_truth_instances":100,"visible_ground_truth_joints":1500,"instance_precision":.95,
   "instance_recall":.92,"pck":.88,"mean_normalized_joint_error":.04,"missing_joint_predictions":60,
   "per_landmark":{f"joint-{i}":{"visible_ground_truth":100,"pck":.85} for i in range(15)}}
 def test_strong_metrics_are_candidate_only(self):
  r=assess(self.report());self.assertEqual(r["status"],"candidate_for_human_release_review")
  self.assertFalse(r["release_authorized"]);self.assertTrue(r["requires_human_review"])
 def test_non_test_split_is_blocked(self):
  x=self.report();x["evaluation_split"]="validation";x["held_out_test_claimed"]=False
  self.assertEqual(assess(x)["status"],"blocked")
 def test_small_sample_is_blocked(self):
  x=self.report();x["ground_truth_instances"]=4;self.assertEqual(assess(x)["status"],"blocked")
 def test_low_metric_requires_review(self):
  x=self.report();x["pck"]=.3;self.assertEqual(assess(x)["status"],"review")
 def test_missing_landmark_coverage_requires_review(self):
  x=self.report();x["per_landmark"].pop("joint-0");self.assertEqual(assess(x)["status"],"review")
 def test_missing_joint_rate_requires_review(self):
  x=self.report();x["missing_joint_predictions"]=600;self.assertEqual(assess(x)["status"],"review")
if __name__=="__main__":unittest.main()
