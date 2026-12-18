import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from knowledge_auditor import audit_agent_output, audit_pipeline, create_correction_candidate


class KnowledgeAuditorTests(unittest.TestCase):
    def _receipt(self, agent, domains):
        return {"agent": agent, "knowledge_receipt": {
            "supplied_domains": domains,
            "domain_versions": {name: "1.0" for name in domains},
            "status": "acknowledged", "missing_required_domains": []
        }}

    def test_storyboard_wrong_panel_count_is_blocked(self):
        item = self._receipt("visual-storyboard", ["camera", "action_motion", "character_performance"])
        item["payload"] = {"panels": [{"panel": 1}], "layout": "2x2"}
        report = audit_agent_output(item, "Noktebin")
        self.assertEqual(report["decision"], "blocked")
        self.assertIn("storyboard.panel_count", [x["rule_id"] for x in report["findings"]])

    def test_valid_four_panel_storyboard_passes_deterministic_checks(self):
        item = self._receipt("visual-storyboard", ["camera", "action_motion", "character_performance"])
        item["payload"] = {"layout": "2x2", "panels": [
            {"panel": n, "time": str(n), "visual": "scene", "camera": "wide",
             "on_screen_text": ""} for n in range(1, 5)]}
        report = audit_agent_output(item, "Noktebin")
        self.assertEqual(report["decision"], "deterministic_checks_passed")
        self.assertEqual(report["semantic_review"]["status"], "not_performed")

    def test_missing_receipt_blocks(self):
        report = audit_agent_output({"agent": "audio-director", "payload": {"cue_sheet": []}}, "Noktebin")
        self.assertEqual(report["decision"], "blocked")

    def test_exact_approved_constraint_is_checked(self):
        item = {"agent": "visual-prompt-builder", "payload": {"layout": "2x2"}}
        report = audit_agent_output(item, expected={"exact_layout": "2x2"})
        self.assertIn("approved.exact.layout", [x["rule_id"] for x in report["findings"]])

    def test_pipeline_reports_block_if_any_agent_fails(self):
        report = audit_pipeline([{"agent": "visual-storyboard", "payload": {"panels": []}}])
        self.assertEqual(report["decision"], "blocked")

    def test_correction_requires_human_approval(self):
        with self.assertRaises(PermissionError):
            create_correction_candidate("visual-storyboard", "rule.a", "problem", "fix")
        candidate = create_correction_candidate("visual-storyboard", "rule.a", "problem", "fix",
                                                 human_approved=True)
        self.assertFalse(candidate["automatic_knowledge_mutation"])
        self.assertEqual(candidate["status"], "pending_maintainer_review")


if __name__ == "__main__":
    unittest.main()
