import unittest

from core.discovery import SPECIALIST_ROLES
from core.discovery_runner import run_discovery_round


class FakeClient:
    def __init__(self, fail_role=None):
        self.calls = []
        self.fail_role = fail_role

    def complete_json(self, system_prompt, payload):
        role = next(role for role in SPECIALIST_ROLES if role in system_prompt)
        self.calls.append(role)
        if role == self.fail_role:
            raise RuntimeError("private provider details must not leak")
        return {
            "purpose": "Explain the subject accurately",
            "audience": "General viewers",
            "hook": "A clear question",
            "central_question": "What does the evidence show?",
            "tone": "Calm and evidence-led",
            "visual_style": "Editorial documentary",
            "research_scope": ["Check primary sources"] if role == "researcher" else [],
            "source_plan": ["Official documentation"] if role == "researcher" else [],
            "scene_media_requirements": (
                [{"scene_id": "opening", "query": "topic establishing image"}]
                if role == "art_director" else []
            ),
        }


class DiscoveryRunnerTests(unittest.TestCase):
    def test_runs_eight_distinct_role_prompts_without_auto_approval(self):
        client = FakeClient()
        result = run_discovery_round(
            client, "project-x", "test topic",
            user_constraints=["Do not change the premise"],
        )
        self.assertEqual(len(client.calls), 8)
        self.assertEqual(len(result["completed_roles"]), 8)
        self.assertEqual(result["execution_mode"], "single_local_model_with_specialist_role_prompts")
        self.assertEqual(result["brief"]["status"], "discovery_complete")
        self.assertFalse(result["brief"]["user_approved"])
        self.assertFalse(result["script_unlocked"])
        self.assertEqual(result["brief"]["user_constraints"], ["Do not change the premise"])

    def test_any_failed_role_keeps_discovery_incomplete(self):
        client = FakeClient(fail_role="researcher")
        result = run_discovery_round(client, "project-x", "test topic")
        self.assertIn("researcher", result["failed_roles"])
        self.assertEqual(result["brief"]["status"], "discovery_incomplete")
        self.assertIn("role:researcher", result["brief"]["missing_fields"])
        self.assertFalse(result["script_unlocked"])
        self.assertNotIn("private provider details", str(result))


if __name__ == "__main__":
    unittest.main()
