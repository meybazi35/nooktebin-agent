import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from run_cartoon_pose_experiment import validate_test_holdout
class T(unittest.TestCase):
 def split(self):
  return {"splits":{"train":[{"source_video":"train.mp4","frame_index":0}],
   "validation":[{"source_video":"val.mp4","frame_index":0}],
   "test":[{"source_video":"test.mp4","frame_index":0},{"source_video":"test.mp4","frame_index":10}]}}
 def gt(self):
  return {"frames":[{"source_video":"test.mp4","frame_index":0},{"source_video":"test.mp4","frame_index":10}]}
 def test_matching_test_video_and_annotations_pass(self):
  self.assertTrue(validate_test_holdout(self.split(),self.gt(),"test.mp4")["valid"])
 def test_training_video_cannot_be_used_as_test(self):
  r=validate_test_holdout(self.split(),{"frames":[{"source_video":"train.mp4","frame_index":0}]},"train.mp4")
  self.assertFalse(r["valid"])
 def test_wrong_video_annotations_block(self):
  r=validate_test_holdout(self.split(),{"frames":[{"source_video":"other.mp4","frame_index":0}]},"test.mp4")
  self.assertFalse(r["valid"])
 def test_annotation_frames_must_exist_in_test_partition(self):
  r=validate_test_holdout(self.split(),{"frames":[{"source_video":"test.mp4","frame_index":99}]},"test.mp4")
  self.assertFalse(r["valid"])
if __name__=="__main__":unittest.main()
