import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from knowledge_correction_loop import (
    propose_correction, review_correction, build_learning_record
)


class KnowledgeCorrectionLoopTests(unittest.TestCase):
    def setUp(self):
        self.report = {
            "agent": "visual-storyboard", "project": "Noktebin",
            "findings": [{
                "rule_id": "storyboard.panel_count", "status": "fail",
                "severity": "critical", "evidence": {"actual": 3, "expected": 4},
                "message": "تعداد قاب‌ها نادرست است."
            }]
        }

    def test_candidate_requires_a_real_failed_finding(self):
        with self.assertRaises(ValueError):
            propose_correction(self.report, "missing.rule", "change", "reason")
        with self.assertRaises(ValueError):
            propose_correction({"agent": "x", "findings": [
                {"rule_id": "ok", "status": "pass"}]}, "ok", "change", "reason")

    def test_candidate_waits_for_human_review(self):
        candidate = propose_correction(self.report, "storyboard.panel_count",
                                       "Require exactly four panels", "Matches storyboard contract")
        self.assertEqual(candidate["status"], "awaiting_human_review")
        self.assertEqual(candidate["knowledge_mutation"], "not_performed")

    def test_approval_prepares_patch_but_does_not_mutate_knowledge(self):
        candidate = propose_correction(self.report, "storyboard.panel_count",
                                       "Require exactly four panels", "Matches contract")
        reviewed = review_correction(candidate, "1.2.3", "maintainer", True,
                                      "Add regression test for three-panel rejection")
        self.assertEqual(reviewed["status"], "approved_proposal_ready")
        self.assertEqual(reviewed["change_proposal"]["to_version"], "1.2.4")
        self.assertFalse(reviewed["change_proposal"]["apply_automatically"])
        self.assertEqual(reviewed["knowledge_mutation"], "not_performed")

    def test_rejection_does_not_create_change_proposal(self):
        candidate = propose_correction(self.report, "storyboard.panel_count", "change", "reason")
        reviewed = review_correction(candidate, "1.2.3", "maintainer", False, "Keep current behavior")
        self.assertEqual(reviewed["status"], "rejected")
        self.assertIsNone(reviewed["change_proposal"])

    def test_review_is_single_use(self):
        candidate = propose_correction(self.report, "storyboard.panel_count", "change", "reason")
        reviewed = review_correction(candidate, "1.2.3", "maintainer", True, "test")
        with self.assertRaises(ValueError):
            review_correction(reviewed, "1.2.3", "maintainer", True, "test")

    def test_semver_required(self):
        candidate = propose_correction(self.report, "storyboard.panel_count", "change", "reason")
        with self.assertRaises(ValueError):
            review_correction(candidate, "latest", "maintainer", True, "test")

    def test_learning_record_requires_reviewed_candidate(self):
        candidate = propose_correction(self.report, "storyboard.panel_count", "change", "reason")
        with self.assertRaises(ValueError):
            build_learning_record(candidate)
        reviewed = review_correction(candidate, "1.0.0", "maintainer", True, "test")
        record = build_learning_record(reviewed)
        self.assertEqual(record["decision"], "approved_proposal_ready")
        self.assertEqual(record["knowledge_mutation"], "not_performed")


if __name__ == "__main__":
    unittest.main()
