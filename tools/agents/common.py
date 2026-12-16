"""Shared validation and output helpers; standard-library only."""
from datetime import datetime, timezone

def require_text(data, key):
    value = data.get(key)
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"'{key}' must be a non-empty string")
    return value.strip()

def source_list(data):
    sources = data.get("sources", [])
    if not isinstance(sources, list):
        raise ValueError("'sources' must be a list")
    clean = []
    for item in sources:
        if isinstance(item, str) and item.strip():
            clean.append({"url": item.strip(), "label": "user-supplied", "checked": False})
        elif isinstance(item, dict) and isinstance(item.get("url"), str) and item["url"].strip():
            clean.append({"url": item["url"].strip(), "label": str(item.get("label", "user-supplied")), "checked": bool(item.get("checked", False))})
    return clean

def envelope(agent, topic, payload, warnings=None):
    return {
        "agent": agent,
        "topic": topic,
        "created_at": datetime.now(timezone.utc).isoformat(),
        "status": "draft",
        "payload": payload,
        "warnings": warnings or [],
        "requires_human_review": True,
    }
