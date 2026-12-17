import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from studio.store import StudioStore
from studio.visual_library import build_visual_library_plan


class VisualLibraryTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = StudioStore(Path(self.tmp.name) / "studio.sqlite3")
        self.project_id = self.store.create_project("آزمایش موشن", {"topic": "آزمایش موشن"})

    def tearDown(self):
        self.tmp.cleanup()

    def test_plan_reports_missing_categories_and_requires_review(self):
        plan = build_visual_library_plan(self.store, self.project_id, "ویدیوی آزمایشی")
        self.assertEqual(set(plan["missing_categories"]), {"characters", "environments", "vfx", "typography", "audio"})
        self.assertTrue(plan["human_review_required"])

    def test_only_approved_resources_are_reusable(self):
        self.store.add_resource(
            title="Character design reference sheet",
            kind="image",
            description="character design reference sheet turnaround expressions poses",
            status="pending_review",
            project_id=None,
        )
        plan = build_visual_library_plan(self.store, self.project_id, "ویدیوی آزمایشی")
        characters = next(x for x in plan["categories"] if x["key"] == "characters")
        self.assertFalse(characters["available"])
        self.store.add_resource(
            title="Approved character reference",
            kind="image",
            description="character design reference sheet turnaround expressions poses",
            status="approved",
            project_id=None,
        )
        plan = build_visual_library_plan(self.store, self.project_id, "ویدیوی آزمایشی")
        characters = next(x for x in plan["categories"] if x["key"] == "characters")
        self.assertTrue(characters["available"])
        self.assertEqual(characters["approved_resources"][0]["status"], "approved")


if __name__ == "__main__":
    unittest.main()
