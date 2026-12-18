import tempfile
import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from knowledge_event_store import append_audit_event, read_audit_events

class KnowledgeEventStoreTests(unittest.TestCase):
    def test_appends_compact_metadata_without_private_payload(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "nested" / "events.jsonl"
            report = {"decision": "review", "reports": [{
                "agent": "visual-storyboard", "decision": "blocked",
                "findings": [{"rule_id": "layout", "status": "fail",
                              "severity": "high", "evidence": "private text"}],
                "payload": {"prompt": "private prompt"}
            }]}
            event = append_audit_event(path, report, "Noktebin", "run-1")
            raw = path.read_text(encoding="utf-8")
            self.assertEqual(event["run_id"], "run-1")
            self.assertNotIn("private text", raw)
            self.assertNotIn("private prompt", raw)
            self.assertEqual(len(read_audit_events(path)), 1)

    def test_appends_multiple_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "events.jsonl"
            report = {"decision": "review", "reports": []}
            append_audit_event(path, report)
            append_audit_event(path, report)
            self.assertEqual(len(read_audit_events(path)), 2)


    def test_quality_events_store_only_scores_and_approval_metadata(self):
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
        from knowledge_event_store import record_quality_review
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "quality.jsonl"
            review = {
                "agent": "visual-storyboard", "project": "Noktebin",
                "source": "vision_model", "human_approved": False,
                "scores": {"continuity": 4}, "private_evidence": "must not persist",
                "full_output": "must not persist",
            }
            event = record_quality_review(path, review, "2026-12-18T10:00:00Z")
            raw = path.read_text(encoding="utf-8")
            self.assertEqual(event["status"], "pending_human_review")
            self.assertNotIn("must not persist", raw)
            self.assertNotIn("full_output", raw)
            self.assertIn('"scores"', raw)


    def test_quality_events_are_valid_jsonl_lines(self):
        import json
        import sys
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
        from knowledge_event_store import record_quality_review
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "quality.jsonl"
            review = {
                "agent": "audio-director", "source": "audio_model",
                "human_approved": False, "scores": {"cue_timing": 4},
            }
            record_quality_review(path, review)
            record_quality_review(path, review)
            lines = path.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 2)
            self.assertTrue(all(json.loads(line)["event_type"] == "agent_quality_review" for line in lines))

if __name__ == "__main__":
    unittest.main()
