import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from agent_quality_evaluator import evaluate_review, build_quality_dashboard, rubric_for


class AgentQualityEvaluatorTests(unittest.TestCase):
    def make_review(self, score, idx, approved=True):
        return evaluate_review({
            "agent": "visual-storyboard", "project": "Noktebin",
            "review_id": str(idx), "source": "human",
            "human_approved": approved, "reviewer": "reviewer-1" if approved else "",
            "scores": {key: score for key in rubric_for("visual-storyboard")},
            "recorded_at": f"2026-12-{idx:02d}T10:00:00Z",
        })

    def test_weighted_score_and_approval_gate(self):
        item = evaluate_review({
            "agent": "visual-storyboard", "scores": {"continuity": 5, "timing": 3},
            "source": "human", "human_approved": True, "reviewer": "qa-reviewer",
        }, recorded_at="2026-12-01T00:00:00Z")
        self.assertEqual(item["status"], "approved")
        self.assertEqual(item["weighted_score_5"], 4.09)
        pending = evaluate_review({
            "agent": "visual-storyboard", "scores": {"continuity": 5},
            "source": "vision_model", "human_approved": False,
        })
        self.assertEqual(pending["status"], "pending_human_review")
        self.assertIsNone(pending["reviewer"])

    def test_unapproved_reviews_never_enter_dashboard(self):
        records = [self.make_review(5, 1, False)]
        report = build_quality_dashboard(records)
        self.assertEqual(report["approved_reviews"], 0)
        self.assertEqual(report["excluded_unapproved_reviews"], 1)
        self.assertEqual(report["agents"], {})

    def test_trend_requires_four_human_approved_reviews(self):
        rows = [self.make_review(2, 1), self.make_review(2, 2),
                self.make_review(4, 3), self.make_review(4, 4)]
        report = build_quality_dashboard(rows)
        item = report["agents"]["visual-storyboard"]
        self.assertEqual(item["status"], "assessed")
        self.assertEqual(item["trend"], "improving")
        self.assertEqual(item["change_points"], 2.0)

    def test_small_sample_is_not_scored_as_trend(self):
        rows = [self.make_review(4, 1), self.make_review(5, 2)]
        item = build_quality_dashboard(rows)["agents"]["visual-storyboard"]
        self.assertEqual(item["status"], "insufficient_sample")
        self.assertIsNone(item["average_score_5"])

    def test_invalid_scores_and_missing_reviewer_rejected(self):
        with self.assertRaises(ValueError):
            evaluate_review({"agent": "generic", "scores": {"task_fit": 6}})
        with self.assertRaises(ValueError):
            evaluate_review({
                "agent": "generic", "scores": {"task_fit": 4},
                "human_approved": True, "reviewer": "",
            })


if __name__ == "__main__":
    unittest.main()
