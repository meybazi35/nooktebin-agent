import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pipeline import run_pipeline
from agents import run_viral, run_script, run_package, run_plan, run_audit, run_seo

BRIEF = {"topic": "امنیت دیجیتال", "takeaway": "بررسی دامنه", "duration_seconds": 30,
         "posts_per_week": 2, "sources": [], "keywords": ["امنیت"], "metrics": {}}

class AgentTests(unittest.TestCase):
    def test_six_agents_return_named_reviewable_drafts(self):
        funcs = [run_viral, run_script, run_package, run_plan, run_audit, run_seo]
        expected = ["yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo"]
        for fn, name in zip(funcs, expected):
            with self.subTest(agent=name):
                result = fn(BRIEF)
                self.assertEqual(result["agent"], name)
                self.assertEqual(result["status"], "draft")
                self.assertTrue(result["requires_human_review"])

    def test_pipeline_runs_all_six_in_order_and_never_approves_publication(self):
        result = run_pipeline(BRIEF)
        self.assertEqual(len(result["outputs"]), 6)
        self.assertEqual(result["agent_order"], ["yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo"])
        self.assertFalse(result["publication_approved"])

    def test_missing_topic_is_rejected(self):
        with self.assertRaises(ValueError):
            run_pipeline({})

    def test_duration_validation(self):
        with self.assertRaises(ValueError):
            run_script({"topic": "x", "duration_seconds": 2})

    def test_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "brief.json", Path(tmp) / "out.json"
            src.write_text(json.dumps(BRIEF), encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "tools" / "run_pipeline.py"), str(src), str(dst)], check=True)
            data = json.loads(dst.read_text(encoding="utf-8"))
            self.assertEqual(len(data["outputs"]), 6)

if __name__ == "__main__":
    unittest.main()
