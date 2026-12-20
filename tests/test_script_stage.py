import json
import tempfile
import unittest
from pathlib import Path

from core.discovery import SPECIALIST_ROLES
from core.script_stage import ScriptStageError, draft_script_from_approved_discovery
from tools.run_script_draft import main as run_script_draft_cli


class FakeScriptClient:
    def __init__(self):
        self.calls = 0

    def complete_json(self, system_prompt, payload):
        self.calls += 1
        self.payload = payload
        return {
            "title": "A careful explanation",
            "hook": "What does the evidence really show?",
            "scenes": [
                {"scene_id": "scene-1", "narration": "Introduce the question."},
                {"scene_id": "scene-2", "visual_description": "Show a neutral establishing image."},
            ],
            "extra_untrusted_field": "must not pass through",
        }


class ScriptStageTests(unittest.TestCase):
    def approved_wrapper(self):
        return {
            "brief": {
                "project_id": "project-x",
                "topic": "test topic",
                "status": "discovery_complete",
                "user_approved": True,
                "research_findings": [
                    {"claim": "Claim awaiting review", "review_status": "pending_human_review"},
                    {"claim": "Claim without source", "review_status": "needs_source"},
                ],
                "scene_media_requirements": [{"scene_id": "scene-1", "query": "opening image"}],
            },
            "completed_roles": list(SPECIALIST_ROLES),
            "failed_roles": [],
            "script_unlocked": True,
        }

    def test_script_draft_runs_only_after_approval_and_remains_unapproved(self):
        client = FakeScriptClient()
        result = draft_script_from_approved_discovery(client, self.approved_wrapper())
        self.assertEqual(client.calls, 1)
        self.assertEqual(result["status"], "script_draft")
        self.assertFalse(result["script_approved"])
        self.assertTrue(result["requires_human_review"])
        self.assertEqual(len(result["script"]["scenes"]), 2)
        self.assertEqual(len(result["fact_check_queue"]), 2)
        self.assertEqual(result["scene_media_requirements"][0]["query"], "opening image")
        self.assertNotIn("extra_untrusted_field", result["script"])

    def test_unapproved_or_incomplete_discovery_never_calls_model(self):
        client = FakeScriptClient()
        data = self.approved_wrapper()
        data["brief"]["user_approved"] = False
        with self.assertRaises(ScriptStageError):
            draft_script_from_approved_discovery(client, data)
        self.assertEqual(client.calls, 0)

    def test_wrapper_with_failed_or_missing_role_is_rejected(self):
        client = FakeScriptClient()
        data = self.approved_wrapper()
        data["failed_roles"] = ["researcher"]
        with self.assertRaises(ScriptStageError):
            draft_script_from_approved_discovery(client, data)
        data = self.approved_wrapper()
        data["completed_roles"].pop()
        with self.assertRaises(ScriptStageError):
            draft_script_from_approved_discovery(client, data)
        self.assertEqual(client.calls, 0)

    def test_cli_writes_reviewable_script_draft(self):
        class CliClient(FakeScriptClient):
            def __init__(self, base_url, model):
                super().__init__()
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "approved.json"
            output = Path(temp) / "script.json"
            source.write_text(json.dumps(self.approved_wrapper()), encoding="utf-8")
            code = run_script_draft_cli(
                [str(source), str(output)], client_factory=CliClient,
            )
            self.assertEqual(code, 0)
            result = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result["status"], "script_draft")
        self.assertFalse(result["script_approved"])

    def test_malformed_script_output_is_rejected(self):
        class BadClient:
            def complete_json(self, system_prompt, payload):
                return {"title": "No scenes", "hook": "Hook", "scenes": []}
        with self.assertRaises(ScriptStageError):
            draft_script_from_approved_discovery(BadClient(), self.approved_wrapper())


if __name__ == "__main__":
    unittest.main()
