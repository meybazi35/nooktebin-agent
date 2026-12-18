import sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from prepare_cartoon_pose_dataset import prepare

def frame(video,index):
    return {"source_video":video,"frame_index":index,"image":f"{video}-{index}.jpg",
            "characters":[{"character_id":"hero","bbox":[.1,.1,.7,.8],
                           "landmarks":{"head_center":{"x":.5,"y":.2,"visibility":1},
                                        "neck":{"x":.5,"y":.35,"visibility":1}}}]}

class CartoonPosePreparationTests(unittest.TestCase):
    def test_one_command_prepares_splits_and_yolo_export(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); images=root/"images"; images.mkdir()
            rows=[]
            for video in ("source-a","source-b","source-c","source-d","source-e","source-f"):
                name=f"{video}-0.jpg";(images/name).write_bytes(b"img")
                rows.append(frame(video,0))
            report=prepare({"frames":rows},images,root/"prepared",seed=3,min_character_instances=1)
            self.assertIn(report["status"],("ready_for_human_review","exported_with_review_warnings"))
            self.assertTrue((root/"prepared"/"splits.json").is_file())
            self.assertTrue((root/"prepared"/"quality-audit.json").is_file())
            self.assertTrue((root/"prepared"/"yolo-dataset"/"dataset.yaml").is_file())
            self.assertFalse(report["training_started"])\n            self.assertFalse(report["training_ready"])\n            self.assertTrue((root/"prepared"/"training-readiness.json").is_file())
            self.assertEqual(set(report["source_video_split"].values()),{"train","validation","test"})

    def test_rejects_video_leakage_through_grouped_split_invariant(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);images=root/"images";images.mkdir()
            rows=[]
            for video in ("a","b","c"):
                name=f"{video}-0.jpg";(images/name).write_bytes(b"img");rows.append(frame(video,0))
            report=prepare({"frames":rows},images,root/"out",seed=4,min_character_instances=1)
            mapping=report["source_video_split"]
            self.assertEqual(len(set(mapping.values())),3)

    def test_strict_audit_gate_blocks_incomplete_landmark_coverage(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);images=root/"images";images.mkdir()
            rows=[]
            for video in ("a","b","c"):
                name=f"{video}.jpg";(images/name).write_bytes(b"img");rows.append(frame(video,0))
            with self.assertRaises(ValueError):
                prepare({"frames":rows},images,root/"out",min_character_instances=1,require_clean_audit=True)

    def test_blocks_invalid_annotations(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            with self.assertRaises(ValueError):
                prepare({"frames":[{"source_video":"a","frame_index":0}]},root,root/"out")

if __name__=="__main__":unittest.main()
