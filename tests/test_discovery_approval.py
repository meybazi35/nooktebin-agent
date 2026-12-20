import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
from core.discovery import SPECIALIST_ROLES
from tools.approve_discovery import approve_document


class DiscoveryApprovalCLITests(unittest.TestCase):
    def valid_document(self):
        return {
            "brief": {
                "status": "discovery_complete",
                "user_approved": False,
                "scene_media_requirements": [{"scene_id": "one", "query": "opening"}],
            },
            "completed_roles": list(SPECIALIST_ROLES),
            "failed_roles": [],
            "script_unlocked": False,
        }

    def test_explicit_approval_unlocks_only_a_complete_eight_role_brief(self):
        result = approve_document(self.valid_document())
        self.assertTrue(result["brief"]["user_approved"])
        self.assertTrue(result["script_unlocked"])
        self.assertEqual(result["approval_record"]["method"], "explicit_cli_flag")

    def test_missing_role_cannot_be_approved(self):
        data = self.valid_document()
        data["completed_roles"].pop()
        with self.assertRaises(ValueError):
            approve_document(data)

    def test_failed_or_incomplete_brief_cannot_be_approved(self):
        data = self.valid_document()
        data["failed_roles"] = ["researcher"]
        with self.assertRaises(ValueError):
            approve_document(data)
        data = self.valid_document()
        data["brief"]["status"] = "discovery_incomplete"
        with self.assertRaises(ValueError):
            approve_document(data)

    def test_approval_cli_runs_directly_from_tools_directory(self):
        result = subprocess.run(
            [sys.executable, str(ROOT / "tools" / "approve_discovery.py"), "--help"],
            capture_output=True, text=True, check=False,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--approve", result.stdout)

    def test_already_approved_document_is_not_reapproved(self):
        data = self.valid_document()
        data["brief"]["user_approved"] = True
        with self.assertRaises(ValueError):
            approve_document(data)


if __name__ == "__main__":
    unittest.main()
