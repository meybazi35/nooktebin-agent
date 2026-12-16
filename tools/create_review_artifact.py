"""Create a review-only, credential-redacted view of the six-agent output."""
import json
import re
import sys
from pathlib import Path

SENSITIVE_KEY = re.compile(r"(secret|password|token|api.?key|authorization|credential)", re.I)


def scrub(value):
    if isinstance(value, dict):
        cleaned = {}
        for key, item in value.items():
            if SENSITIVE_KEY.search(str(key)):
                continue
            if key == "snippet":
                continue
            cleaned[key] = scrub(item)
        return cleaned
    if isinstance(value, list):
        return [scrub(item) for item in value]
    if isinstance(value, str):
        # Avoid accidentally publishing bearer/API-key shaped strings.
        value = re.sub(r"(?i)bearer\\s+[A-Za-z0-9._~+/-]+=*", "[REDACTED]", value)
        return value
    return value


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python tools/create_review_artifact.py INPUT OUTPUT")
    source = json.loads(Path(sys.argv[1]).read_text(encoding="utf-8"))
    review = {
        "project": source.get("project"),
        "topic": source.get("topic"),
        "pipeline_status": source.get("pipeline_status"),
        "agent_order": source.get("agent_order", []),
        "llm_enabled": source.get("llm_enabled", False),
        "search_enabled": source.get("search_enabled", False),
        "search_run": scrub(source.get("search_run", {})),
        "outputs": scrub(source.get("outputs", [])),
        "publication_approved": False,
        "requires_human_review": True,
    }
    Path(sys.argv[2]).write_text(
        json.dumps(review, ensure_ascii=False, indent=2) + "\\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
