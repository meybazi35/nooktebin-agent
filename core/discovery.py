"""Reusable pre-production discovery room contracts and approval gate.

Specialist outputs are proposals. This module consolidates them into a
project-neutral brief; it does not call an LLM or invent missing research.
"""
from dataclasses import asdict, dataclass, field
from typing import Any, Iterable

from core.research_evidence import normalize_research_findings


SPECIALIST_ROLES = (
    "hook_specialist",
    "researcher",
    "scriptwriter",
    "main_director",
    "art_director",
    "director_of_photography",
    "skeptical_viewer",
    "session_coordinator",
)

LIST_FIELDS = (
    "research_scope",
    "source_plan",
    "visual_recommendations",
    "camera_recommendations",
    "user_constraints",
    "skeptical_objections",
    "unresolved_facts",
)


def _unique_text(items: Iterable[Any]) -> list[str]:
    result = []
    seen = set()
    for item in items or ():
        if not isinstance(item, str):
            continue
        value = item.strip()
        key = value.casefold()
        if value and key not in seen:
            seen.add(key)
            result.append(value)
    return result


@dataclass
class DiscoveryBrief:
    project_id: str
    topic: str
    purpose: str = ""
    audience: str = ""
    hook: str = ""
    central_question: str = ""
    research_scope: list[str] = field(default_factory=list)
    source_plan: list[str] = field(default_factory=list)
    tone: str = ""
    visual_style: str = ""
    visual_recommendations: list[str] = field(default_factory=list)
    camera_recommendations: list[str] = field(default_factory=list)
    user_constraints: list[str] = field(default_factory=list)
    skeptical_objections: list[str] = field(default_factory=list)
    unresolved_facts: list[str] = field(default_factory=list)
    scene_media_requirements: list[dict] = field(default_factory=list)
    research_findings: list[dict] = field(default_factory=list)
    participating_roles: list[str] = field(default_factory=list)
    missing_fields: list[str] = field(default_factory=list)
    status: str = "discovery_incomplete"
    user_approved: bool = False

    def to_dict(self) -> dict:
        return asdict(self)

    @property
    def script_unlocked(self) -> bool:
        return self.status == "discovery_complete" and self.user_approved


def build_discovery_brief(
    project_id: str,
    topic: str,
    contributions: Iterable[dict],
    known_answers: dict | None = None,
    user_constraints: Iterable[str] = (),
) -> DiscoveryBrief:
    """Merge specialist notes without treating absent fields as known facts."""
    if not isinstance(project_id, str) or not project_id.strip():
        raise ValueError("project_id is required")
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("topic is required")

    notes = [item for item in contributions or () if isinstance(item, dict)]
    known = known_answers if isinstance(known_answers, dict) else {}
    brief = DiscoveryBrief(
        project_id=project_id.strip(),
        topic=topic.strip(),
        purpose=str(known.get("purpose", "")).strip(),
        audience=str(known.get("audience", "")).strip(),
        hook=str(known.get("hook", "")).strip(),
        central_question=str(known.get("central_question", "")).strip(),
        tone=str(known.get("tone", "")).strip(),
        visual_style=str(known.get("visual_style", "")).strip(),
        user_constraints=_unique_text(user_constraints),
    )

    for item in notes:
        role = item.get("role")
        if isinstance(role, str) and role in SPECIALIST_ROLES and role not in brief.participating_roles:
            brief.participating_roles.append(role)
        for scalar in ("purpose", "audience", "hook", "central_question", "tone", "visual_style"):
            if not getattr(brief, scalar) and isinstance(item.get(scalar), str):
                setattr(brief, scalar, item[scalar].strip())

    research_findings = []
    for item in notes:
        if item.get("role") == "researcher":
            research_findings.extend(normalize_research_findings(item.get("research_findings", [])))
    brief.research_findings = normalize_research_findings(research_findings)

    media_requirements = []
    seen_scene_ids = set()
    for item in notes:
        value = item.get("scene_media_requirements", [])
        if isinstance(value, list):
            for requirement in value:
                if not isinstance(requirement, dict):
                    continue
                scene_id = requirement.get("scene_id")
                if isinstance(scene_id, str) and scene_id.strip():
                    key = scene_id.strip().casefold()
                    if key not in seen_scene_ids:
                        seen_scene_ids.add(key)
                        media_requirements.append(dict(requirement))
    brief.scene_media_requirements = media_requirements

    for field_name in LIST_FIELDS:
        collected = list(getattr(brief, field_name))
        for item in notes:
            value = item.get(field_name, [])
            if isinstance(value, str):
                collected.append(value)
            elif isinstance(value, list):
                collected.extend(value)
        setattr(brief, field_name, _unique_text(collected))

    required = ("purpose", "audience", "hook", "central_question", "tone", "visual_style")
    brief.missing_fields = [name for name in required if not getattr(brief, name)]
    if brief.missing_fields:
        brief.status = "discovery_incomplete"
    else:
        brief.status = "discovery_complete"
    return brief


def approve_discovery(brief: DiscoveryBrief, approved: bool) -> DiscoveryBrief:
    """Record an explicit human decision; incomplete briefs cannot be approved."""
    if not isinstance(brief, DiscoveryBrief):
        raise TypeError("brief must be a DiscoveryBrief")
    if approved and brief.status != "discovery_complete":
        raise ValueError("cannot approve an incomplete discovery brief")
    brief.user_approved = bool(approved)
    return brief
