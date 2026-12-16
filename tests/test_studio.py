import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from studio.engine import StudioEngine
from studio.roles import ROLES
from studio.store import StudioStore
from studio.tool_registry import ToolRegistry


class FakeProvider:
    enabled = True
    def __init__(self): self.calls = []
    def complete(self, system_prompt, payload):
        self.calls.append(payload)
        role = payload["role_id"]
        return {
            "content": f"دیدگاه آزمایشی {role}; موضوع: {payload['project']['topic']}",
            "intent": "critique" if payload["round"] > 1 else "contribution",
            "recipient": "team",
            "asset_requests": ([{
                "title":"تصویر مرجع شخصیت‌ها", "kind":"image",
                "prompt":"تصویر مرجع عمودی، دو شخصیت متمایز، سبک دوبعدی",
                "specs":{"aspect_ratio":"9:16","format":"png"},
                "request_key":"character-reference"
            }] if role in ("scriptwriter","hook_retention_director") and payload["round"] == 1 else []),
            "tool_calls": [], "decisions": []
        }


class StudioTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.store = StudioStore(Path(self.tmp.name) / "studio.sqlite3")
        self.provider = FakeProvider()
        self.engine = StudioEngine(self.store, self.provider, max_rounds=2)

    def tearDown(self): self.tmp.cleanup()

    def test_exactly_thirteen_editorial_roles_and_separate_manager(self):
        self.assertEqual(len(ROLES), 13)
        self.assertEqual(len({r["id"] for r in ROLES}), 13)

    def test_full_room_runs_real_model_turns_and_shared_transcript(self):
        pid = self.engine.create_project("آزمایش موضوع", 15)
        result = self.engine.deliberate(pid)
        self.assertEqual(result["status"], "awaiting_assets_or_review")
        self.assertEqual(len(result["messages"]), 26)
        self.assertEqual(len(self.provider.calls), 26)
        self.assertFalse(result["publication_approved"])
        self.assertTrue(result["requires_human_review"])
        self.assertGreater(len(self.provider.calls[1]["shared_discussion_so_far"]), 0)

    def test_duplicate_asset_requests_are_merged(self):
        pid = self.engine.create_project("آزمایش", 15)
        self.engine.deliberate(pid)
        requests = self.store.list_asset_requests(pid)
        self.assertEqual(len(requests), 1)
        self.assertEqual(set(requests[0]["requested_by"]), {"scriptwriter","hook_retention_director"})

    def test_model_missing_does_not_fake_agent_discussion(self):
        class Disabled: enabled = False
        engine = StudioEngine(self.store, Disabled())
        pid = engine.create_project("بدون اتصال مدل")
        result = engine.deliberate(pid)
        self.assertEqual(result["status"], "blocked_provider_not_configured")
        self.assertEqual(result["messages"], [])

    def test_shared_resources_and_allowlisted_tools(self):
        pid = self.engine.create_project("موضوع")
        self.engine.add_resource(pid, "فونت فارسی", "font", description="فونت نمونه", status="approved")
        tools = ToolRegistry(self.store, pid)
        found = tools.call("search_shared_resources", {"query":"فونت"})
        self.assertEqual(len(found), 1)
        with self.assertRaises(ValueError): tools.call("run_shell", {"cmd":"anything"})

    def test_project_state_and_messages_survive_new_store_instance(self):
        pid = self.engine.create_project("ماندگاری")
        self.store.append_message(pid, 1, "skeptical_viewer", "scriptwriter", "critique", "نیازمند منبع")
        reopened = StudioStore(self.store.path)
        self.assertEqual(reopened.get_project(pid)["topic"], "ماندگاری")
        self.assertEqual(reopened.list_messages(pid)[0]["content"], "نیازمند منبع")

    def test_focused_team_is_smaller_than_full_team(self):
        focused = self.engine.select_roles("hook retention story", mode="focused")
        self.assertLess(len(focused), 13)
        self.assertGreater(len(focused), 0)

    def test_resource_provenance_registry_and_review_gate(self):
        pid = self.engine.create_project("فونت فارسی برای موشن")
        rid = self.store.add_resource(
            "Vazirmatn", "font", "https://example.org/vazirmatn",
            description="خانواده فونت فارسی/لاتین", source="official project site",
            license="OFL-1.1", project_id=pid, added_by="research_agent",
            retrieved_at="2026-12-16", reliability="primary",
            provenance={"url":"https://example.org/vazirmatn","checked":"2026-12-16",
                        "summary":"صفحه رسمی پروژه", "excerpt":"License: OFL-1.1"},
            tags=["persian","sans","motion"], topics=["typography","technology"])
        self.assertEqual(self.store.search_resources("Vazirmatn", project_id=pid), [])
        pending = self.store.list_resources(pid, status="pending_review")
        self.assertEqual(pending[0]["provenance"]["url"], "https://example.org/vazirmatn")
        approved = self.store.review_resource(rid, "approved", "human-reviewer")
        self.assertEqual(approved["approved_by"], "human-reviewer")
        found = self.store.search_resources("Vazirmatn", project_id=pid, topics=["typography"])
        self.assertEqual(found[0]["license"], "OFL-1.1")
        self.assertIn("persian", found[0]["tags"])

    def test_global_approved_resources_are_shared_across_projects(self):
        p1 = self.engine.create_project("پروژه یک")
        p2 = self.engine.create_project("پروژه دو")
        self.store.add_resource("آیکون عمومی", "icon", project_id=None, status="approved")
        self.assertEqual(len(self.store.search_resources("آیکون", project_id=p1)), 1)
        self.assertEqual(len(self.store.search_resources("آیکون", project_id=p2)), 1)

    def test_resource_uri_and_status_validation(self):
        with self.assertRaises(ValueError): self.store.add_resource("بد", "image", "javascript:alert(1)")
        with self.assertRaises(ValueError): self.store.add_resource("بد", "image", status="published")


if __name__ == "__main__": unittest.main()
