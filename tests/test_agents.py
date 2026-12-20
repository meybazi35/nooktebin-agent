import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pipeline import run_pipeline
from unittest.mock import patch, Mock
import llm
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
        self.assertEqual(result["production_gate"]["status"], "awaiting_script_approval")
        self.assertEqual(result["production_gate"]["required_final_artifact"], "mp4")
        self.assertFalse(result["production_gate"]["video_rendered"])

    def test_pipeline_handoffs_are_consumed_by_downstream_agents(self):
        promo_brief = {**BRIEF, "topic": "تبلیغ نکته‌بین؛ قبل از باور محتوای وایرال مکث و بررسی کن", "duration_seconds": 12}
        result = run_pipeline(promo_brief)
        outputs = {item["agent"]: item for item in result["outputs"]}
        script = outputs["yt-script"]["payload"]
        package = outputs["yt-package"]["payload"]
        plan = outputs["yt-plan"]["payload"]
        audit = outputs["yt-audit"]["payload"]
        seo = outputs["yt-seo"]["payload"]
        self.assertEqual(script["research_handoff"]["source_agent"], "yt-viral")
        self.assertEqual(len(script["script_text"]), 4)
        self.assertEqual(script["script_text"][0]["time"], "0-3s")
        self.assertEqual(script["hook"], "هرچی وایرال شد، حتماً درسته؟")
        self.assertEqual(script["script_text"][1]["dialogue"], "قبل از باورش، مکث کن و بررسی کن.")
        self.assertEqual(package["title_options"][0], "هرچی وایرال شد، حتماً درسته؟")
        self.assertEqual(script["script_text"][1]["purpose"], "هوک میانی و ایجاد مکث")
        self.assertEqual(script["script_text"][-1]["dialogue"], "نکته‌بین رو دنبال کن.")
        self.assertEqual(len(script["shot_list"]), 4)
        self.assertEqual(script["fact_check_queue"], ["https://example.com/security"])
        self.assertEqual(package["script_handoff"]["hook"], script["hook"])
        self.assertEqual(plan["featured_title_draft"], package["title_options"][0])
        self.assertIn("yt-script", audit["upstream_agents_received"])
        self.assertEqual(seo["title_reference"], package["title_options"][0])
        self.assertIn("yt-script", seo["handoff_sources"])

    def test_pipeline_blocks_remote_search_under_zero_cost_policy(self):
        with (
            patch("pipeline.search_is_enabled", return_value=True),
            patch("pipeline.search_topic") as mocked,
        ):
            result = run_pipeline(BRIEF)
        self.assertFalse(result["search_enabled"])
        self.assertEqual(result["search_run"]["mode"], "blocked_by_zero_cost_policy")
        self.assertFalse(result["search_policy"]["allowed"])
        mocked.assert_not_called()


    def test_pipeline_blocks_remote_llm_under_zero_cost_policy(self):
        env = {
            "NOKTEBIN_LLM_BASE_URL": "https://api.example.com/v1",
            "NOKTEBIN_LLM_MODEL": "remote-model",
            "NOKTEBIN_LLM_API_KEY": "test-key",
        }
        with patch.dict("os.environ", env, clear=True), \
             patch("pipeline.is_enabled", return_value=True), \
             patch("pipeline.enhance_draft") as mocked:
            result = run_pipeline(BRIEF)
        self.assertEqual(len(result["outputs"]), 6)
        self.assertEqual(result["execution_mode"], "offline_fallback")
        self.assertFalse(result["llm_enabled"])
        self.assertFalse(result["llm_policy"]["allowed"])
        self.assertEqual(result["fallback_events"][0]["reason"], "blocked_by_zero_cost_policy")
        mocked.assert_not_called()
        self.assertFalse(result["publication_approved"])

    def test_pipeline_does_not_call_remote_search_even_with_configured_key(self):
        with patch.dict("os.environ", {"NOKTEBIN_SEARCH_API_KEY": "test-key"}, clear=True), \
             patch("pipeline.search_is_enabled", return_value=True), \
             patch("pipeline.search_topic") as mocked:
            result = run_pipeline(BRIEF)
        self.assertEqual(len(result["outputs"]), 6)
        self.assertEqual(result["search_run"]["mode"], "blocked_by_zero_cost_policy")
        self.assertEqual(result["fallback_events"][0]["service"], "search")
        mocked.assert_not_called()

    def test_pipeline_does_not_search_when_search_is_disabled(self):
        with (
            patch("pipeline.search_is_enabled", return_value=False),
            patch("pipeline.search_topic") as mocked,
        ):
            result = run_pipeline(BRIEF)
        self.assertFalse(result["search_enabled"])
        mocked.assert_not_called()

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

        env = {"NOKTEBIN_LLM_BASE_URL": "http://127.0.0.1:1234/v1", "NOKTEBIN_LLM_MODEL": "local-model"}
        with patch.dict("os.environ", env, clear=True), \
             patch('pipeline.is_enabled', return_value=True), \
             patch('pipeline.enhance_draft', side_effect=fake_enhance) as mocked:
            result = run_pipeline(BRIEF)
        self.assertTrue(result['llm_enabled'])
        self.assertEqual(result['execution_mode'], 'hybrid_local_model')
        self.assertTrue(result['llm_policy']['allowed'])
        self.assertEqual(mocked.call_count, 6)
        self.assertTrue(all(item['payload']['model_reviewed'] for item in result['outputs']))
        self.assertTrue(all(item['requires_human_review'] for item in result['outputs']))

    def test_pipeline_falls_back_when_allowed_local_model_fails(self):
        env = {"NOKTEBIN_LLM_BASE_URL": "http://127.0.0.1:1234/v1", "NOKTEBIN_LLM_MODEL": "local-model"}
        with patch.dict("os.environ", env, clear=True), \
             patch("pipeline.is_enabled", return_value=True), \
             patch("pipeline.enhance_draft", side_effect=llm.LLMRequestError("local model unavailable")) as mocked:
            result = run_pipeline(BRIEF)
        self.assertEqual(len(result["outputs"]), 6)
        self.assertEqual(result["execution_mode"], "offline_fallback")
        self.assertFalse(result["llm_enabled"])
        self.assertEqual(result["fallback_events"][0]["reason"], "provider_unavailable_or_rejected_request")
        self.assertEqual(mocked.call_count, 1)

    def test_llm_adapter_is_disabled_without_api_key(self):
        with patch.dict('os.environ', {}, clear=True):
            self.assertFalse(llm.is_enabled())
            draft = {'agent': 'yt-script', 'payload': {'hook': 'test'}}
            self.assertIs(llm.enhance_draft('yt-script', 'topic', {}, draft), draft)

    def test_llm_requires_model_when_api_key_is_present(self):
        with patch.dict('os.environ', {'NOKTEBIN_LLM_API_KEY': 'not-a-real-key'}, clear=True):
            with self.assertRaises(llm.LLMConfigurationError):
                llm.enhance_draft('yt-script', 'topic', {}, {'payload': {}})

    def test_viral_llm_cannot_rewrite_sources_and_claims_are_revalidated(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({
            'choices': [{'message': {'content': json.dumps({
                'source_register': [],
                'claim_ledger': [{'claim_id': 'c1', 'text': 'ادعای بدون منبع', 'type': 'fact'}],
                'research_question': 'موضوع بهتر'
            }, ensure_ascii=False)}}]
        }).encode('utf-8')
        source = {
            'source_id': 'source-001', 'url': 'https://example.com',
            'title': 'منبع', 'publisher': 'example.com', 'published_at': None,
            'retrieved_at': '2026-12-16T10:00:00+00:00', 'snippet': '',
            'checked_by_human': False, 'verification_status': 'unverified'
        }
        draft = {'agent': 'yt-viral', 'status': 'draft', 'payload': {
            'source_register': [source], 'claim_ledger': [], 'search_run': {'enabled': True}
        }, 'warnings': [], 'requires_human_review': True}
        env = {'NOKTEBIN_LLM_API_KEY': 'test-secret', 'NOKTEBIN_LLM_MODEL': 'test-model',
               'NOKTEBIN_LLM_BASE_URL': 'https://example.test/v1'}
        with patch.dict('os.environ', env, clear=True), patch('llm.urlopen', return_value=response):
            result = llm.enhance_draft('yt-viral', 'موضوع', {}, draft)
        self.assertEqual(result['payload']['source_register'], [source])
        self.assertEqual(result['payload']['search_run'], {'enabled': True})
        self.assertEqual(result['payload']['claim_ledger'][0]['review_status'], 'unsupported_fact')

    def test_invalid_model_claims_fall_back_to_original_and_warn(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({
            'choices': [{'message': {'content': json.dumps({
                'claim_ledger': [{
                    'claim_id': 'bad-claim', 'text': 'ادعای دارای منبع ناشناخته',
                    'type': 'fact', 'source_ids': ['made-up-source'], 'confidence': 'high'
                }],
                'research_question': 'موضوع بازبینی‌شده'
            }, ensure_ascii=False)}}]
        }).encode('utf-8')
        source = {
            'source_id': 'source-001', 'url': 'https://example.com',
            'title': 'منبع', 'publisher': 'example.com', 'published_at': None,
            'retrieved_at': '2026-12-16T10:00:00+00:00', 'snippet': '',
            'checked_by_human': False, 'verification_status': 'unverified'
        }
        original_claims = [{
            'claim_id': 'baseline-1', 'text': 'ادعای پیش‌نویس اولیه',
            'type': 'analysis', 'source_ids': [], 'confidence': 'low',
            'review_status': 'needs_editorial_review'
        }]
        draft = {'agent': 'yt-viral', 'status': 'draft', 'payload': {
            'source_register': [source], 'claim_ledger': original_claims
        }, 'warnings': [], 'requires_human_review': True}
        env = {'NOKTEBIN_LLM_API_KEY': 'test-secret', 'NOKTEBIN_LLM_MODEL': 'test-model',
               'NOKTEBIN_LLM_BASE_URL': 'https://example.test/v1'}
        with patch.dict('os.environ', env, clear=True), patch('llm.urlopen', return_value=response):
            result = llm.enhance_draft('yt-viral', 'موضوع', {}, draft)

        self.assertEqual(result['payload']['claim_ledger'][0]['claim_id'], 'baseline-1')
        self.assertTrue(any('کنار گذاشته شدند' in warning for warning in result['warnings']))
        self.assertTrue(result['requires_human_review'])
        self.assertEqual(result['status'], 'draft')
        self.assertEqual(result['payload']['research_question'], 'موضوع بازبینی‌شده')

    def test_llm_adapter_parses_json_and_preserves_review_gate(self):
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps({'choices': [{'message': {'content': '{\"hook\": \"نسخه بهتر\"}'}}]}).encode('utf-8')
        draft = {'agent': 'yt-script', 'status': 'draft', 'payload': {'hook': 'old'}, 'warnings': [], 'requires_human_review': True}
        env = {'NOKTEBIN_LLM_API_KEY': 'test-secret', 'NOKTEBIN_LLM_MODEL': 'test-model', 'NOKTEBIN_LLM_BASE_URL': 'https://example.test/v1'}
        with patch.dict('os.environ', env, clear=True), patch('llm.urlopen', return_value=response):
            result = llm.enhance_draft('yt-script', 'topic', {}, draft)
        self.assertEqual(result['payload']['hook'], 'نسخه بهتر')
        self.assertTrue(result['requires_human_review'])
        self.assertEqual(result['status'], 'draft')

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
