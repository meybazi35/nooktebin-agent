import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_pose_detector import map_keypoints, _iou, _track_instances

class CartoonPoseDetectorTests(unittest.TestCase):
    def test_maps_coco_points_and_derives_neck_and_hip_center(self):
        names=["nose","left_shoulder","right_shoulder","left_elbow","left_wrist",
          "right_elbow","right_wrist","left_hip","right_hip","left_knee","right_knee",
          "left_ankle","right_ankle"]
        values=[[.5,.1,.9],[.4,.3,.9],[.6,.3,.9],[.3,.4,.9],[.2,.5,.9],
          [.7,.4,.9],[.8,.5,.9],[.45,.6,.9],[.55,.6,.9],[.44,.75,.9],
          [.56,.75,.9],[.43,.9,.9],[.57,.9,.9]]
        mapped=map_keypoints(values,names,.25)
        self.assertIn("neck",mapped); self.assertIn("hip_center",mapped)
        self.assertAlmostEqual(mapped["neck"][0],.5)
        self.assertAlmostEqual(mapped["hip_center"][1],.6)
    def test_low_confidence_point_is_omitted(self):
        mapped=map_keypoints([[.2,.3,.1]],["nose"],.25)
        self.assertNotIn("head_center",mapped)
    def test_custom_map_supports_cartoon_specific_names(self):
        mapped=map_keypoints([[.5,.2,.9]],["head"],.2,{"head_center":"head"})
        self.assertIn("head_center",mapped)
    def test_iou_and_tracking(self):
        self.assertGreater(_iou([.1,.1,.3,.3],[.15,.15,.3,.3]),.4)
        instances=[{"bbox":[.1,.1,.3,.3],"landmarks":{}}]
        current,nxt=_track_instances(instances,{},1,0)
        self.assertEqual(instances[0]["track_id"],"cartoon-1")
        second=[{"bbox":[.11,.1,.3,.3],"landmarks":{}}]
        current2,nxt=_track_instances(second,current,nxt,5)
        self.assertEqual(second[0]["track_id"],"cartoon-1")

if __name__=="__main__": unittest.main()
