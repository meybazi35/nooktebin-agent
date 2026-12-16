"""Fail-closed skill registry for Noktebin editorial and media tasks."""
from __future__ import annotations
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TASK_PROFILES = {
    "research": ("research-source-verification", "independent-fact-checker"),
    "hook-strategy": ("hook-strategy", "verification-before-completion"),
    "editorial": ("systematic-debugging", "verification-before-completion"),
    "cinematic-directing": ("cinematic-director", "motion-design-director", "agent-watchdog"),
    "editing": ("editing-room", "independent-video-qa", "agent-watchdog"),
    "video-render": ("skill-orchestrator", "research-source-verification", "independent-fact-checker",
                     "motion-design-director", "persian-audio-qa", "independent-video-qa",
                     "systematic-debugging", "agent-watchdog", "verification-before-completion",
                     "cinematic-director", "editing-room", "hook-strategy"),
}
class SkillRegistryError(RuntimeError):
    """A required task skill could not be loaded."""

def load_task_skills(task_type: str):
    if task_type not in TASK_PROFILES:
        raise SkillRegistryError(f"Unknown task type: {task_type}")
    records, sections = [], []
    for skill_id in TASK_PROFILES[task_type]:
        path = ROOT / ".agents" / "skills" / skill_id / "SKILL.md"
        if not path.is_file():
            raise SkillRegistryError(f"Required skill missing: {skill_id}")
        content = path.read_text(encoding="utf-8").strip()
        if not content or not any(line.startswith("# ") for line in content.splitlines()):
            raise SkillRegistryError(f"Malformed skill: {skill_id}")
        records.append({"skill_id": skill_id, "path": str(path.relative_to(ROOT)),
                        "sha256": hashlib.sha256(content.encode("utf-8")).hexdigest(), "status": "loaded"})
        sections.append(f"=== {skill_id} ===\n{content}")
    return records, "\n\n".join(sections)
