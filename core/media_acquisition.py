"""No-key Wikimedia Commons image discovery and licensed asset intake.

Uses only the Python standard library. Search results are candidates, not
proof of suitability. Only explicit permissive/public-domain license labels
are eligible for automatic download; every manifest entry retains attribution.
"""
import hashlib
import json
import mimetypes
import re
import time
from pathlib import Path
from urllib.parse import urlencode, urlparse
from urllib.request import Request, urlopen


COMMONS_API = "https://commons.wikimedia.org/w/api.php"
USER_AGENT = "ZeroCostStudioMediaIntake/0.1 (educational project; contact: repository owner)"
ALLOWED_LICENSE_PREFIXES = (
    "cc0",
    "cc by",
    "cc by-sa",
    "public domain",
    "pd",
)
DEFAULT_MAX_BYTES = 15 * 1024 * 1024


class MediaAcquisitionError(RuntimeError):
    pass


def _request_json(url: str, timeout: int = 20) -> dict:
    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=timeout) as response:
            payload = response.read(4 * 1024 * 1024 + 1)
    except Exception as exc:
        raise MediaAcquisitionError("Commons API request failed") from exc
    if len(payload) > 4 * 1024 * 1024:
        raise MediaAcquisitionError("Commons API response exceeded size limit")
    try:
        return json.loads(payload.decode("utf-8"))
    except (UnicodeDecodeError, json.JSONDecodeError) as exc:
        raise MediaAcquisitionError("Commons API returned invalid JSON") from exc


def _metadata_value(metadata: dict, key: str) -> str:
    value = metadata.get(key, {})
    if isinstance(value, dict):
        return str(value.get("value", "")).strip()
    return str(value).strip()


def is_reusable_license(license_name: str) -> bool:
    normalized = re.sub(r"\\s+", " ", (license_name or "").strip().lower())
    if normalized == "cc0" or normalized.startswith("cc0 "):
        return True
    if normalized.startswith("public domain") or normalized == "pd" or normalized.startswith("pd-"):
        return True
    parts = normalized.split()
    if len(parts) < 3 or parts[0] != "cc":
        return False
    if parts[1] == "by":
        version_index = 2
    elif parts[1] == "by-sa":
        version_index = 2
    else:
        return False
    return bool(re.match(r"^\\d", parts[version_index]))


def search_commons(query: str, limit: int = 8) -> list[dict]:
    """Search Commons and return candidates with explicit license metadata."""
    if not isinstance(query, str) or not query.strip():
        raise ValueError("query is required")
    if not isinstance(limit, int) or limit < 1 or limit > 20:
        raise ValueError("limit must be between 1 and 20")

    params = urlencode({
        "action": "query",
        "generator": "search",
        "gsrsearch": "filetype:bitmap " + query.strip(),
        "gsrnamespace": 6,
        "gsrlimit": limit,
        "prop": "imageinfo",
        "iiprop": "url|extmetadata",
        "iiurlwidth": 1600,
        "format": "json",
        "formatversion": 2,
    })
    data = _request_json(COMMONS_API + "?" + params)
    pages = data.get("query", {}).get("pages", [])
    results = []
    for page in pages if isinstance(pages, list) else []:
        info_list = page.get("imageinfo", [])
        if not info_list:
            continue
        info = info_list[0]
        meta = info.get("extmetadata", {})
        license_name = _metadata_value(meta, "LicenseShortName")
        if not is_reusable_license(license_name):
            continue
        file_url = info.get("url")
        if not isinstance(file_url, str) or not file_url.startswith("https://"):
            continue
        results.append({
            "source": "Wikimedia Commons",
            "source_page": page.get("canonicalurl") or page.get("fullurl"),
            "title": page.get("title", ""),
            "download_url": file_url,
            "license": license_name,
            "license_url": _metadata_value(meta, "LicenseUrl"),
            "artist": _metadata_value(meta, "Artist"),
            "credit": _metadata_value(meta, "Credit"),
            "description": _metadata_value(meta, "ImageDescription"),
            "retrieved_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
            "human_review_required": True,
        })
    return results


def _safe_extension(url: str, content_type: str) -> str:
    suffix = Path(urlparse(url).path).suffix.lower()
    if suffix in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff"}:
        return suffix
    guessed = mimetypes.guess_extension(content_type.split(";", 1)[0].strip())
    return guessed if guessed in {".jpg", ".jpeg", ".png", ".webp", ".gif", ".tif", ".tiff"} else ".img"


def download_candidate(
    candidate: dict,
    output_dir: str | Path,
    max_bytes: int = DEFAULT_MAX_BYTES,
) -> dict:
    """Download a previously discovered candidate and append a provenance record."""
    if not isinstance(candidate, dict) or not is_reusable_license(candidate.get("license", "")):
        raise MediaAcquisitionError("candidate does not have an approved license label")
    url = candidate.get("download_url")
    if not isinstance(url, str) or not url.startswith("https://"):
        raise MediaAcquisitionError("candidate download URL must use HTTPS")
    if not isinstance(max_bytes, int) or max_bytes < 1:
        raise ValueError("max_bytes must be positive")

    request = Request(url, headers={"User-Agent": USER_AGENT})
    try:
        with urlopen(request, timeout=30) as response:
            content_type = response.headers.get("Content-Type", "").lower()
            if not content_type.startswith("image/"):
                raise MediaAcquisitionError("download is not an image content type")
            data = response.read(max_bytes + 1)
    except MediaAcquisitionError:
        raise
    except Exception as exc:
        raise MediaAcquisitionError("asset download failed") from exc
    if len(data) > max_bytes:
        raise MediaAcquisitionError("asset exceeds configured size limit")
    if not data:
        raise MediaAcquisitionError("empty image download")

    digest = hashlib.sha256(data).hexdigest()
    directory = Path(output_dir)
    directory.mkdir(parents=True, exist_ok=True)
    extension = _safe_extension(url, content_type)
    asset_path = directory / (digest[:20] + extension)
    if not asset_path.exists():
        asset_path.write_bytes(data)

    record = dict(candidate)
    record.update({
        "local_file": asset_path.name,
        "sha256": digest,
        "bytes": len(data),
        "content_type": content_type.split(";", 1)[0],
        "downloaded_at": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
        "human_review_required": True,
    })
    manifest_path = directory / "media-manifest.json"
    manifest = []
    if manifest_path.exists():
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            raise MediaAcquisitionError("existing media manifest is unreadable") from exc
    if not any(item.get("sha256") == digest for item in manifest if isinstance(item, dict)):
        manifest.append(record)
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return record
