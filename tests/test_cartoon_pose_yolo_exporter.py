import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from export_cartoon_pose_yolo_dataset import export_dataset,LANDMARKS,FLIP_IDX,_validate_split_payload

def make_frame(video,index,image,character="fox",x=.5):
    return {"source_video":video,"frame_index":index,"image":image,"characters":[{
        "character_id":character,"class_name":"cartoon_character","bbox":[.1,.1,.6,.7],
        "landmarks":{"head_center":{"x":x,"y":.2,"visibility":1},
                     "neck":{"x":.5,"y":.3,"visibility":.2}}}]}

class CartoonPoseYoloExporterTests(unittest.TestCase):
    def test_exports_images_labels_yaml_and_metadata(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); imgs=root/"frames"; imgs.mkdir()
            frames={}
            for video,split in (("v1","train"),("v2","validation"),("v3","test")):
                name=f"{video}-0.jpg"; (imgs/name).write_bytes(b"test-image")
                frames[split]=[make_frame(video,0,name)]
            out=root/"out"
            report=export_dataset({"splits":frames},imgs,out)
            self.assertEqual(report["kpt_shape"],[15,3])
            self.assertEqual(report["flip_idx"],FLIP_IDX)
            for split in ("train","validation","test"):
                self.assertEqual(report["splits"][split]["images"],1)
                image=list((out/"images"/split).glob("*.jpg"))[0]
                label=(out/"labels"/split/(image.stem+".txt")).read_text().strip().split()
                self.assertEqual(len(label),5+15*3)
                self.assertEqual(label[0],"0")
                self.assertEqual(label[7],"2")
                self.assertEqual(label[10],"1")
                self.assertTrue(image.exists())
            yaml=(out/"dataset.yaml").read_text()
            self.assertIn("kpt_shape: [15, 3]",yaml)
            self.assertIn("flip_idx:",yaml)

    def test_multiple_characters_share_one_image_label_file(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td); (root/"a.jpg").write_bytes(b"x")
            f=make_frame("v1",0,"a.jpg")
            f["characters"].append(make_frame("v1",0,"a.jpg","b")["characters"][0])
            payload={"splits":{"train":[f],"validation":[make_frame("v2",0,"a.jpg")],"test":[make_frame("v3",0,"a.jpg")]}}
            report=export_dataset(payload,root,root/"out")
            self.assertEqual(report["splits"]["train"]["instances"],2)
            label=next((root/"out"/"labels"/"train").glob("*.txt"))
            self.assertEqual(len(label.read_text().strip().splitlines()),2)

    def test_blocks_source_video_leakage(self):
        payload={"splits":{"train":[make_frame("v1",0,"a.jpg")],
                           "validation":[make_frame("v1",1,"b.jpg")],
                           "test":[make_frame("v3",0,"c.jpg")]}}
        self.assertTrue(any("leakage" in e for e in _validate_split_payload(payload)))

    def test_blocks_missing_image(self):
        with tempfile.TemporaryDirectory() as td:
            payload={"splits":{"train":[make_frame("v1",0,"missing.jpg")],
                               "validation":[make_frame("v2",0,"missing.jpg")],
                               "test":[make_frame("v3",0,"missing.jpg")]}}
            with self.assertRaises(FileNotFoundError): export_dataset(payload,td,Path(td)/"out")

    def test_same_basename_in_different_source_video_folders_does_not_collide(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td)
            frames={}
            for video in ("v1","v2","v3","v4"):
                folder=root/video;folder.mkdir()
                (folder/"frame.jpg").write_bytes(video.encode())
            frames={"train":[make_frame("v1",0,"v1/frame.jpg"),make_frame("v2",0,"v2/frame.jpg")],
                    "validation":[make_frame("v3",0,"v3/frame.jpg")],
                    "test":[make_frame("v4",0,"v4/frame.jpg")]}
            report=export_dataset({"splits":frames},root,root/"out")
            self.assertEqual(report["splits"]["train"]["images"],2)
            exported=list((root/"out"/"images"/"train").glob("*.jpg"))
            self.assertEqual(len(exported),2)
            self.assertNotEqual(exported[0].name,exported[1].name)

    def test_flip_indices_are_involutive(self):
        self.assertEqual([FLIP_IDX[i] for i in FLIP_IDX],list(range(len(LANDMARKS))))

    def test_blocks_unknown_landmark(self):
        frame=make_frame("v1",0,"a.jpg"); frame["characters"][0]["landmarks"]["tail"]={"x":.4,"y":.4}
        payload={"splits":{"train":[frame],"validation":[make_frame("v2",0,"b.jpg")],"test":[make_frame("v3",0,"c.jpg")]}}
        self.assertTrue(any("unknown landmarks" in e for e in _validate_split_payload(payload)))

if __name__=="__main__": unittest.main()
