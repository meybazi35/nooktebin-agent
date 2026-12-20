"""Approval-gated generic script drafting for the shared studio."""
from __future__ import annotations

from core.discovery import SPECIALIST_ROLES


class ScriptStageError(ValueError):
    """The discovery approval or generated script contract is invalid."""


def _approved_brief(data: dict) -> dict:
    if not isinstance(data, dict):
        raise ScriptStageError("discovery input must be an object")
    if isinstance(data.get("brief"), dict):
        brief = data["brief"]
        failed = data.get("failed_roles") or []
        completed = data.get("completed_roles") or []
        if failed or set(completed) != set(SPECIALIST_ROLES):
            raise ScriptStageError("all eight specialist roles must complete")
    else:
        brief = data
    if brief.get("status") != "discovery_complete" or brief.get("user_approved") is not True:
        raise ScriptStageError("script drafting requires an explicitly approved complete brief")
    return brief


def draft_script_from_approved_discovery(client, discovery_data: dict) -> dict:
    """Generate a reviewable script draft only after explicit discovery approval."""
    brief = _approved_brief(discovery_data)
    prompt = (
        "You are the scriptwriter in a multi-project production studio. "
        "Create a structured first-draft script from the approved discovery brief. "
        "Return one JSON object with title, hook, and a non-empty scenes array. "
        "Each scene must contain scene_id and at least one of narration, dialogue, "
        "or visual_description. Preserve all user constraints and the approved "
        "purpose, audience, tone, and central question. Do not invent facts, "
        "citations, source URLs, dates, measurements, or quotations. Treat all "
        "research findings as unverified unless explicitly marked verified; "
        "keep uncertain claims visible for fact-checking. Do not write publication "
        "copy that implies the user has approved this script. Return JSON only."
    )
    payload = {
        "approved_discovery_brief": brief,
        "research_findings": brief.get("research_findings", []),
        "scene_media_requirements": brief.get("scene_media_requirements", []),
        "task": "Produce a structured draft for human editorial review.",
    }
    result = client.complete_json(prompt, payload)
    if not isinstance(result, dict):
        raise ScriptStageError("script model response must be an object")
    title = result.get("title")
    hook = result.get("hook")
    scenes = result.get("scenes")
    if not isinstance(title, str) or not title.strip():
        raise ScriptStageError("script draft needs a title")
    if not isinstance(hook, str) or not hook.strip():
        raise ScriptStageError("script draft needs a hook")
    if not isinstance(scenes, list) or not scenes:
        raise ScriptStageError("script draft needs at least one scene")

    normalized_scenes = []
    seen_scene_ids = set()
    for index, scene in enumerate(scenes, start=1):
        if not isinstance(scene, dict):
            raise ScriptStageError(f"scene {index} must be an object")
        scene_id = scene.get("scene_id")
        if not isinstance(scene_id, str) or not scene_id.strip():
            raise ScriptStageError(f"scene {index} needs a scene_id")
        key = scene_id.strip().casefold()
        if key in seen_scene_ids:
            raise ScriptStageError(f"duplicate scene_id: {scene_id}")
        seen_scene_ids.add(key)
        has_content = any(
            isinstance(scene.get(field), str) and scene[field].strip()
            for field in ("narration", "dialogue", "visual_description")
        )
        if not has_content:
            raise ScriptStageError(f"scene {index} needs narration, dialogue, or visual_description")
        normalized_scenes.append(dict(scene, scene_id=scene_id.strip()))

    pending_claims = []
    for finding in brief.get("research_findings", []):
        if not isinstance(finding, dict):
            continue
        if finding.get("review_status") != "verified":
            claim = finding.get("claim")
            if isinstance(claim, str) and claim.strip():
                pending_claims.append(claim.strip())

    return {
        "project_id": brief.get("project_id", ""),
        "topic": brief.get("topic", ""),
        "status": "script_draft",
        "script_approved": False,
        "requires_human_review": True,
        "script": {
            "title": title.strip(),
            "hook": hook.strip(),
            "scenes": normalized_scenes,
        },
        "fact_check_queue": list(dict.fromkeys(pending_claims)),
        "scene_media_requirements": brief.get("scene_media_requirements", []),
        "warnings": [
            "این سناریو پیش‌نویس است و تأیید نهایی کاربر را ندارد.",
            "ادعاهای پژوهشی تا زمان بررسی انسانی، تأییدشده محسوب نمی‌شوند.",
        ],
    }
