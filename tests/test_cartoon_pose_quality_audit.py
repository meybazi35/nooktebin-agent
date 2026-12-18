import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_pose_quality_audit import audit_dataset

def frame(video,index,character="fox",bbox=None,landmarks=None):
    return {"source_video":video,"frame_index":index,"image":f"{video}-{index}.jpg",
            "characters":[{"character_id":character,"bbox":bbox or [.1,.1,.8,.8],
                           "landmarks":landmarks or {"head_center":{"x":.5,"y":.2,"visibility":1},
                                                     "neck":{"x":.5,"y":.35,"visibility":1}}}]}

class CartoonPoseQualityAuditTests(unittest.TestCase):
    def test_reports_coverage_per_character(self):
        rows=[frame(v,i) for v in ("a","b","c") for i in range(4)]
        report=audit_dataset({"frames":rows},min_character_instances=3)
        fox=next(x for x in report["per_character"] if x["character_id"]=="fox")
        self.assertEqual(fox["landmark_coverage"]["head_center"],1.0)
        self.assertEqual(fox["landmark_coverage"]["wrist_left"],0.0)
        self.assertEqual(report["status"],"review")

    def test_blocks_duplicate_video_frame(self):
        report=audit_dataset({"frames":[frame("a",1),frame("a",1)]})
        self.assertEqual(report["status"],"blocked")
        self.assertTrue(any("duplicate source_video/frame_index" in e for e in report["errors"]))

    def test_warns_when_landmark_outside_bbox(self):
        item=frame("a",0,landmarks={"head_center":{"x":.95,"y":.95}})
        report=audit_dataset({"frames":[item]})
        self.assertTrue(any("outside bbox" in w for w in report["warnings"]))

    def test_flags_low_visibility(self):
        item=frame("a",0,landmarks={"head_center":{"x":.5,"y":.2,"visibility":.1}})
        report=audit_dataset({"frames":[item]})
        self.assertTrue(any("low-visibility" in w for w in report["warnings"]))

    def test_invalid_coordinate_is_blocked(self):
        item=frame("a",0,landmarks={"head_center":{"x":2,"y":.2}})
        report=audit_dataset({"frames":[item]})
        self.assertEqual(report["status"],"blocked")

    def test_empty_dataset_is_blocked(self):
        self.assertEqual(audit_dataset({"frames":[]})["status"],"blocked")

    def test_invalid_threshold_rejected(self):
        with self.assertRaises(ValueError):
            audit_dataset({"frames":[]},min_landmark_coverage=2)

if __name__=="__main__": unittest.main()
