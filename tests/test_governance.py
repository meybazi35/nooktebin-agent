import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from governance import AGENT_ORDER, MANDATORY_SKILLS, GovernanceError, load_agent_instructions, validate_agent_envelope
from pipeline import run_pipeline


class GovernanceTests(unittest.TestCase):
    def test_every_agent_loads_shared_role_and_three_qa_skills(self):
        for agent in AGENT_ORDER:
            with self.subTest(agent=agent):
                instructions, names = load_agent_instructions(agent)
                self.assertIn("SHARED AGENT CONTRACT", instructions)
                self.assertIn("ROLE SKILL", instructions)
                self.assertEqual(names[2:], list(MANDATORY_SKILLS))
                self.assertEqual(len(names), 5)

    def test_gate_rejects_missing_human_review(self):
        draft = {"agent": "yt-script", "status": "draft", "payload": {}, "warnings": [], "requires_human_review": False}
        with self.assertRaises(GovernanceError):
            validate_agent_envelope("yt-script", draft)

    def test_gate_rejects_wrong_agent_identity(self):
        draft = {"agent": "yt-viral", "status": "draft", "payload": {}, "warnings": [], "requires_human_review": True}
        with self.assertRaises(GovernanceError):
            validate_agent_envelope("yt-script", draft)

    def test_pipeline_records_governance_for_all_six_agents(self):
        result = run_pipeline({"topic": "امنیت دیجیتال", "sources": [], "takeaway": "بررسی منبع", "metrics": {}, "keywords": []})
        self.assertEqual(result["governance_status"], "passed")
        self.assertEqual(result["governance_agents_checked"], 6)
        self.assertFalse(result["publication_approved"])
        self.assertTrue(all(item["governance"]["gate"] == "passed" for item in result["outputs"]))
        self.assertTrue(all(item["requires_human_review"] is True for item in result["outputs"]))
        self.assertTrue(all(len(item["loaded_skills"]) == 5 for item in result["outputs"]))


if __name__ == "__main__":
    unittest.main()
