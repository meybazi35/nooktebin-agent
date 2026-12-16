"""Shared policy and skill-loading gates for all Noktebin editorial agents."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
AGENT_ORDER = ("yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo")
MANDATORY_SKILLS = (
    "systematic-debugging",
    "agent-watchdog",
    "verification-before-completion",
)

class GovernanceError(RuntimeError):
    """Raised when an agent cannot satisfy the shared execution contract."""

def _read_required(path: Path) -> str:
    if not path.is_file():
        raise GovernanceError(f"Required governance instruction is missing: {path.relative_to(ROOT)}")
    return path.read_text(encoding="utf-8").strip()

def load_agent_instructions(agent: str) -> tuple[str, list[str]]:
    if agent not in AGENT_ORDER:
        raise GovernanceError(f"Unknown agent role: {agent}")
    shared = _read_required(ROOT / "AGENTS.md")
    role_path = ROOT / "skills" / agent / "SKILL.md"
    role = _read_required(role_path)
    qa_parts = []
    for skill in MANDATORY_SKILLS:
        path = ROOT / ".agents" / "skills" / skill / "SKILL.md"
        qa_parts.append(_read_required(path))
    names = ["shared-agent-contract", f"role:{agent}", *MANDATORY_SKILLS]
    combined = "\n\n".join([
        "=== SHARED AGENT CONTRACT ===", shared,
        "=== ROLE SKILL ===", role,
        *[f"=== REQUIRED QA SKILL: {name} ===\n{body}" for name, body in zip(MANDATORY_SKILLS, qa_parts)]
    ])
    return combined, names

def validate_agent_envelope(agent: str, envelope: dict) -> dict:
    """Fail closed on identity, draft status, review gate, or malformed payload."""
    if agent not in AGENT_ORDER or not isinstance(envelope, dict):
        raise GovernanceError("Invalid agent identity or output envelope")
    if envelope.get("agent") != agent:
        raise GovernanceError(f"{agent} returned mismatched agent identity")
    if envelope.get("status") != "draft":
        raise GovernanceError(f"{agent} must return status=draft")
    if envelope.get("requires_human_review") is not True:
        raise GovernanceError(f"{agent} removed the mandatory human-review gate")
    if not isinstance(envelope.get("payload"), dict):
        raise GovernanceError(f"{agent} payload must be a JSON object")
    if not isinstance(envelope.get("warnings", []), list):
        raise GovernanceError(f"{agent} warnings must be a list")
    return {
        "agent": agent,
        "gate": "passed",
        "requires_human_review": True,
        "publication_approved": False,
    }
