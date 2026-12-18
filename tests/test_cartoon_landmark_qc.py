import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from cartoon_landmark_qc import analyze_annotations, validate_annotations

class CartoonLandmarkQCTests(unittest.TestCase):
    def fixture(self):
        return {"schema_version":"1.0","fps":30,"frames":[
          {"frame":0,"characters":[{"track_id":"hero","landmarks":{
            "shoulder_left":[.2,.3],"elbow_left":[.3,.4],"wrist_left":[.4,.3],
            "hip_left":[.3,.6],"knee_left":[.3,.75],"ankle_left":[.3,.9]}}]},
          {"frame":3,"characters":[{"track_id":"hero","landmarks":{
            "shoulder_left":[.2,.3],"elbow_left":[.35,.35],"wrist_left":[.5,.25],
            "hip_left":[.3,.6],"knee_left":[.32,.74],"ankle_left":[.34,.88]}}]}
        ]}
    def test_computes_joint_paths_and_angles(self):
        report=analyze_annotations(self.fixture())
        hero=report["tracks"]["hero"]
        self.assertIn("elbow_left",hero["joint_metrics"])
        self.assertEqual(len(hero["joint_angles"]["elbow_left"]["samples"]),2)
        self.assertGreater(hero["joint_metrics"]["wrist_left"]["path_length_normalized"],0)
    def test_rejects_out_of_range_points(self):
        data=self.fixture(); data["frames"][0]["characters"][0]["landmarks"]["wrist_left"]=[1.2,.3]
        with self.assertRaises(ValueError): validate_annotations(data)
    def test_rejects_duplicate_character_id_in_frame(self):
        data=self.fixture(); data["frames"][0]["characters"].append(data["frames"][0]["characters"][0])
        with self.assertRaises(ValueError): validate_annotations(data)
    def test_low_confidence_points_are_excluded(self):
        data=self.fixture(); data["frames"][0]["characters"][0]["landmarks"]["wrist_left"]=[.4,.3,.1]
        report=analyze_annotations(data,confidence_threshold=.35)
        self.assertEqual(report["tracks"]["hero"]["joint_metrics"]["wrist_left"]["visible_observations"],1)

if __name__=="__main__": unittest.main()
