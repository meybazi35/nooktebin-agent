import sys, unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cartoon_pose_dataset import validate_dataset, split_by_source_video

def frame(video, index):
    return {"source_video": video, "frame_index": index, "image": f"{video}-{index}.png",
            "characters": [{"character_id": "hero", "bbox": [.1,.1,.5,.7],
                            "landmarks": {"head_center": {"x": .4, "y": .2, "visibility": 1.0},
                                          "neck": {"x": .4, "y": .3}}}]}

class CartoonPoseDatasetTests(unittest.TestCase):
    def test_valid_annotations(self):
        report = validate_dataset({"frames": [frame("a",0), frame("b",0), frame("c",0)]})
        self.assertTrue(report["valid"])
        self.assertEqual(report["summary"]["source_videos"], 3)

    def test_rejects_out_of_range_landmark(self):
        item = frame("a",0); item["characters"][0]["landmarks"]["head_center"]["x"] = 1.4
        report = validate_dataset({"frames": [item]})
        self.assertFalse(report["valid"])
        self.assertTrue(any("normalized x and y" in e for e in report["errors"]))

    def test_rejects_duplicate_character_id_in_frame(self):
        item = frame("a",0); item["characters"].append(dict(item["characters"][0]))
        self.assertFalse(validate_dataset({"frames": [item]})["valid"])

    def test_split_keeps_each_source_video_in_one_partition(self):
        payload = {"frames": [frame(v,i) for v in "abcdef" for i in range(4)]}
        split = split_by_source_video(payload, seed=9)
        membership = {}
        for partition, frames in split["splits"].items():
            for item in frames:
                membership.setdefault(item["source_video"], set()).add(partition)
        self.assertTrue(all(len(parts) == 1 for parts in membership.values()))
        self.assertEqual(set(membership), set("abcdef"))

    def test_split_is_deterministic(self):
        payload = {"frames": [frame(v,0) for v in "abcdef"]}
        self.assertEqual(split_by_source_video(payload), split_by_source_video(payload))

    def test_requires_three_video_groups(self):
        with self.assertRaises(ValueError):
            split_by_source_video({"frames": [frame("a",0), frame("b",0)]})

if __name__ == "__main__": unittest.main()
