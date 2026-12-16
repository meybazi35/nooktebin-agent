"""Optional Firecrawl page extraction for Noktebin research.

Disabled unless FIRECRAWL_API_KEY is configured. It only enriches existing
search-result URLs, never changes the render/TTS path, and fails open so video
production continues if Firecrawl is unavailable or its quota is exhausted.
"""
import json
import os
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlparse
from urllib.request import Request, urlopen

ENDPOINT = "https://api.firecrawl.dev/v1/scrape"
MAX_PAGES = 3
MAX_MARKDOWN_CHARS = 5000


def is_enabled():
    return bool(os.getenv("FIRECRAWL_API_KEY", "").strip())


def enrich_sources(sources, timeout=18):
    """Enrich up to three existing HTTPS source records; never raises provider errors."""
    key = os.getenv("FIRECRAWL_API_KEY", "").strip()
    metadata = {
        "enabled": bool(key),
        "provider": "firecrawl" if key else None,
        "pages_attempted": 0,
        "pages_enriched": 0,
        "warning": None,
    }
    if not key:
        return sources, metadata

    enriched = [dict(item) if isinstance(item, dict) else item for item in (sources or [])]
    candidates = []
    for index, item in enumerate(enriched):
        if not isinstance(item, dict):
            continue
        url = item.get("url")
        parsed = urlparse(url) if isinstance(url, str) else None
        if parsed and parsed.scheme == "https" and parsed.netloc:
            candidates.append((index, url))
        if len(candidates) >= MAX_PAGES:
            break

    retrieved_at = datetime.now(timezone.utc).isoformat()
    for index, url in candidates:
        metadata["pages_attempted"] += 1
        body = json.dumps({
            "url": url,
            "formats": ["markdown"],
            "onlyMainContent": True,
        }).encode("utf-8")
        request = Request(
            ENDPOINT,
            data=body,
            headers={
                "Authorization": "Bearer " + key,
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            method="POST",
        )
        try:
            with urlopen(request, timeout=timeout) as response:
                payload = json.loads(response.read(2_000_000).decode("utf-8"))
            data = payload.get("data", {}) if isinstance(payload, dict) else {}
            markdown = data.get("markdown") if isinstance(data, dict) else None
            if isinstance(markdown, str) and markdown.strip():
                enriched[index]["page_content_excerpt"] = markdown.strip()[:MAX_MARKDOWN_CHARS]
                enriched[index]["page_retrieved_at"] = retrieved_at
                enriched[index]["extraction_provider"] = "firecrawl"
                metadata["pages_enriched"] += 1
        except HTTPError as exc:
            metadata["warning"] = f"Firecrawl returned HTTP {exc.code}; existing search results were retained."
            break
        except (URLError, TimeoutError, OSError, UnicodeDecodeError, json.JSONDecodeError):
            metadata["warning"] = "Firecrawl was unavailable; existing search results were retained."
            break

    if metadata["pages_enriched"]:
        metadata["warning"] = (
            "استخراج صفحه با Firecrawl انجام شد؛ محتوای استخراج‌شده منبع تأییدشده نیست "
            "و باید توسط انسان بررسی شود."
        )
    elif candidates and not metadata["warning"]:
        metadata["warning"] = "Firecrawl content was unavailable; existing search results were retained."
    return enriched, metadata
