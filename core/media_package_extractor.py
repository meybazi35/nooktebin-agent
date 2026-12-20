"""Dedicated ZIP package intake/extraction service for the shared studio.

This layer is transport-agnostic: Telegram, a web dashboard, CLI, or another
client can hand it two local files. It delegates image/path/checksum validation
and deterministic placement to the canonical Media Gateway importer.
"""
from __future__ import annotations

import json
import zipfile
from pathlib import Path

from core.media_gateway import (
    MAX_ARCHIVE_BYTES,
    MediaGatewayError,
    import_external_media_zip,
)

MAX_REQUEST_ARCHIVE_BYTES = 10 * 1024 * 1024
MAX_REQUEST_JSON_BYTES = 2 * 1024 * 1024


def load_trusted_request(request_archive: str | Path) -> dict:
    """Read request.json from the original system-generated request ZIP."""
    path = Path(request_archive)
    if not path.is_file() or path.stat().st_size > MAX_REQUEST_ARCHIVE_BYTES:
        raise MediaGatewayError("original request ZIP is missing or too large")
    try:
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            if names.count("request.json") != 1:
                raise MediaGatewayError("original request ZIP must contain exactly one root request.json")
            info = archive.getinfo("request.json")
            if info.file_size > MAX_REQUEST_JSON_BYTES:
                raise MediaGatewayError("trusted request metadata is too large")
            request = json.loads(archive.read(info).decode("utf-8"))
    except (OSError, zipfile.BadZipFile, UnicodeDecodeError, json.JSONDecodeError):
        raise MediaGatewayError("original request ZIP is invalid") from None
    if not isinstance(request, dict) or request.get("schema_version") != 1:
        raise MediaGatewayError("original request metadata has an unsupported schema")
    return request


def extract_media_package(
    returned_archive: str | Path,
    original_request_archive: str | Path,
    repository_root: str | Path,
    expected_project_id: str | None = None,
) -> dict:
    """Validate and place every image in its exact project/scene assets folder.

    The returned archive is never blindly extracted. Only manifest-listed,
    validated image payloads are written by the canonical importer.
    """
    returned = Path(returned_archive)
    if not returned.is_file() or returned.stat().st_size > MAX_ARCHIVE_BYTES:
        raise MediaGatewayError("returned media ZIP is missing or exceeds the archive limit")
    trusted_request = load_trusted_request(original_request_archive)
    result = import_external_media_zip(
        archive_path=returned,
        repository_root=repository_root,
        expected_request=trusted_request,
        expected_project_id=expected_project_id,
    )
    return {
        **result,
        "extraction_engine": "media_package_extractor",
        "status": "imported_pending_review",
        "human_review_required": True,
    }
