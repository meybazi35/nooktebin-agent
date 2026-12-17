"""Keyless GDELT DOC 2.0 news-search adapter.

This is a news-coverage discovery signal, not a social-media trend or virality API.
GDELT article metadata is an unverified research lead; pages and claim support
must still be reviewed. One request per invocation; no automatic retry on 429.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

from evidence import normalize_sources


ENDPOINT = "https://api.gdeltproject.org/api/v2/doc/doc"
DEFAULT_NOKTEBIN_QUERY = '("artificial intelligence" OR deepfake OR misinformation OR "fake video" OR "social media")'
ALLOWED_TIMESPANS = {"1d", "3d", "7d", "30d"}


class NewsSearchError(RuntimeError):
    pass


def _published_at(value):
    if not isinstance(value, str) or not value.strip():
        return None
    candidate = value.strip()
    for fmt in ("%Y%m%dT%H%M%SZ", "%Y%m%d%H%M%S"):
        try:
            return datetime.strptime(candidate, fmt).replace(tzinfo=timezone.utc).isoformat()
        except ValueError:
            pass
    return None


def search_news(query=None, *, timespan="7d", max_records=30, timeout=25):
    """Fetch recent GDELT article metadata and normalize it as unverified sources."""
    if query is None:\n        query = DEFAULT_NOKTEBIN_QUERY
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query must be a non-empty string")
    if timespan not in ALLOWED_TIMESPANS:
        raise ValueError("timespan must be one of " + ", ".join(sorted(ALLOWED_TIMESPANS)))
    try:
        max_records = int(max_records)
    except (TypeError, ValueError):
        raise ValueError("max_records must be an integer") from None
    if not 1 <= max_records <= 75:
        raise ValueError("max_records must be between 1 and 75")

    params = {
        "query": query.strip(),
        "mode": "ArtList",
        "format": "json",
        "maxrecords": max_records,
        "timespan": timespan,
        "sort": "DateDesc",
    }
    request = Request(
        ENDPOINT + "?" + urlencode(params),
        headers={"Accept": "application/json", "User-Agent": "NoktebinResearch/0.1"},
        method="GET",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
    except HTTPError as exc:
        if exc.code == 429:
            raise NewsSearchError("GDELT rate limit reached; no retry was attempted") from None
        raise NewsSearchError(f"GDELT returned HTTP {exc.code}") from None
    except (URLError, TimeoutError, OSError):
        raise NewsSearchError("Could not reach GDELT DOC API") from None
    except UnicodeDecodeError:
        raise NewsSearchError("GDELT returned non-UTF-8 data") from None

    try:
        payload = json.loads(raw)
    except json.JSONDecodeError:
        raise NewsSearchError("GDELT returned a non-JSON response") from None
    if not isinstance(payload, dict) or not isinstance(payload.get("articles", []), list):
        raise NewsSearchError("GDELT response did not contain an articles array")

    retrieved_at = datetime.now(timezone.utc).isoformat()
    raw_sources = []
    for article in payload.get("articles", []):
        if not isinstance(article, dict):
            continue
        url = article.get("url")
        title = article.get("title")
        if not isinstance(url, str) or not isinstance(title, str) or not title.strip():
            continue
        host = str(article.get("domain") or urlparse(url).hostname or "").lower()
        raw_sources.append({
            "source_id": f"gdelt-{len(raw_sources) + 1:03d}",
            "url": url,
            "title": title.strip(),
            "publisher": host,
            "published_at": _published_at(article.get("seendate")),
            "retrieved_at": retrieved_at,
            "snippet": "",
            "checked_by_human": False,
        })

    sources, warnings = normalize_sources(raw_sources)
    metadata = {
        "enabled": True,
        "provider": "GDELT DOC 2.0",
        "query": query.strip(),
        "timespan": timespan,
        "performed_at": retrieved_at,
        "result_count": len(sources),
        "signal_type": "news_coverage_sample",
        "social_trend_verified": False,
        "warning": "GDELT coverage is a news-attention signal, not proof of social-media popularity or virality. Article pages and claim support remain unverified.",
        "attribution": "Data from the GDELT Project (https://www.gdeltproject.org/).",
        "normalization_warnings": warnings,
    }
    return sources, metadata
