import sys
import unittest
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from cartoon_pose_identity_tracker import assign_track_ids

def frame(index, boxes):
    return {"source_video": "clip.mp4", "frame_index": index,
            "characters": [{"character_id": f"det-{i}", "bbox": box, "landmarks": {}}
                           for i, box in enumerate(boxes)]}

class IdentityTrackerTests(unittest.TestCase):
    def test_tracks_two_moving_characters_consistently(self):
        frames = [frame(0, [[.1,.1,.2,.3],[.7,.1,.2,.3]]),
                  frame(1, [[.14,.1,.2,.3],[.66,.1,.2,.3]])]
        tracked, report = assign_track_ids(frames)
        first = [c["character_id"] for c in tracked[0]["characters"]]
        second = [c["character_id"] for c in tracked[1]["characters"]]
        self.assertEqual(first, second)
        self.assertEqual(report["track_count"], 2)

    def test_reconnects_after_short_detection_gap(self):
        frames = [frame(0, [[.2,.2,.2,.3]]), frame(1, []), frame(2, [[.22,.2,.2,.3]])]
        tracked, report = assign_track_ids(frames, max_missed_frames=1)
        self.assertEqual(tracked[0]["characters"][0]["character_id"],
                         tracked[2]["characters"][0]["character_id"])
        self.assertEqual(report["track_count"], 1)

    def test_starts_new_track_after_long_gap(self):
        frames = [frame(0, [[.2,.2,.2,.3]]), frame(1, []), frame(2, []), frame(3, [[.22,.2,.2,.3]])]
        tracked, report = assign_track_ids(frames, max_missed_frames=1)
        self.assertNotEqual(tracked[0]["characters"][0]["character_id"],
                            tracked[3]["characters"][0]["character_id"])

    def test_preserves_detection_id(self):
        tracked, _ = assign_track_ids([frame(0, [[.1,.1,.2,.3]])])
        self.assertEqual(tracked[0]["characters"][0]["detection_id"], "det-0")

    def test_rejects_invalid_thresholds(self):
        with self.assertRaises(ValueError):
            assign_track_ids([], max_center_distance=0)

if __name__ == "__main__":
    unittest.main()
