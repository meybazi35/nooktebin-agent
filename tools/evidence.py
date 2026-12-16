"""Evidence normalization and claim traceability helpers (stdlib only)."""
from datetime import datetime, timezone
from urllib.parse import urlparse


CLAIM_TYPES = {"fact", "analysis", "hypothesis"}
CONFIDENCE_LEVELS = {"low", "medium", "high"}


def _iso_date(value, field, source_id):
    if value in (None, ""):
        return None
    if not isinstance(value, str):
        raise ValueError(f"{source_id}.{field} must be an ISO-8601 string")
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        raise ValueError(f"{source_id}.{field} must be an ISO-8601 date or datetime") from None
    return value


def normalize_sources(raw_sources):
    """Validate supplied source metadata without claiming that URLs were fetched."""
    if raw_sources is None:
        raw_sources = []
    if not isinstance(raw_sources, list):
        raise ValueError("'sources' must be a list")

    normalized, warnings = [], []
    for index, raw in enumerate(raw_sources, start=1):
        if isinstance(raw, str):
            raw = {"url": raw}
        if not isinstance(raw, dict):
            raise ValueError(f"sources[{index - 1}] must be a URL string or object")

        source_id = str(raw.get("source_id") or f"source-{index:03d}").strip()
        url = raw.get("url")
        if not isinstance(url, str) or not url.strip():
            raise ValueError(f"{source_id}.url is required")
        url = url.strip()
        parsed = urlparse(url)
        if parsed.scheme not in {"http", "https"} or not parsed.netloc or parsed.username or parsed.password:
            raise ValueError(f"{source_id}.url must be a valid public HTTP(S) URL")

        published_at = _iso_date(raw.get("published_at"), "published_at", source_id)
        retrieved_at = _iso_date(raw.get("retrieved_at"), "retrieved_at", source_id)
        checked_by_human = raw.get("checked_by_human", False)
        if not isinstance(checked_by_human, bool):
            raise ValueError(f"{source_id}.checked_by_human must be boolean")

        item = {
            "source_id": source_id,
            "url": url,
            "title": str(raw.get("title", "")).strip(),
            "publisher": str(raw.get("publisher", "")).strip(),
            "published_at": published_at,
            "retrieved_at": retrieved_at,
            "snippet": str(raw.get("snippet", "")).strip(),
            "checked_by_human": checked_by_human,
            "verification_status": "human_checked" if checked_by_human else "unverified",
        }
        normalized.append(item)
        if not item["title"] or not item["publisher"]:
            warnings.append(f"{source_id}: عنوان یا ناشر منبع ثبت نشده است.")
        if not published_at:
            warnings.append(f"{source_id}: تاریخ انتشار مشخص نیست؛ تازگی منبع قابل ارزیابی نیست.")
        if not retrieved_at:
            warnings.append(f"{source_id}: زمان دریافت منبع ثبت نشده است.")
        if not checked_by_human:
            warnings.append(f"{source_id}: محتوای منبع هنوز توسط انسان بررسی نشده است.")

    ids = [item["source_id"] for item in normalized]
    if len(ids) != len(set(ids)):
        raise ValueError("source_id values must be unique")
    return normalized, warnings


def normalize_claims(raw_claims, sources):
    """Attach claims to known source IDs and flag unsupported factual assertions."""
    if raw_claims is None:
        raw_claims = []
    if not isinstance(raw_claims, list):
        raise ValueError("'claims' must be a list")

    source_by_id = {source["source_id"]: source for source in sources}
    claims, warnings = [], []
    seen_ids = set()
    for index, raw in enumerate(raw_claims, start=1):
        if not isinstance(raw, dict):
            raise ValueError(f"claims[{index - 1}] must be an object")
        claim_id = str(raw.get("claim_id") or f"claim-{index:03d}").strip()
        if claim_id in seen_ids:
            raise ValueError("claim_id values must be unique")
        seen_ids.add(claim_id)

        text = raw.get("text")
        if not isinstance(text, str) or not text.strip():
            raise ValueError(f"{claim_id}.text is required")
        claim_type = raw.get("type", "analysis")
        if claim_type not in CLAIM_TYPES:
            raise ValueError(f"{claim_id}.type must be one of {sorted(CLAIM_TYPES)}")
        confidence = raw.get("confidence", "low")
        if confidence not in CONFIDENCE_LEVELS:
            raise ValueError(f"{claim_id}.confidence must be one of {sorted(CONFIDENCE_LEVELS)}")
        refs = raw.get("source_ids", [])
        if not isinstance(refs, list) or any(not isinstance(ref, str) for ref in refs):
            raise ValueError(f"{claim_id}.source_ids must be a list of source IDs")
        unknown = [ref for ref in refs if ref not in source_by_id]
        if unknown:
            raise ValueError(f"{claim_id} references unknown sources: {', '.join(unknown)}")

        human_checked_refs = [
            ref for ref in refs if source_by_id[ref]["checked_by_human"]
        ]
        if claim_type == "fact" and not refs:
            status = "unsupported_fact"
            warnings.append(f"{claim_id}: ادعای واقعیت بدون ارجاع به منبع ثبت شده است.")
        elif claim_type == "fact" and not human_checked_refs:
            status = "source_review_required"
            warnings.append(f"{claim_id}: منبع ارجاع‌شده هنوز بررسی انسانی نشده است.")
        else:
            status = "needs_editorial_review"

        claims.append({
            "claim_id": claim_id,
            "text": text.strip(),
            "type": claim_type,
            "source_ids": refs,
            "confidence": confidence,
            "review_status": status,
        })
    return claims, warnings
