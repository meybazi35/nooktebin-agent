import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from studio.engine import StudioEngine
from studio.production_room import FINALIZE_PROMPT, IDEA_PROMPT, run_production_room
from studio.store import StudioStore


class ProductionRoomProvider:
    enabled = True

    def __init__(self):
        self.role_calls = 0
        self.finalize_calls = 0
        self.idea_calls = 0

    def complete(self, system_prompt, payload):
        if system_prompt == IDEA_PROMPT:
            self.idea_calls += 1
            return {"ideas": [
                {"idea_id": "idea-1", "title": "ایده اول", "audience_problem": "مسئله اول",
                 "hook": "هوک اول", "evidence_basis": "سرنخ پژوهشی", "visual_premise": "تصویر اول",
                 "open_questions": [], "trend_status": "unverified"},
                {"idea_id": "idea-2", "title": "ایده دوم", "audience_problem": "مسئله دوم",
                 "hook": "هوک دوم", "evidence_basis": "سرنخ پژوهشی", "visual_premise": "تصویر دوم",
                 "open_questions": [], "trend_status": "unverified"},
                {"idea_id": "idea-3", "title": "ایده سوم", "audience_problem": "مسئله سوم",
                 "hook": "هوک سوم", "evidence_basis": "سرنخ پژوهشی", "visual_premise": "تصویر سوم",
                 "open_questions": [], "trend_status": "unverified"},
            ]}
        if system_prompt == FINALIZE_PROMPT:
            self.finalize_calls += 1
            return {
                "selected_idea_id": "idea-2",
                "selected_idea": "ایده دوم",
                "rationale": "بر اساس شواهد تحویلی",
                "script": "این یک سناریوی آزمایشی فارسی است.",
                "storyboard": [{"time": "0-5", "visual": "نمودار نمونه"}],
                "edit_plan": [{"step": 1, "action": "نمایش منبع"}],
                "source_notes": ["منابع نیازمند بازبینی انسانی‌اند."],
                "team_consensus": "نکات اصلی در یک طرح واحد جمع‌بندی شدند.",
                "unresolved_questions": [],
                "approval_status": "awaiting_human_approval",
            }
        self.role_calls += 1
        role = payload["role_id"]
        return {
            "content": "دیدگاه تخصصی " + role,
            "intent": "contribution" if payload["round"] == 1 else "critique",
            "recipient": "team",
            "asset_requests": [],
            "tool_calls": [],
            "decisions": [],
        }


class ProductionRoomTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = StudioStore(Path(self.tmp.name) / "room.sqlite3")
        self.provider = ProductionRoomProvider()
        self.engine = StudioEngine(self.store, self.provider, max_rounds=2, max_calls=26)

    def tearDown(self):
        self.tmp.cleanup()

    @staticmethod
    def brief():
        return {
            "project": "Noktebin",
            "topic": "آزمایش بررسی یک ادعای فناوری",
            "duration_seconds": 45,
            "audience": "مخاطب فارسی‌زبان",
        }

    @staticmethod
    def research_result():
        return {
            "project": "Nooktebin",
            "topic": "آزمایش بررسی یک ادعای فناوری",
            "search_enabled": True,
            "search_run": {"result_count": 4},
            "llm_enabled": True,
            "governance_status": "passed",
            "outputs": [{"agent": "yt-viral", "payload": {"source_register": []}}],
        }

    def test_external_usage_requires_explicit_opt_in(self):
        called = []
        result = run_production_room(
            self.brief(),
            research_runner=lambda brief: called.append(True),
            engine=self.engine,
        )
        self.assertEqual(result["status"], "blocked_external_usage_not_authorized")
        self.assertEqual(called, [])
        self.assertEqual(self.provider.role_calls, 0)

    def test_research_and_thirteen_roles_reach_one_human_review_package(self):
        result = run_production_room(
            self.brief(),
            allow_external_usage=True,
            research_runner=lambda brief: self.research_result(),
            engine=self.engine,
        )
        self.assertEqual(result["status"], "draft_ready_for_human_approval")
        self.assertEqual(self.provider.role_calls, 26)
        self.assertEqual(self.provider.idea_calls, 1)
        self.assertEqual(self.provider.finalize_calls, 1)
        self.assertEqual(result["final_package"]["selected_idea_id"], "idea-2")
        self.assertEqual(len(result["idea_agent"]["ideas"]), 3)
        self.assertEqual(result["final_package"]["approval_status"], "awaiting_human_approval")
        self.assertFalse(result["publication_approved"])
        self.assertTrue(result["requires_human_review"])
        messages = result["studio"]["messages"]
        self.assertEqual(messages[0]["sender"], "research_pipeline")
        self.assertEqual(messages[1]["sender"], "idea_agent")
        self.assertEqual(len([m for m in messages if m["round_no"] == 1]), 13)
        self.assertEqual(len([m for m in messages if m["round_no"] == 2]), 13)

    def test_live_search_is_required_for_trend_research(self):
        research = self.research_result()
        research["search_enabled"] = False
        result = run_production_room(
            self.brief(),
            allow_external_usage=True,
            research_runner=lambda brief: research,
            engine=self.engine,
        )
        self.assertEqual(result["status"], "blocked_live_research_not_configured")
        self.assertEqual(self.provider.role_calls, 0)

    def test_evidence_summary_does_not_promote_search_leads_to_verified_sources(self):
        research = self.research_result()
        research["outputs"][0]["payload"] = {
            "source_register": [
                {"source_id": "s1", "verification_status": "unverified"},
                {"source_id": "s2", "verification_status": "human_checked"},
            ],
            "claim_ledger": [
                {"claim_id": "c1", "review_status": "unsupported_fact"},
                {"claim_id": "c2", "review_status": "source_review_required"},
            ],
        }
        result = run_production_room(
            self.brief(),
            allow_external_usage=True,
            research_runner=lambda brief: research,
            engine=self.engine,
        )
        self.assertEqual(result["status"], "draft_ready_for_human_approval")
        gate = result["research"]["evidence_gate"]
        self.assertEqual(gate["source_count"], 2)
        self.assertEqual(gate["unverified_source_count"], 1)
        self.assertEqual(gate["human_checked_source_count"], 1)
        self.assertEqual(gate["unsupported_fact_count"], 1)
        self.assertEqual(gate["claims_requiring_source_review"], 1)
        self.assertTrue(gate["all_claims_still_need_editorial_review"])

    def test_invalid_synthesis_never_becomes_approval_ready(self):
        class InvalidFinalizer(ProductionRoomProvider):
            def complete(self, system_prompt, payload):
                if system_prompt == FINALIZE_PROMPT:
                    return {"script": "متن ناقص"}
                return super().complete(system_prompt, payload)

        provider = InvalidFinalizer()
        engine = StudioEngine(self.store, provider, max_rounds=2, max_calls=26)
        result = run_production_room(
            self.brief(),
            allow_external_usage=True,
            research_runner=lambda brief: self.research_result(),
            engine=engine,
        )
        self.assertEqual(result["status"], "blocked_final_synthesis")
        self.assertFalse(result["publication_approved"])


if __name__ == "__main__":
    unittest.main()
