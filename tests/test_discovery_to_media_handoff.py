import unittest

from core.discovery import SPECIALIST_ROLES
from core.discovery_runner import run_discovery_round
from core.scene_media_plan import scene_plan_from_approved_discovery_data
from tools.approve_discovery import approve_document


class HandoffFakeClient:
    def complete_json(self, system_prompt, payload):
        role = next(role for role in SPECIALIST_ROLES if role in system_prompt)
        proposal = {
            "purpose": "Explain a subject accurately",
            "audience": "General viewers",
            "hook": "A clear question",
            "central_question": "What does the evidence show?",
            "tone": "Neutral",
            "visual_style": "Editorial documentary",
        }
        if role == "art_director":
            proposal["scene_media_requirements"] = [{
                "scene_id": "01-opening",
                "query": "wide establishing image for the subject",
                "visual_purpose": "Introduce the setting",
            }]
        return proposal


class DiscoveryToMediaHandoffTests(unittest.TestCase):
    def test_local_discovery_explicit_approval_then_scene_media_tasks(self):
        discovery = run_discovery_round(
            HandoffFakeClient(), "project-x", "test subject",
        )
        self.assertEqual(discovery["brief"]["status"], "discovery_complete")
        self.assertFalse(discovery["script_unlocked"])

        approved = approve_document(discovery)
        self.assertTrue(approved["script_unlocked"])
        tasks = scene_plan_from_approved_discovery_data(approved)
        self.assertEqual(len(tasks), 1)
        self.assertEqual(tasks[0]["scene_id"], "01-opening")
        self.assertEqual(tasks[0]["query"], "wide establishing image for the subject")


if __name__ == "__main__":
    unittest.main()
