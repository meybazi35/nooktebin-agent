"""Dynamic 13-role studio with shared context, peer messages and human asset gates."""
from __future__ import annotations
import json
import re
from .roles import ROLES, PROJECT_MANAGER
from .store import StudioStore
from .provider import OpenAICompatibleProvider, ProviderConfigurationError, ProviderRequestError
from .tool_registry import ToolRegistry
from .visual_library import build_visual_library_plan


class StudioEngine:
    def __init__(self, store=None, provider=None, max_rounds=2, max_calls=26):
        self.store = store or StudioStore()
        self.provider = provider if provider is not None else OpenAICompatibleProvider()
        self.max_rounds = max(1, min(int(max_rounds), 3))
        self.max_calls = max(1, min(int(max_calls), 39))

    def select_roles(self, topic, mode="full"):
        if mode == "full":
            return list(ROLES)
        terms = set(re.findall(r"[\w\u0600-\u06FF]+", topic.casefold()))
        chosen = [r for r in ROLES if terms.intersection(set(r["tags"]))]
        return chosen or [ROLES[9], ROLES[10], ROLES[11], ROLES[12], ROLES[1]]

    def create_project(self, topic, duration_seconds=15, mode="full", project_id=None):
        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("topic is required")
        if not isinstance(duration_seconds, int) or not 5 <= duration_seconds <= 1800:
            raise ValueError("duration_seconds must be between 5 and 1800")
        roles = self.select_roles(topic, mode)
        state = {
            "topic": topic.strip(), "duration_seconds": duration_seconds,
            "selected_roles": [r["id"] for r in roles], "manager": PROJECT_MANAGER["id"],
            "rounds_completed": 0, "model_calls": 0, "publication_approved": False,
            "requires_human_review": True, "shared_context": {},
        }
        return self.store.create_project(topic.strip(), state, project_id)

    def _agent_prompt(self, role, round_no):
        return (
            "You are an independent specialist agent in Noktebin's Persian content studio. "
            "Read the shared discussion and consult the shared resource hub before requesting new assets. "
            "Use the supplied visual_library_plan to identify approved reusable assets and missing categories. "
            "Search the shared library before requesting; request only genuinely missing items. "
            "Consolidate duplicate or overlapping asset requests into one precise package with filename, dimensions, aspect ratio, format, transparency, style and continuity constraints. "
            "Only resources with status=approved may be treated as reusable assets. "
            "Pending resources are leads for human review, not cleared assets. "
            "Check the recorded license and provenance; do not claim independent verification. "
            "Respond to other agents directly when useful; challenge weak claims and avoid repetition. Use Persian. "
            "Do not invent facts, sources, analytics, licenses, or claim verification. Mark assumptions. "
            "Return exactly one JSON object with keys: content, intent, recipient, asset_requests, tool_calls, decisions. "
            "Keep content focused and concise. Return empty arrays when there are no requests or tool calls. "
            "Allowed tools: search_shared_resources(query, kind), request_missing_asset(title, kind, prompt, specs). "
            "Never ask for passwords, tokens, private data, or paid services. "
            f"Round {round_no}: first contribute; later critique and improve the team's work.\n\n"
            f"ROLE: {role['name']} ({role['id']})\nMISSION: {role['goal']}\nINSTRUCTIONS: {role['prompt']}"
        )

    def deliberate(self, project_id, rounds=None):
        project = self.store.get_project(project_id)
        if not project:
            raise ValueError("unknown project_id")
        state = project["state"]
        if not getattr(self.provider, "enabled", False):
            self.store.update_project(project_id, state, "blocked_provider_not_configured")
            return self.result(project_id)
        roles = [r for r in ROLES if r["id"] in state["selected_roles"]]
        limit = min(self.max_rounds, max(1, int(rounds or self.max_rounds)))
        tools = ToolRegistry(self.store, project_id)
        calls = 0
        completed_rounds = 0
        for round_no in range(1, limit + 1):
            round_completed = True
            for role in roles:
                if calls >= self.max_calls:
                    state["model_call_limit_reached"] = True
                    round_completed = False
                    break
                messages = self.store.list_messages(project_id)
                resources = self.store.search_resources(query=state["topic"], limit=20, project_id=project_id)
                payload = {
                    "project": {"id":project_id,"topic":state["topic"],"duration_seconds":state["duration_seconds"]},
                    "round": round_no, "role_id": role["id"],
                    "team_roster": [{"id":r["id"],"name":r["name"]} for r in roles],
                    "shared_discussion_so_far": [
                        {"sender":m["sender"],"recipient":m["recipient"],"intent":m["intent"],"content":m["content"]}
                        for m in messages[-40:]
                    ],
                    "shared_resources": resources,
                    "visual_library_plan": build_visual_library_plan(self.store, project_id, state["topic"]),
                    "open_asset_requests": self.store.list_asset_requests(project_id, "open"),
                    "tool_allowlist": tools.names(),
                }
                try:
                    answer = self.provider.complete(self._agent_prompt(role, round_no), payload)
                except ProviderConfigurationError:
                    self.store.update_project(project_id, state, "blocked_provider_not_configured")
                    return self.result(project_id)
                except ProviderRequestError as exc:
                    state["provider_error"] = str(exc)
                    state["model_calls"] = calls
                    state["rounds_completed"] = completed_rounds
                    self.store.update_project(project_id, state, "provider_error")
                    return self.result(project_id)
                if not isinstance(answer, dict):
                    state["provider_error"] = "Provider returned a non-object response"
                    state["model_calls"] = calls
                    state["rounds_completed"] = completed_rounds
                    self.store.update_project(project_id, state, "provider_error")
                    return self.result(project_id)
                content = str(answer.get("content", "")).strip() or "پاسخ خالی بود؛ این نقش نیازمند اجرای دوباره است."
                intent = str(answer.get("intent", "contribution"))
                recipient = str(answer.get("recipient", "team"))
                self.store.append_message(project_id, round_no, role["id"], recipient, intent,
                                          content, {"decisions":answer.get("decisions", [])})
                for request in answer.get("asset_requests", []):
                    if isinstance(request, dict) and request.get("title"):
                        request["requested_by"] = role["id"]
                        self.store.add_asset_request(project_id, request)
                for call in answer.get("tool_calls", []):
                    if isinstance(call, dict):
                        try:
                            result = tools.call(str(call.get("name", "")), call.get("arguments", {}))
                            self.store.append_message(project_id, round_no, "tool-registry", role["id"],
                                                      "tool_result", json.dumps(result, ensure_ascii=False)[:6000])
                        except (ValueError, TypeError) as exc:
                            self.store.append_message(project_id, round_no, "tool-registry", role["id"], "tool_error", str(exc))
                calls += 1
            if round_completed:
                completed_rounds = round_no
            if not round_completed:
                break
        state["rounds_completed"] = completed_rounds
        state["model_calls"] = calls
        state["shared_context"]["discussion_message_count"] = len(self.store.list_messages(project_id))
        self.store.update_project(project_id, state, "awaiting_assets_or_review")
        return self.result(project_id)

    def add_resource(self, project_id, title, kind, uri=None, description="", source="user",
                     license="unknown", status="pending_review", metadata=None, added_by="user",
                     retrieved_at=None, reliability="unverified", provenance=None, tags=None, topics=None):
        if project_id is not None and not self.store.get_project(project_id):
            raise ValueError("unknown project_id")
        return self.store.add_resource(title, kind, uri, description, source, license, status, project_id,
                                       metadata, added_by, retrieved_at, reliability, provenance, tags, topics)

    def review_resource(self, resource_id, status, reviewer):
        return self.store.review_resource(resource_id, status, reviewer)

    def list_resources(self, project_id=None, status=None, kind=None, limit=200):
        return self.store.list_resources(project_id, status, kind, limit=limit)

    def resume_after_assets(self, project_id, rounds=None):
        project = self.store.get_project(project_id)
        if not project:
            raise ValueError("unknown project_id")
        state = project["state"]
        state["shared_context"]["latest_resource_count"] = len(self.store.list_resources(project_id))
        self.store.update_project(project_id, state, "resuming_after_assets")
        return self.deliberate(project_id, rounds=rounds)

    def result(self, project_id):
        project = self.store.get_project(project_id)
        return {
            "project_id": project_id, "status": project["status"], "topic": project["topic"],
            "state": project["state"], "messages": self.store.list_messages(project_id),
            "asset_requests": self.store.list_asset_requests(project_id),
            "publication_approved": False, "requires_human_review": True,
        }
