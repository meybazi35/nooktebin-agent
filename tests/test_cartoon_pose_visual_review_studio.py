import unittest
from pathlib import Path

class CartoonPoseVisualReviewStudioTests(unittest.TestCase):
    def test_review_studio_is_local_and_contains_required_landmark_schema(self):
        path=Path(__file__).resolve().parents[1]/"tools"/"cartoon_pose_review_studio.html"
        content=path.read_text(encoding="utf-8")
        self.assertIn("head_center",content)
        self.assertIn("ankle_right",content)
        self.assertIn("Export review report",content)
        self.assertIn("URL.createObjectURL",content)
        self.assertNotIn("<script src=",content)
        self.assertNotIn("fetch(",content)

if __name__=="__main__":unittest.main()
