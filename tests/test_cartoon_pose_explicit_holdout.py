import sys,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_pose_dataset import split_by_source_video

def payload(videos):
 frames=[]
 for video in videos:
  frames.append({"source_video":video,"frame_index":0,"image":"frame.jpg","characters":[
   {"character_id":"hero","bbox":[.1,.1,.8,.8],"landmarks":{"head_center":{"x":.5,"y":.3,"visibility":1}}}]})
 return {"frames":frames}
class T(unittest.TestCase):
 def test_requested_video_is_pinned_to_test(self):
  r=split_by_source_video(payload(["a.mp4","b.mp4","c.mp4","d.mp4"]),held_out_test_videos=["d.mp4"])
  self.assertEqual(r["source_video_split"]["d.mp4"],"test")
  self.assertEqual(r["held_out_test_videos"],["d.mp4"])
  self.assertNotIn("d.mp4",{f["source_video"] for f in r["splits"]["train"]+r["splits"]["validation"]})
 def test_unknown_holdout_is_rejected(self):
  with self.assertRaises(ValueError):split_by_source_video(payload(["a","b","c"]),held_out_test_videos=["missing"])
 def test_holdout_must_leave_train_and_validation(self):
  with self.assertRaises(ValueError):split_by_source_video(payload(["a","b","c"]),held_out_test_videos=["a","b"])
if __name__=="__main__":unittest.main()
