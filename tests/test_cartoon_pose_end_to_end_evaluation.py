import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_pose_evaluation import evaluate
from run_cartoon_pose_yolo_inference import build_prediction_frame
class T(unittest.TestCase):
 def test_prediction_normalization(self):
  f=build_prediction_frame("test.mp4",0,100,100,[[10,10,90,90]],[[[50,20]]*15],[[.9]*15]);self.assertEqual(f["characters"][0]["landmarks"]["head_center"]["x"],.5)
 def test_per_landmark_evaluation(self):
  b=[.1,.1,.8,.8];p={"x":.5,"y":.3,"visibility":1}
  gt={"frames":[{"source_video":"test.mp4","frame_index":0,"characters":[{"bbox":b,"landmarks":{"head_center":p}}]}]}
  pred={"frames":[{"source_video":"test.mp4","frame_index":0,"characters":[{"bbox":b,"landmarks":{"head_center":p}}]}]}
  r=evaluate(gt,pred);self.assertEqual(r["pck"],1.0);self.assertEqual(r["per_landmark"]["head_center"]["pck"],1.0)
 def test_test_split_provenance_is_explicit(self):\n  r=evaluate({"frames":[]},{"frames":[]},split_name="test");self.assertTrue(r["held_out_test_claimed"]);self.assertEqual(r["evaluation_split"],"test")\n def test_missing_detection_is_not_correct(self):
  gt={"frames":[{"source_video":"x","frame_index":0,"characters":[{"bbox":[.1,.1,.5,.5],"landmarks":{"head_center":{"x":.3,"y":.3,"visibility":1}}}]}]}
  r=evaluate(gt,{"frames":[]});self.assertEqual(r["pck"],0.0);self.assertEqual(r["missing_joint_predictions"],1);self.assertEqual(r["per_landmark"]["head_center"]["missing_predictions"],1)
if __name__=="__main__":unittest.main()
