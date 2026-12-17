"""Noktebin news discovery -> research -> ideation -> studio -> human approval."""
from __future__ import annotations

import json
import os
import sys
from pathlib import Path
from typing import Callable

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from studio.engine import StudioEngine  # noqa: E402
from project_registry import require_implemented_pipeline  # noqa: E402
from news_search import search_news  # noqa: E402


TOPIC_DISCOVERY_PROMPT = """You are the Noktebin topic-discovery researcher.
Choose ONE useful topic for a Persian-language editorial short using only the supplied
GDELT news-coverage sample. Prefer clear audience relevance, recency and explainability.
Do not claim social-media trend status, virality, popularity or audience demand.
Do not invent article facts, dates, source details or statistics.
Return exactly one JSON object with: topic, rationale, source_ids, signal_type, trend_status.
source_ids must refer only to supplied article source_id values.
signal_type must be "news_coverage_sample"; trend_status must be "unverified".
"""


IDEA_PROMPT = """You are the independent Noktebin idea strategist.
Use only the supplied research handoff and source leads to propose exactly three
distinct short-video ideas. Do not write the final script.
Do not claim an idea is trending, viral, or popular unless supplied evidence proves it.
Every idea must include: idea_id, title, audience_problem, hook, evidence_basis,
visual_premise, open_questions, and trend_status.
Use trend_status="unverified" unless current dated trend evidence is explicitly supplied.
Do not invent sources, dates, view counts, or facts. Keep factual uncertainty visible.
Return exactly one JSON object: {"ideas":[...]}.
"""


FINALIZE_PROMPT = """You are the production-room editor-in-chief.
Synthesize the topic-discovery handoff (if present), research handoff, independent
idea-agent candidates, and all 13 specialists' contributions across two discussion
rounds into ONE coherent proposal for a Persian-language Noktebin short video.
Do not invent trends, view counts, facts, quotations, source details, or verification.
A passed governance envelope means structural compliance only, NOT factual verification.
Treat every search result as an unverified lead unless its source and claim support
were explicitly reviewed. Label uncertainty and unresolved evidence.
Resolve disagreements explicitly using evidence and audience value, not majority vote.
Return exactly one JSON object with these keys:
selected_idea_id, selected_idea, rationale, script, storyboard, edit_plan, source_notes,
team_consensus, unresolved_questions, approval_status.
The script must be one complete spoken Persian script suitable for the requested
duration. storyboard and edit_plan must be actionable arrays.
Choose selected_idea_id only from the supplied idea-agent candidates.
Do not invent a new idea or write a second alternative script.
approval_status must be "awaiting_human_approval". Do not approve publication.
"""


def _validate_topic_choice(result: dict, sources: list) -> dict:
    if not isinstance(result, dict):
        raise ValueError("Topic discovery must return a JSON object")
    required = ("topic", "rationale", "source_ids", "signal_type", "trend_status")
    if any(key not in result or result[key] in (None, "") for key in required):
        raise ValueError("Topic discovery is missing required fields")
    if not isinstance(result["topic"], str) or not result["topic"].strip():
        raise ValueError("Topic discovery returned an empty topic")
    if not isinstance(result["source_ids"], list) or not result["source_ids"]:
        raise ValueError("Topic discovery must cite at least one source ID")
    known_ids = {source["source_id"] for source in sources}
    if any(source_id not in known_ids for source_id in result["source_ids"]):
        raise ValueError("Topic discovery referenced an unknown source")
    if result["signal_type"] != "news_coverage_sample":
        raise ValueError("Topic discovery must preserve the news-coverage signal label")
    if result["trend_status"] != "unverified":
        raise ValueError("News coverage cannot be promoted to verified social trend status")
    return result


def _evidence_summary(outputs: list) -> dict:
    """Summarize traceability metadata without upgrading leads into verified facts."""
    sources, claims = [], []
    for item in outputs:
        payload = item.get("payload", {}) if isinstance(item, dict) else {}
        if not isinstance(payload, dict):
            continue
        if isinstance(payload.get("source_register"), list):
            sources.extend(payload["source_register"])
        if isinstance(payload.get("claim_ledger"), list):
            claims.extend(payload["claim_ledger"])
    return {
        "source_count": len(sources),
        "unverified_source_count": sum(
            1 for source in sources
            if not isinstance(source, dict) or source.get("verification_status") != "human_checked"
        ),
        "human_checked_source_count": sum(
            1 for source in sources
            if isinstance(source, dict) and source.get("verification_status") == "human_checked"
        ),
        "claim_count": len(claims),
        "unsupported_fact_count": sum(
            1 for claim in claims
            if isinstance(claim, dict) and claim.get("review_status") == "unsupported_fact"
        ),
        "claims_requiring_source_review": sum(
            1 for claim in claims
            if isinstance(claim, dict) and claim.get("review_status") == "source_review_required"
        ),
        "all_claims_still_need_editorial_review": True,
    }


def _compact_research(research: dict) -> dict:
    outputs = []
    for item in research.get("outputs", []):
        if not isinstance(item, dict):
            continue
        outputs.append({
            "agent": item.get("agent"),
            "status": item.get("status"),
            "payload": item.get("payload", {}),
            "warnings": item.get("warnings", []),
            "governance": item.get("governance", {}),
        })
    return {
        "project": research.get("project"),
        "topic": research.get("topic"),
        "search_enabled": research.get("search_enabled", False),
        "search_run": research.get("search_run", {}),
        "llm_enabled": research.get("llm_enabled", False),
        "structural_governance_status": research.get("governance_status"),
        "evidence_gate": _evidence_summary(outputs),
        "evidence_warning": "ساختار خروجی ایجنت‌ها بررسی شده است؛ این موضوع به معنی تأیید صحت ادعاها یا محتوای منابع نیست.",
        "outputs": outputs,
    }


def _validate_ideas(result: dict) -> list:
    if not isinstance(result, dict) or not isinstance(result.get("ideas"), list):
        raise ValueError("Idea agent must return an ideas array")
    ideas = result["ideas"]
    if len(ideas) != 3:
        raise ValueError("Idea agent must return exactly three candidates")
    required = ("idea_id", "title", "audience_problem", "hook", "evidence_basis",
                "visual_premise", "open_questions", "trend_status")
    ids = set()
    for idea in ideas:
        if not isinstance(idea, dict) or any(
            key not in idea or idea[key] is None or idea[key] == "" for key in required
        ):
            raise ValueError("Each idea candidate must include all required fields")
        if not isinstance(idea["open_questions"], list):
            raise ValueError("open_questions must be an array")
        if idea["idea_id"] in ids:
            raise ValueError("Idea IDs must be unique")
        ids.add(idea["idea_id"])
        if idea["trend_status"] not in ("verified", "unverified", "not_a_trend_claim"):
            raise ValueError("Invalid trend_status")
    return ideas


def _validate_final_package(package: dict, ideas: list) -> None:
    required = (
        "selected_idea_id", "selected_idea", "rationale", "script", "storyboard",
        "edit_plan", "source_notes", "team_consensus", "unresolved_questions",
        "approval_status",
    )
    if not isinstance(package, dict):
        raise ValueError("Final synthesis must be a JSON object")
    missing = [key for key in required if key not in package]
    if missing:
        raise ValueError("Final package is missing required fields: " + ", ".join(missing))
    if not isinstance(package["script"], str) or not package["script"].strip():
        raise ValueError("Final package must contain one non-empty Persian script")
    if not isinstance(package["storyboard"], list) or not package["storyboard"]:
        raise ValueError("Final package storyboard must be a non-empty array")
    if not isinstance(package["edit_plan"], list) or not package["edit_plan"]:
        raise ValueError("Final package edit_plan must be a non-empty array")
    if package["selected_idea_id"] not in {idea["idea_id"] for idea in ideas}:
        raise ValueError("Final package selected an idea that the idea agent did not propose")
    if package["approval_status"] != "awaiting_human_approval":
        raise ValueError("The production room cannot approve publication")


def run_production_room(
    brief: dict,
    *,
    allow_external_usage: bool = False,
    research_runner: Callable | None = None,
    engine: StudioEngine | None = None,
    news_searcher: Callable | None = None,
) -> dict:
    """Run keyless news discovery, research, ideation, 13 specialists x 2 rounds, synthesis.

    With a supplied topic: up to 34 model requests (6 research, 1 idea agent,
    26 specialist turns, 1 synthesis). Without a topic: one additional topic-selection
    request. GDELT contributes news-coverage metadata only, never social-trend proof.
    Explicit opt-in is required. This function never auto-publishes.
    """
    if not allow_external_usage:
        return {
            "status": "blocked_external_usage_not_authorized",
            "requires_human_review": True,
            "publication_approved": False,
        }
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")

    profile = require_implemented_pipeline(brief.get("project", "Noktebin"))
    if profile["project_id"] != "noktebin":
        raise ValueError("This first production-room integration is scoped to Noktebin")

    room = engine or StudioEngine(max_rounds=2, max_calls=26)
    if not getattr(room.provider, "enabled", False):
        return {
            "status": "blocked_studio_provider_not_configured",
            "requires_human_review": True,
            "publication_approved": False,
        }

    news_searcher = news_searcher or search_news
    prepared_brief = dict(brief)
    topic = str(prepared_brief.get("topic") or "").strip()
    topic_discovery = None

    skip_news_discovery = bool(prepared_brief.get("skip_news_discovery", False))
    if not prepared_brief.get("sources") and not skip_news_discovery:
        try:
            if topic:
                sources, search_metadata = news_searcher(topic)
            else:
                sources, search_metadata = news_searcher()
        except Exception as exc:
            return {
                "status": "blocked_news_discovery",
                "error": str(exc)[:300],
                "requires_human_review": True,
                "publication_approved": False,
            }
        if not sources:
            return {
                "status": "blocked_news_discovery_empty",
                "search_run": search_metadata,
                "requires_human_review": True,
                "publication_approved": False,
            }
        prepared_brief["sources"] = sources
        prepared_brief["search_run"] = search_metadata

    if not topic:
        try:
            topic_discovery = _validate_topic_choice(
                room.provider.complete(
                    TOPIC_DISCOVERY_PROMPT,
                    {
                        "project_profile": profile,
                        "news_articles": prepared_brief["sources"],
                        "news_metadata": prepared_brief.get("search_run", {}),
                    },
                ),
                prepared_brief["sources"],
            )
            topic = topic_discovery["topic"].strip()
            prepared_brief["topic"] = topic
        except Exception as exc:
            return {
                "status": "blocked_topic_discovery",
                "error": str(exc)[:300],
                "search_run": prepared_brief.get("search_run", {}),
                "requires_human_review": True,
                "publication_approved": False,
            }

    if not topic:
        raise ValueError("brief.topic is required")

    if research_runner is None:
        from pipeline import run_pipeline
        research_runner = run_pipeline

    research = research_runner(prepared_brief)
    if not research.get("search_enabled") and not prepared_brief.get("sources") and not skip_news_discovery:
        return {
            "status": "blocked_research_sources_missing",
            "research": research,
            "requires_human_review": True,
            "publication_approved": False,
        }
    if not research.get("llm_enabled"):
        return {
            "status": "blocked_research_llm_not_configured",
            "research": research,
            "requires_human_review": True,
            "publication_approved": False,
        }
    if research.get("governance_status") != "passed":
        return {
            "status": "blocked_research_governance",
            "research": research,
            "requires_human_review": True,
            "publication_approved": False,
        }

    handoff = _compact_research(research)
    try:
        idea_candidates = _validate_ideas(room.provider.complete(
            IDEA_PROMPT,
            {"project": profile["display_name"], "topic": topic, "research_handoff": handoff},
        ))
    except Exception as exc:
        return {
            "status": "blocked_idea_generation",
            "error": str(exc)[:300],
            "research": handoff,
            "requires_human_review": True,
            "publication_approved": False,
        }

    duration = prepared_brief.get("duration_seconds", 45)
    project_id = room.create_project(topic, duration, mode="full")
    if topic_discovery:
        room.store.append_message(
            project_id, 0, "topic_discovery_agent", "all_specialists", "topic_selected",
            json.dumps(topic_discovery, ensure_ascii=False),
            {"signal_type": "news_coverage_sample", "trend_status": "unverified"},
        )
    room.store.append_message(
        project_id, 0, "research_pipeline", "all_specialists", "research_handoff",
        json.dumps(handoff, ensure_ascii=False)[:24000],
        {"source_status": "unverified_until_human_review"},
    )
    room.store.append_message(
        project_id, 0, "idea_agent", "all_specialists", "idea_candidates",
        json.dumps(idea_candidates, ensure_ascii=False),
        {"trend_claims_are_unverified_by_default": True},
    )

    studio_rounds = int(prepared_brief.get("studio_rounds", 2))
    if studio_rounds not in (1, 2):
        raise ValueError("studio_rounds must be 1 or 2")
    discussion = room.deliberate(project_id, rounds=studio_rounds)
    role_messages = [
        message for message in discussion.get("messages", [])
        if 1 <= message.get("round_no", 0) <= studio_rounds and message.get("sender") != "tool-registry"
    ]
    if discussion.get("status") != "awaiting_assets_or_review" or len(role_messages) != 13 * studio_rounds:
        return {
            "status": "blocked_incomplete_studio_discussion",
            "project_id": project_id,
            "research": handoff,
            "topic_discovery": topic_discovery,
            "idea_agent": {"ideas": idea_candidates},
            "studio": discussion,
            "requires_human_review": True,
            "publication_approved": False,
        }

    try:
        package = room.provider.complete(
            FINALIZE_PROMPT,
            {
                "project": {
                    "project": profile["display_name"],
                    "topic": topic,
                    "duration_seconds": duration,
                    "audience": prepared_brief.get("audience", profile["audience"]),
                },
                "topic_discovery": topic_discovery,
                "research_handoff": handoff,
                "idea_agent_candidates": idea_candidates,
                "all_specialist_messages": discussion.get("messages", []),
                "asset_requests": discussion.get("asset_requests", []),
            },
        )
        _validate_final_package(package, idea_candidates)
    except Exception as exc:
        return {
            "status": "blocked_final_synthesis",
            "error": str(exc)[:300],
            "project_id": project_id,
            "research": handoff,
            "topic_discovery": topic_discovery,
            "idea_agent": {"ideas": idea_candidates},
            "studio": discussion,
            "requires_human_review": True,
            "publication_approved": False,
        }

    room.store.append_message(
        project_id, studio_rounds + 1, "editor_in_chief", "human_owner", "single_proposal_ready",
        json.dumps(package, ensure_ascii=False),
        {"approval_status": "awaiting_human_approval"},
    )
    return {
        "status": "draft_ready_for_human_approval",
        "project_id": project_id,
        "topic_discovery": topic_discovery,
        "research": handoff,
        "idea_agent": {"ideas": idea_candidates, "role": "independent_idea_strategist"},
        "studio": discussion,
        "final_package": package,
        "model_call_budget": {
            "topic_discovery": 1 if topic_discovery else 0,
            "research_pipeline": "up to 6",
            "idea_agent": 1,
            "specialist_room": 13 * studio_rounds,
            "editor_in_chief_synthesis": 1,
            "total_model_calls": "up to 8 + (13 × studio_rounds); 21 for this 1-round test, excluding web search",
        },
        "requires_human_review": True,
        "publication_approved": False,
    }


def main() -> int:
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage: python tools/studio/production_room.py brief.json [output.json]")
    brief = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    result = run_production_room(
        brief,
        allow_external_usage=os.getenv("NOKTEBIN_ALLOW_EXTERNAL_USAGE", "").lower() == "true",
    )
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if len(sys.argv) == 3:
        Path(sys.argv[2]).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)
    return 0 if result.get("status") == "draft_ready_for_human_approval" else 2


if __name__ == "__main__":
    raise SystemExit(main())
