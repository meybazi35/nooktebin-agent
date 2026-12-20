import unittest
from core.scene_media_plan import build_scene_media_tasks, tasks_as_dicts


class SceneMediaPlanTests(unittest.TestCase):
    def test_builds_scene_tasks_without_changing_user_queries(self):
        plan = [
            {"scene_id": "01-opening", "query": "Butan water heater exterior",
             "visual_purpose": "Opening establishing shot", "must_verify": "Brand/model"},
            {"scene_id": "02-detail", "query": "copper heat exchanger close-up"},
        ]
        tasks = build_scene_media_tasks(plan)
        self.assertEqual(len(tasks), 2)
        self.assertEqual(tasks[0].query, "Butan water heater exterior")
        self.assertEqual(tasks[1].scene_id, "02-detail")
        self.assertEqual(tasks_as_dicts(tasks)[0]["visual_purpose"], "Opening establishing shot")

    def test_rejects_missing_query(self):
        with self.assertRaises(ValueError):
            build_scene_media_tasks([{"scene_id": "one"}])

    def test_rejects_duplicate_ids_after_normalization(self):
        with self.assertRaises(ValueError):
            build_scene_media_tasks([
                {"scene_id": "Scene One", "query": "first"},
                {"scene_id": "scene-one", "query": "second"},
            ])

    def test_rejects_too_many_scenes(self):
        with self.assertRaises(ValueError):
            build_scene_media_tasks([{"query": "x"}] * 3, max_scenes=2)

    def test_rejects_non_list_plan(self):
        with self.assertRaises(ValueError):
            build_scene_media_tasks({"scene": "one"})


if __name__ == "__main__":
    unittest.main()
