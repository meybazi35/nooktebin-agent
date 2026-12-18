import json
import tempfile
import unittest
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from merge_knowledge_history import merge_history


class KnowledgeHistoryMergeTests(unittest.TestCase):
    def test_merges_and_deduplicates_events_across_runs(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            history = root / "history" / "events.jsonl"
            incoming = root / "incoming"
            incoming.mkdir()
            first = {"event_type": "knowledge_audit_run", "run_id": "1",
                     "project": "Noktebin", "recorded_at": "2026-12-18T10:00:00Z",
                     "reports": []}
            second = {"event_type": "knowledge_audit_run", "run_id": "2",
                      "project": "MeelliToon", "recorded_at": "2026-12-18T11:00:00Z",
                      "reports": []}
            source = incoming / "events.jsonl"
            source.write_text(json.dumps(first) + "\n" + json.dumps(second) + "\n",
                              encoding="utf-8")
            merged = merge_history(history, [incoming, source])
            self.assertEqual(len(merged), 2)
            self.assertEqual([x["run_id"] for x in merged], ["1", "2"])
            merged_again = merge_history(history, [incoming])
            self.assertEqual(len(merged_again), 2)

    def test_ignores_non_audit_records(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "input.jsonl"
            source.write_text(json.dumps({"event_type": "other"}) + "\n", encoding="utf-8")
            result = merge_history(root / "history.jsonl", [source])
            self.assertEqual(result, [])



    def test_preserves_quality_review_events_for_quality_dashboard(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            source = root / "incoming.jsonl"
            review = {
                "event_type": "agent_quality_review", "run_id": "quality-1",
                "project": "Noktebin", "agent": "visual-storyboard",
                "recorded_at": "2026-12-18T12:00:00Z",
                "human_approved": True, "status": "approved",
                "weighted_score_5": 4.5, "scores": {"continuity": 5},
            }
            source.write_text(json.dumps(review) + "\\n", encoding="utf-8")
            merged = merge_history(root / "history.jsonl", [source])
            self.assertEqual(len(merged), 1)
            self.assertEqual(merged[0]["event_type"], "agent_quality_review")

if __name__ == "__main__":
    unittest.main()
