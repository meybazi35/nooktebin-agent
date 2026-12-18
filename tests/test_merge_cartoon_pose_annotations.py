import json,sys,tempfile,unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from merge_cartoon_pose_annotations import merge_exports

class MergeCartoonPoseAnnotationsTests(unittest.TestCase):
    def test_merges_videos_with_same_frame_filename_without_collision(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);roots=[]
            for video in ("episode-a","episode-b"):
                folder=root/video;folder.mkdir();(folder/"frame-0000000.jpg").write_bytes(video.encode());roots.append(folder)
            inputs=[]
            for video in ("episode-a","episode-b"):
                path=root/f"{video}.json"
                path.write_text(json.dumps({"frames":[{"source_video":video,"frame_index":0,
                    "image":"frame-0000000.jpg","characters":[]}]}),encoding="utf-8")
                inputs.append(path)
            report=merge_exports(inputs,roots,root/"merged.json",root/"merged-images")
            payload=json.loads((root/"merged.json").read_text())
            self.assertEqual(report["frames"],2)
            self.assertEqual(len({f["image"] for f in payload["frames"]}),2)
            self.assertEqual(len(list((root/"merged-images").glob("*.jpg"))),2)

    def test_blocks_duplicate_source_video_frame(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);images=root/"images";images.mkdir();(images/"f.jpg").write_bytes(b"x")
            files=[]
            for n in (1,2):
                path=root/f"{n}.json";path.write_text(json.dumps({"frames":[{"source_video":"same","frame_index":0,"image":"f.jpg"}]}));files.append(path)
            with self.assertRaises(ValueError):
                merge_exports(files,[images,images],root/"merged.json",root/"out")

    def test_requires_matching_roots_and_inputs(self):
        with self.assertRaises(ValueError):
            merge_exports(["a.json"],[], "out.json","images")

    def test_missing_image_blocks_merge(self):
        with tempfile.TemporaryDirectory() as td:
            root=Path(td);path=root/"a.json"
            path.write_text(json.dumps({"frames":[{"source_video":"a","frame_index":0,"image":"missing.jpg"}]}))
            with self.assertRaises(FileNotFoundError):
                merge_exports([path],[root],root/"merged.json",root/"out")

if __name__=="__main__":unittest.main()
