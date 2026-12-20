import unittest

from core.research_evidence import normalize_research_findings


class ResearchEvidenceTests(unittest.TestCase):
    def test_valid_source_is_pending_human_review_not_verified(self):
        findings = normalize_research_findings([{
            "claim": "A testable claim",
            "source_url": "https://example.org/report",
            "source_title": "Report",
            "excerpt": "Relevant passage",
        }])
        self.assertEqual(len(findings), 1)
        self.assertEqual(findings[0]["review_status"], "pending_human_review")
        self.assertEqual(findings[0]["source_url"], "https://example.org/report")

    def test_missing_or_invalid_source_is_flagged(self):
        findings = normalize_research_findings([
            {"claim": "Claim without source"},
            {"claim": "Bad URL", "source_url": "javascript:alert(1)"},
        ])
        self.assertEqual([x["review_status"] for x in findings],
                         ["needs_source", "needs_source"])
        self.assertEqual(findings[1]["source_url"], "")

    def test_duplicate_claim_and_source_is_removed(self):
        item = {"claim": "Same claim", "source_url": "https://example.org"}
        self.assertEqual(len(normalize_research_findings([item, item])), 1)

    def test_empty_claims_are_ignored_and_fields_are_bounded(self):
        findings = normalize_research_findings([
            {"claim": " ", "source_url": "https://example.org"},
            {"claim": "x" * 1500, "excerpt": "y" * 800},
        ])
        self.assertEqual(len(findings), 1)
        self.assertEqual(len(findings[0]["claim"]), 1000)
        self.assertEqual(len(findings[0]["excerpt"]), 500)


if __name__ == "__main__":
    unittest.main()
