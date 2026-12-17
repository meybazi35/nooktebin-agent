"""Versioned, fail-closed skill registry for Noktebin task profiles."""
from __future__ import annotations

import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

TASK_PROFILES = {
    "research": (
        "skill-orchestrator",
        "research-source-verification",
        "independent-fact-checker",
    ),
    "editorial": (
        "skill-orchestrator",
        "independent-fact-checker",
        "systematic-debugging",
        "agent-watchdog",
        "verification-before-completion",
    ),
    "motion-design": (
        "skill-orchestrator",
        "motion-design-director",
        "independent-video-qa",
        "verification-before-completion",
    ),
    "persian-audio": (
        "skill-orchestrator",
        "persian-audio-qa",
        "independent-video-qa",
        "verification-before-completion",
    ),
    "video-render": (
        "skill-orchestrator",
        "motion-design-director",
        "persian-audio-qa",
        "independent-video-qa",
        "systematic-debugging",
        "agent-watchdog",
        "verification-before-completion",
    ),
}


class SkillRegistryError(RuntimeError):
    """Raised when a required task profile or skill cannot be loaded."""


def required_skill_ids(task_type: str) -> tuple[str, ...]:
    try:
        return TASK_PROFILES[task_type]
    except KeyError as exc:
        raise SkillRegistryError(f"Unknown task type: {task_type}") from exc


def load_task_skills(task_type: str) -> tuple[list[dict], str]:
    """Load every required skill and return trace-ready records plus combined text."""
    records = []
    sections = []
    for skill_id in required_skill_ids(task_type):
        path = ROOT / ".agents" / "skills" / skill_id / "SKILL.md"
        if not path.is_file():
            raise SkillRegistryError(f"Required skill missing: {skill_id}")
        content = path.read_text(encoding="utf-8").strip()
        # Accept both Agent Skills frontmatter documents and the repository's
        # existing plain-Markdown QA skills; both must contain a real heading.
        if not content or not any(line.startswith("# ") for line in content.splitlines()):
            raise SkillRegistryError(f"Malformed skill document: {skill_id}")
        digest = hashlib.sha256(content.encode("utf-8")).hexdigest()
        records.append({
            "skill_id": skill_id,
            "skill_path": str(path.relative_to(ROOT)),
            "content_sha256": digest,
            "status": "loaded",
        })
        sections.append(f"=== SKILL: {skill_id} ===\n{content}")
    return records, "\n\n".join(sections)
