"""Optional Brave Search API adapter for live research (stdlib only).

Disabled unless NOKTEBIN_SEARCH_API_KEY is configured. Search results are
untrusted leads, not verified evidence.
"""
import json
import os
from datetime import datetime, timezone
from urllib.error import HTTPError, URLError
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen

from evidence import normalize_sources


class SearchConfigurationError(RuntimeError):
    pass


class SearchRequestError(RuntimeError):
    pass


ENDPOINT = "https://api.search.brave.com/res/v1/web/search"
FRESHNESS_VALUES = {"pd", "pw", "pm", "py"}


def is_enabled():
    return bool(os.getenv("NOKTEBIN_SEARCH_API_KEY", "").strip())


def _configuration():
    key = os.getenv("NOKTEBIN_SEARCH_API_KEY", "").strip()
    if not key:
        return None
    provider = os.getenv("NOKTEBIN_SEARCH_PROVIDER", "brave").strip().lower()
    if provider != "brave":
        raise SearchConfigurationError("Only the brave search provider is currently supported")
    try:
        count = int(os.getenv("NOKTEBIN_SEARCH_COUNT", "8"))
    except ValueError:
        raise SearchConfigurationError("NOKTEBIN_SEARCH_COUNT must be an integer") from None
    if not 1 <= count <= 20:
        raise SearchConfigurationError("NOKTEBIN_SEARCH_COUNT must be between 1 and 20")

    freshness = os.getenv("NOKTEBIN_SEARCH_FRESHNESS", "").strip().lower()
    if freshness and freshness not in FRESHNESS_VALUES:
        raise SearchConfigurationError("NOKTEBIN_SEARCH_FRESHNESS must be pd, pw, pm, or py")
    country = os.getenv("NOKTEBIN_SEARCH_COUNTRY", "ALL").strip().upper()
    if len(country) != 2 and country != "ALL":
        raise SearchConfigurationError("NOKTEBIN_SEARCH_COUNTRY must be a two-letter code or ALL")
    language = os.getenv("NOKTEBIN_SEARCH_LANG", "fa").strip().lower()
    if len(language) < 2:
        raise SearchConfigurationError("NOKTEBIN_SEARCH_LANG must be a language code")
    return key, count, freshness, country, language


def _published_date(value):
    if not isinstance(value, str) or not value.strip():
        return None
    candidate = value.strip().replace("Z", "+00:00")
    try:
        datetime.fromisoformat(candidate)
        return value.strip()
    except ValueError:
        return None


def search_topic(topic, timeout=25):
    """Return normalized Brave web results and safe run metadata."""
    config = _configuration()
    if config is None:
        return [], {"enabled": False, "provider": None, "query": topic, "result_count": 0}
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("topic must be a non-empty string")

    api_key, count, freshness, country, language = config
    params = {"q": topic.strip(), "count": count, "country": country,
              "search_lang": language, "safesearch": "strict"}
    if freshness:
        params["freshness"] = freshness
    request = Request(
        ENDPOINT + "?" + urlencode(params),
        headers={"Accept": "application/json", "X-Subscription-Token": api_key},
        method="GET",
    )
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = json.loads(response.read().decode("utf-8"))
    except HTTPError as exc:
        raise SearchRequestError(f"Search provider returned HTTP {exc.code}") from None
    except (URLError, TimeoutError, OSError):
        raise SearchRequestError("Could not reach the configured search provider") from None
    except (UnicodeDecodeError, json.JSONDecodeError):
        raise SearchRequestError("Search provider returned an invalid response") from None

    if not isinstance(payload, dict):
        raise SearchRequestError("Search provider response must be a JSON object")
    web = payload.get("web") or {}
    results = web.get("results", []) if isinstance(web, dict) else []
    if not isinstance(results, list):
        raise SearchRequestError("Search provider returned an invalid results list")

    retrieved_at = datetime.now(timezone.utc).isoformat()
    raw_sources = []
    for item in results:
        if not isinstance(item, dict):
            continue
        url = item.get("url")
        title = item.get("title")
        if not isinstance(url, str) or not isinstance(title, str) or not title.strip():
            continue
        host = urlparse(url).hostname or ""
        raw_sources.append({
            "source_id": f"brave-{len(raw_sources) + 1:03d}",
            "url": url,
            "title": title.strip(),
            "publisher": host.lower(),
            "published_at": _published_date(item.get("page_age")),
            "retrieved_at": retrieved_at,
            "snippet": str(item.get("description") or "").strip(),
            "checked_by_human": False,
        })

    sources, _ = normalize_sources(raw_sources)
    metadata = {
        "enabled": True,
        "provider": "brave",
        "query": topic.strip(),
        "performed_at": retrieved_at,
        "result_count": len(sources),
        "freshness_filter": freshness or None,
        "country": country,
        "search_language": language,
        "warning": "نتایج جست‌وجو سرنخ تحقیق هستند؛ محتوای صفحات و پشتیبانی آن‌ها از ادعاها هنوز بررسی انسانی نشده است.",
    }
    return sources, metadata
