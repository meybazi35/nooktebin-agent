import sys,tempfile,json,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_pose_training_export import export_coco,export_yolo
from cartoon_pose_dataset import CANONICAL_LANDMARKS

def sample():
 f={"source_video":"a.mp4","frame_index":3,"image":"frame-0000003.jpg","width":100,"height":200,"characters":[{"character_id":"hero","bbox":[.1,.1,.4,.6],"landmarks":{"head_center":{"x":.3,"y":.2,"visibility":1},"neck":{"x":.3,"y":.3}}}]}
 return {"splits":{"train":[f],"validation":[],"test":[]}}
class ExportTests(unittest.TestCase):
 def test_coco_export_has_keypoint_schema(self):
  with tempfile.TemporaryDirectory() as d:
   r=export_coco(sample(),d);doc=json.loads((Path(d)/"train/annotations.json").read_text())
   self.assertEqual(r["annotations"],1);self.assertEqual(len(doc["annotations"][0]["keypoints"]),len(CANONICAL_LANDMARKS)*3)
 def test_yolo_export_writes_labels_and_config(self):
  with tempfile.TemporaryDirectory() as d:
   r=export_yolo(sample(),d);line=(Path(d)/"train/labels/frame-0000003.txt").read_text().split()
   self.assertEqual(len(line),5+len(CANONICAL_LANDMARKS)*3);self.assertTrue((Path(d)/"dataset.yaml").exists())
 def test_coco_visibility_missing_joint_is_zero(self):
  with tempfile.TemporaryDirectory() as d:
   export_coco(sample(),d);doc=json.loads((Path(d)/"train/annotations.json").read_text())
   self.assertEqual(doc["annotations"][0]["keypoints"][2],2)
if __name__=="__main__":unittest.main()
