"""Structured research evidence ledger.

Research-agent statements remain unverified until a human checks the source.
This module validates metadata only; it does not fetch or authenticate URLs.
"""
from __future__ import annotations

from typing import Any
from urllib.parse import urlparse


def normalize_research_findings(items: Any) -> list[dict[str, str]]:
    """Normalize researcher findings while preserving an explicit review gate."""
    if not isinstance(items, list):
        return []

    findings: list[dict[str, str]] = []
    seen: set[tuple[str, str]] = set()
    for item in items:
        if not isinstance(item, dict):
            continue
        claim = item.get("claim")
        if not isinstance(claim, str) or not claim.strip():
            continue
        claim = claim.strip()[:1000]

        source_url = item.get("source_url", "")
        if not isinstance(source_url, str):
            source_url = ""
        source_url = source_url.strip()[:2000]
        if source_url:
            parsed = urlparse(source_url)
            if parsed.scheme not in {"http", "https"} or not parsed.netloc:
                source_url = ""

        key = (claim.casefold(), source_url.casefold())
        if key in seen:
            continue
        seen.add(key)

        def clean(name: str, limit: int = 500) -> str:
            value = item.get(name, "")
            return value.strip()[:limit] if isinstance(value, str) else ""

        findings.append({
            "claim": claim,
            "source_url": source_url,
            "source_title": clean("source_title"),
            "publisher": clean("publisher"),
            "published_date": clean("published_date", 80),
            "excerpt": clean("excerpt", 500),
            "claim_type": clean("claim_type", 40) or "unspecified",
            "researcher_note": clean("researcher_note"),
            "review_status": "needs_source" if not source_url else "pending_human_review",
        })
    return findings
