"""Run a real 13-agent, one-round provider integration check from a secure CI environment."""
import json
import os
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from studio.engine import StudioEngine
from studio.provider import OpenAICompatibleProvider
from studio.roles import ROLES
from studio.store import StudioStore
from studio.langgraph_runtime import run_with_langgraph


def main():
    if not os.getenv("NOKTEBIN_LLM_API_KEY") or not os.getenv("NOKTEBIN_LLM_MODEL"):
        print("SKIPPED: configure GitHub secret NOKTEBIN_LLM_API_KEY and variable NOKTEBIN_LLM_MODEL.")
        return 0
    with tempfile.TemporaryDirectory() as temp:
        store = StudioStore(Path(temp) / "live-smoke.sqlite3")
        real_provider = OpenAICompatibleProvider()
        class RecordingProvider:
            enabled = real_provider.enabled
            def __init__(self): self.context_sizes = []
            def complete(self, system_prompt, payload):
                self.context_sizes.append(len(payload.get("shared_discussion_so_far", [])))
                return real_provider.complete(system_prompt, payload)

        provider = RecordingProvider()
        engine = StudioEngine(store=store, provider=provider, max_rounds=1, max_calls=13)
        output = run_with_langgraph(
            engine,
            "آزمایش گفت‌وگوی تیمی درباره بررسی یک ادعای فناوری؛ هر نقش باید نظر مستقل و کوتاه بدهد و به بحث قبلی توجه کند.",
            duration_seconds=15, mode="full", rounds=1
        )
        result = output["result"]
        messages = result["messages"]
        senders = [m["sender"] for m in messages if m["sender"] != "tool-registry"]
        expected = {role["id"] for role in ROLES}
        assert result["status"] == "awaiting_assets_or_review", result["status"]
        assert set(senders) == expected, {"expected": sorted(expected), "actual": sorted(set(senders))}
        assert len(senders) == 13, f"expected 13 model replies, got {len(senders)}"
        assert provider.context_sizes == list(range(13)), provider.context_sizes
        assert result["publication_approved"] is False
        print(json.dumps({
            "status":"PASS", "runtime":"langgraph", "provider_model":os.getenv("NOKTEBIN_LLM_MODEL"),
            "agent_replies":len(senders), "distinct_roles":len(set(senders)),
            "shared_context_sizes":provider.context_sizes,
            "human_review_required":result["requires_human_review"],
            "publication_approved":result["publication_approved"]
        }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
