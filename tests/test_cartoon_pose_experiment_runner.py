import base64,json,os,shutil,sys,tempfile,unittest
from types import SimpleNamespace
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from run_cartoon_pose_experiment import validate_test_holdout,choose_annotation_inputs,run
class T(unittest.TestCase):
 def split(self):
  return {"splits":{"train":[{"source_video":"train.mp4","frame_index":0}],
   "validation":[{"source_video":"val.mp4","frame_index":0}],
   "test":[{"source_video":"test.mp4","frame_index":0},{"source_video":"test.mp4","frame_index":10}]}}
 def gt(self):
  return {"frames":[{"source_video":"test.mp4","frame_index":0},{"source_video":"test.mp4","frame_index":10}]}
 def test_accepts_single_annotation_export(self):
  r=choose_annotation_inputs("merged.json",None,None);self.assertEqual(r["mode"],"single")
 def test_accepts_matching_per_video_batches(self):
  r=choose_annotation_inputs(None,["a.json","b.json"],["a-frames","b-frames"])
  self.assertEqual(r["mode"],"merge_batches")
 def test_rejects_mismatched_batch_roots(self):
  with self.assertRaises(ValueError):choose_annotation_inputs(None,["a.json","b.json"],["a-frames"])
 def test_rejects_ambiguous_single_and_batch_inputs(self):
  with self.assertRaises(ValueError):choose_annotation_inputs("merged.json",["a.json"],["a-frames"])
 def test_prepare_only_runs_batch_merge_and_dataset_export(self):
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);inputs=[];roots=[]
   for video in ("a","b","c"):
    folder=root/video;folder.mkdir();(folder/"frame-0000000.jpg").write_bytes(base64.b64decode("/9j/4AAQSkZJRgABAQAAAQABAAD/2wBDAAUDBAQEAwUEBAQFBQUGBwwIBwcHBw8LCwkMEQ8SEhEPERETFhwXExQaFRERGCEYGh0dHx8fExciJCIeJBweHx7/2wBDAQUFBQcGBw4ICA4eFBEUHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh4eHh7/wAARCAAgACADASIAAhEBAxEB/8QAHwAAAQUBAQEBAQEAAAAAAAAAAAECAwQFBgcICQoL/8QAtRAAAgEDAwIEAwUFBAQAAAF9AQIDAAQRBRIhMUEGE1FhByJxFDKBkaEII0KxwRVS0fAkM2JyggkKFhcYGRolJicoKSo0NTY3ODk6Q0RFRkdISUpTVFVWV1hZWmNkZWZnaGlqc3R1dnd4eXqDhIWGh4iJipKTlJWWl5iZmqKjpKWmp6ipqrKztLW2t7i5usLDxMXGx8jJytLT1NXW19jZ2uHi4+Tl5ufo6erx8vP09fb3+Pn6/8QAHwEAAwEBAQEBAQEBAQAAAAAAAAECAwQFBgcICQoL/8QAtREAAgECBAQDBAcFBAQAAQJ3AAECAxEEBSExBhJBUQdhcRMiMoEIFEKRobHBCSMzUvAVYnLRChYkNOEl8RcYGRomJygpKjU2Nzg5OkNERUZHSElKU1RVVldYWVpjZGVmZ2hpanN0dXZ3eHl6goOEhYaHiImKkpOUlZaXmJmaoqOkpaanqKmqsrO0tba3uLm6wsPExcbHyMnK0tPU1dbX2Nna4uPk5ebn6Onq8vP09fb3+Pn6/9oADAMBAAIRAxEAPwDqqKKK+iPBCiiigAooooAKKKKAP//Z"))
    data={"frames":[{"source_video":video+".mp4","frame_index":0,"image":"frame-0000000.jpg",
      "characters":[{"character_id":"hero","bbox":[.1,.1,.8,.8],"landmarks":{
       "head_center":{"x":.5,"y":.2,"visibility":1},"neck":{"x":.5,"y":.3,"visibility":1},
       "shoulder_left":{"x":.4,"y":.35,"visibility":1},"elbow_left":{"x":.3,"y":.45,"visibility":1},
       "wrist_left":{"x":.2,"y":.5,"visibility":1},"shoulder_right":{"x":.6,"y":.35,"visibility":1},
       "elbow_right":{"x":.7,"y":.45,"visibility":1},"wrist_right":{"x":.8,"y":.5,"visibility":1},
       "hip_center":{"x":.5,"y":.6,"visibility":1},"hip_left":{"x":.45,"y":.6,"visibility":1},
       "knee_left":{"x":.45,"y":.75,"visibility":1},"ankle_left":{"x":.45,"y":.9,"visibility":1},
       "hip_right":{"x":.55,"y":.6,"visibility":1},"knee_right":{"x":.55,"y":.75,"visibility":1},
       "ankle_right":{"x":.55,"y":.9,"visibility":1}}}]}]}
    path=root/(video+".json");path.write_text(json.dumps(data));inputs.append(str(path));roots.append(str(folder))
   args=SimpleNamespace(output_dir=str(root/"out"),annotations=None,annotation_inputs=inputs,images_roots=roots,
    images_root=".",validation=.15,test=.15,seed=17,min_instances_per_split=1,min_source_videos_per_split=1,
    min_train_landmark_observations=1,test_video=None,prepare_only=True,confirm_training=False,
    weights=None,checkpoint_contract=None,test_annotations=None,epochs=1,imgsz=640,batch=1,device="cpu",sample_fps=2)
   result=run(args)
   self.assertEqual(result["status"],"prepared_only")
   self.assertTrue((root/"out"/"merged-annotations.json").is_file())
   self.assertTrue((root/"out"/"prepared"/"yolo-dataset"/"dataset.yaml").is_file())
   artifact=os.environ.get("CARTOON_POSE_SMOKE_ARTIFACT")
   if artifact:
    destination=Path(artifact);destination.mkdir(parents=True,exist_ok=True)
    shutil.copytree(root/"out",destination/"synthetic-prepare-only",dirs_exist_ok=True)
 def test_finetuned_contract_binds_new_weights_hash(self):
  import hashlib
  from run_cartoon_pose_experiment import create_finetuned_contract
  with tempfile.TemporaryDirectory() as td:
   root=Path(td);weights=root/"best.pt";weights.write_bytes(b"trained checkpoint")
   source=root/"source-contract.json";source.write_text(json.dumps({
    "keypoint_names":["head_center","neck","shoulder_left","elbow_left","wrist_left",
     "shoulder_right","elbow_right","wrist_right","hip_center","hip_left","knee_left",
     "ankle_left","hip_right","knee_right","ankle_right"],
    "flip_idx":[0,1,5,6,7,2,3,4,8,12,13,14,9,10,11],"kpt_shape":[15,3],
    "bbox_format":"xywh_normalized","checkpoint_sha256":"0"*64,
    "declaration":"Verified source checkpoint schema declaration."
   }))
   target=root/"fine-tuned-contract.json"
   result=create_finetuned_contract(source,weights,target)
   data=json.loads(target.read_text())
   self.assertEqual(data["checkpoint_sha256"],hashlib.sha256(weights.read_bytes()).hexdigest())
   self.assertEqual(result["checkpoint_sha256"],data["checkpoint_sha256"])
   self.assertIn("not independently verified",data["declaration"])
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
