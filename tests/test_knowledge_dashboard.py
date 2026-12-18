import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from knowledge_dashboard import build_dashboard, render_markdown


class KnowledgeDashboardTests(unittest.TestCase):
    def test_aggregates_findings_and_learning_events(self):
        audits = [{"agent": "visual-storyboard", "decision": "blocked", "findings": [
            {"rule_id": "camera.angle", "status": "fail"},
            {"rule_id": "camera.angle", "status": "fail"},
            {"rule_id": "layout", "status": "pass"},
            {"rule_id": "semantic", "status": "uncertain"},
        ]}]
        learning = [
            {"event_type": "knowledge_correction_review", "decision": "approved_proposal_ready"},
            {"event_type": "knowledge_correction_review", "decision": "rejected"},
        ]
        result = build_dashboard(audits, learning, {"camera": "1.2.0"})
        self.assertEqual(result["audit"]["checks"], 4)
        self.assertEqual(result["audit"]["deterministic_pass_rate_percent"], 25.0)
        self.assertEqual(result["audit"]["most_frequent_failures"][0], {"rule_id": "camera.angle", "count": 2})
        self.assertEqual(result["corrections"]["approved_proposals"], 1)
        self.assertEqual(result["domain_versions"]["camera"], "1.2.0")
        self.assertEqual(result["semantic_compliance"], "not_measured")

    def test_accepts_pipeline_wrapped_reports(self):
        result = build_dashboard([{"reports": [
            {"agent": "audio-director", "decision": "review",
             "findings": [{"rule_id": "audio.cue", "status": "pass"}]}
        ]}])
        self.assertEqual(result["source_counts"]["audit_reports"], 1)
        self.assertEqual(result["audit"]["passed"], 1)

    def test_counts_audit_run_events_and_projects(self):
        result = build_dashboard([{
            "event_type": "knowledge_audit_run", "project": "Noktebin",
            "run_id": "42", "reports": [
                {"agent": "visual-art-director", "decision": "review",
                 "findings": [{"rule_id": "style", "status": "pass"}]}
            ]
        }])
        self.assertEqual(result["runs"]["total"], 1)
        self.assertEqual(result["runs"]["projects"], {"Noktebin": 1})
        self.assertEqual(result["runs"]["run_ids"], ["42"])

    def test_missing_data_is_not_fabricated(self):
        result = build_dashboard()
        self.assertIsNone(result["audit"]["deterministic_pass_rate_percent"])
        self.assertEqual(result["audit"]["checks"], 0)
        self.assertEqual(result["corrections"]["approved_proposals"], 0)
        self.assertIn("اندازه‌گیری نشده", render_markdown(result))

    def test_agent_progress_compares_early_and_recent_runs(self):
        events = []
        statuses = ["fail", "fail", "pass", "pass"]
        for index, status in enumerate(statuses):
            events.append({"event_type": "knowledge_audit_run",
                "recorded_at": "2026-12-18T10:0%d:00+00:00" % index,
                "run_id": str(index), "reports": [{"agent": "audio-director",
                "decision": "review", "findings": [{"rule_id": "audio.test", "status": status}]}]})
        progress = build_dashboard(events)["agent_progress"]["audio-director"]
        self.assertEqual(progress["status"], "assessed")
        self.assertEqual(progress["early_pass_rate_percent"], 0.0)
        self.assertEqual(progress["recent_pass_rate_percent"], 100.0)
        self.assertEqual(progress["change_percentage_points"], 100.0)
        self.assertEqual(progress["trend"], "improving")

    def test_agent_progress_does_not_score_small_samples(self):
        events = [{"event_type": "knowledge_audit_run", "recorded_at": "2026-12-18T10:00:00Z",
                   "reports": [{"agent": "audio-director", "findings": [{"status": "pass"}]}]}]
        progress = build_dashboard(events)["agent_progress"]["audio-director"]
        self.assertEqual(progress["status"], "insufficient_sample")
        self.assertIsNone(progress["change_percentage_points"])


if __name__ == "__main__":
    unittest.main()
