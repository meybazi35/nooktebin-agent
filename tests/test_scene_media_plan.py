import unittest
from core.scene_media_plan import build_scene_media_tasks, tasks_as_dicts, scene_plan_from_approved_discovery, scene_plan_from_approved_discovery_data
from core.discovery import build_discovery_brief, approve_discovery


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


    def test_discovery_must_be_approved_before_scene_media_plan(self):
        answers = {
            "purpose": "Explain a topic",
            "audience": "General viewers",
            "hook": "A clear hook",
            "central_question": "What is true?",
            "tone": "Neutral",
            "visual_style": "Documentary",
        }
        contribution = {"role": "art_director", "scene_media_requirements": [
            {"scene_id": "01", "query": "factory exterior"}
        ]}
        brief = build_discovery_brief("project", "topic", [contribution], known_answers=answers)
        with self.assertRaises(ValueError):
            scene_plan_from_approved_discovery(brief)
        approve_discovery(brief, True)
        tasks = scene_plan_from_approved_discovery(brief)
        self.assertEqual(tasks[0]["query"], "factory exterior")

    def test_approved_discovery_without_explicit_media_requirements_is_rejected(self):
        answers = {
            "purpose": "Explain a topic",
            "audience": "General viewers",
            "hook": "A clear hook",
            "central_question": "What is true?",
            "tone": "Neutral",
            "visual_style": "Documentary",
        }
        brief = build_discovery_brief("project", "topic", [], known_answers=answers)
        approve_discovery(brief, True)
        with self.assertRaises(ValueError):
            scene_plan_from_approved_discovery(brief)


    def test_serialized_discovery_requires_explicit_approval(self):
        data = {
            "status": "discovery_complete",
            "user_approved": False,
            "scene_media_requirements": [{"scene_id": "s1", "query": "studio"}],
        }
        with self.assertRaises(ValueError):
            scene_plan_from_approved_discovery_data(data)
        data["user_approved"] = True
        tasks = scene_plan_from_approved_discovery_data(data)
        self.assertEqual(tasks[0]["query"], "studio")

    def test_discovery_cli_envelope_is_accepted_only_after_nested_approval(self):
        data = {
            "brief": {
                "status": "discovery_complete",
                "user_approved": False,
                "scene_media_requirements": [{"scene_id": "s1", "query": "opening scene"}],
            },
            "contributions": [],
            "script_unlocked": False,
        }
        with self.assertRaises(ValueError):
            scene_plan_from_approved_discovery_data(data)
        data["brief"]["user_approved"] = True
        tasks = scene_plan_from_approved_discovery_data(data)
        self.assertEqual(tasks[0]["query"], "opening scene")

    def test_rejects_non_list_plan(self):
        with self.assertRaises(ValueError):
            build_scene_media_tasks({"scene": "one"})


if __name__ == "__main__":
    unittest.main()
