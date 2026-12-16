import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pipeline import run_pipeline
from unittest.mock import patch
from agents import run_viral, run_script, run_package, run_plan, run_audit, run_seo

BRIEF = {"topic": "امنیت دیجیتال", "takeaway": "بررسی دامنه", "duration_seconds": 30,
         "posts_per_week": 2, "sources": [{"url": "https://example.com/security"}],
         "keywords": ["امنیت"], "metrics": {}}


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
        self.assertEqual(result["handoff_mode"], "sequential_full_output")
        self.assertFalse(result["publication_approved"])

    def test_pipeline_handoffs_are_consumed_by_downstream_agents(self):
        result = run_pipeline(BRIEF)
        outputs = {item["agent"]: item for item in result["outputs"]}
        script = outputs["yt-script"]["payload"]
        package = outputs["yt-package"]["payload"]
        plan = outputs["yt-plan"]["payload"]
        audit = outputs["yt-audit"]["payload"]
        seo = outputs["yt-seo"]["payload"]
        self.assertEqual(script["research_handoff"]["source_agent"], "yt-viral")
        self.assertEqual(script["fact_check_queue"], ["https://example.com/security"])
        self.assertEqual(package["script_handoff"]["hook"], script["hook"])
        self.assertEqual(plan["featured_title_draft"], package["title_options"][0])
        self.assertIn("yt-script", audit["upstream_agents_received"])
        self.assertEqual(seo["title_reference"], package["title_options"][0])
        self.assertIn("yt-script", seo["handoff_sources"])

    def test_pipeline_reports_llm_disabled_without_api_key(self):
        with patch('pipeline.is_enabled', return_value=False):
            result = run_pipeline(BRIEF)
        self.assertFalse(result['llm_enabled'])
        self.assertNotIn('llm', result['outputs'][0])

    def test_pipeline_calls_model_for_each_stage_when_enabled(self):
        def fake_enhance(agent, topic, stage_input, draft):
            revised = dict(draft)
            revised['llm'] = {'enabled': True, 'model': 'test-model'}
            revised['payload'] = dict(draft['payload'])
            revised['payload']['model_reviewed'] = True
            return revised

        with patch('pipeline.is_enabled', return_value=True), patch('pipeline.enhance_draft', side_effect=fake_enhance) as mocked:
            result = run_pipeline(BRIEF)
        self.assertTrue(result['llm_enabled'])
        self.assertEqual(mocked.call_count, 6)
        self.assertTrue(all(item['payload']['model_reviewed'] for item in result['outputs']))
        self.assertTrue(all(item['requires_human_review'] for item in result['outputs']))

    def test_missing_topic_is_rejected(self):
        with self.assertRaises(ValueError):
            run_pipeline({})

    def test_duration_validation(self):
        with self.assertRaises(ValueError):
            run_script({"topic": "x", "duration_seconds": 2})

    def test_invalid_upstream_is_rejected(self):
        with self.assertRaises(ValueError):
            run_script({"topic": "x", "upstream": []})

    def test_cli_writes_json(self):
        with tempfile.TemporaryDirectory() as tmp:
            src, dst = Path(tmp) / "brief.json", Path(tmp) / "out.json"
            src.write_text(json.dumps(BRIEF), encoding="utf-8")
            subprocess.run([sys.executable, str(ROOT / "tools" / "run_pipeline.py"), str(src), str(dst)], check=True)
            data = json.loads(dst.read_text(encoding="utf-8"))
            self.assertEqual(len(data["outputs"]), 6)
            self.assertEqual(data["handoff_mode"], "sequential_full_output")


if __name__ == "__main__":
    unittest.main()
