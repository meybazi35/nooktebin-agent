import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
try:
    import cv2
    import numpy as np
except ImportError:
    cv2=None
from cartoon_sticker_tracker import detect_stickers,_assign_ids

@unittest.skipIf(cv2 is None,"OpenCV and NumPy are optional dependencies")
class CartoonStickerTrackerTests(unittest.TestCase):
    def test_detects_distinct_saturated_sticker_colors(self):
        frame=np.zeros((300,500,3),dtype=np.uint8)
        cv2.rectangle(frame,(40,70),(75,150),(0,0,255),-1)
        cv2.rectangle(frame,(140,70),(175,150),(255,220,0),-1)
        cv2.rectangle(frame,(240,70),(275,150),(220,60,180),-1)
        found=detect_stickers(frame,cv2,min_component_area=30,join_gap=20)
        self.assertEqual({x["color"] for x in found},{"red","cyan","purple"})
        self.assertTrue(all(x["bbox"][2]>20 and x["bbox"][3]>40 for x in found))

    def test_nearby_same_color_detection_keeps_track_id(self):
        first=[{"color":"red","center":[100,100]}]
        ids,next_id=_assign_ids(first,{},1,50); track=ids[0]
        ids2,next_id2=_assign_ids([{"color":"red","center":[110,105]}],
          {track:{"color":"red","center":[100,100]}},next_id,50)
        self.assertEqual(ids2[0],track); self.assertEqual(next_id2,next_id)

    def test_color_change_does_not_reuse_identity(self):
        ids,_=_assign_ids([{"color":"cyan","center":[101,100]}],
          {"red-1":{"color":"red","center":[100,100]}},2,50)
        self.assertNotEqual(ids[0],"red-1")

    def test_velocity_prediction_handles_directional_motion(self):
        previous={"red-1":{"color":"red","center":[100,100],
          "velocity":[10,0],"last_frame":10,"area":1000}}
        detections=[{"color":"red","center":[120,100],"area":1000}]
        ids,_=_assign_ids(detections,previous,2,35,frame_index=12,max_gap_frames=3)
        self.assertEqual(ids[0],"red-1")

    def test_expired_track_is_not_reused_after_long_gap(self):
        previous={"red-1":{"color":"red","center":[100,100],
          "velocity":[0,0],"last_frame":1,"area":1000}}
        detections=[{"color":"red","center":[101,100],"area":1000}]
        ids,_=_assign_ids(detections,previous,2,50,frame_index=20,max_gap_frames=2)
        self.assertNotEqual(ids[0],"red-1")

if __name__=="__main__": unittest.main()
