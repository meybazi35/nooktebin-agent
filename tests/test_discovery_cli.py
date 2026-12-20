import json
import tempfile
import unittest
from pathlib import Path

from tools.run_discovery import main


class FakeClient:
    def __init__(self, base_url, model):
        self.base_url = base_url
        self.model = model

    def complete_json(self, system_prompt, payload):
        return {
            "purpose": "Explain a subject",
            "audience": "General viewers",
            "hook": "A clear question",
            "central_question": "What is known?",
            "tone": "Neutral",
            "visual_style": "Editorial",
        }


class DiscoveryCLITests(unittest.TestCase):
    def test_cli_writes_unapproved_discovery_json(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "input.json"
            output = Path(temp) / "nested" / "result.json"
            source.write_text(json.dumps({
                "project_id": "test-project",
                "topic": "test topic",
                "user_constraints": ["Preserve the premise"],
            }), encoding="utf-8")
            code = main([str(source), str(output)], client_factory=FakeClient)
            self.assertEqual(code, 0)
            result = json.loads(output.read_text(encoding="utf-8"))
        self.assertEqual(result["brief"]["status"], "discovery_complete")
        self.assertFalse(result["brief"]["user_approved"])
        self.assertFalse(result["script_unlocked"])
        self.assertEqual(len(result["completed_roles"]), 8)

    def test_cli_rejects_non_object_input(self):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / "input.json"
            output = Path(temp) / "result.json"
            source.write_text("[]", encoding="utf-8")
            self.assertEqual(main([str(source), str(output)], client_factory=FakeClient), 2)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
