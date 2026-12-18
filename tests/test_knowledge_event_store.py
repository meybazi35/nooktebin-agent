import tempfile
import unittest
from pathlib import Path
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

if __name__ == "__main__":
    unittest.main()
