"""Offline media gateway: external ZIP request packs and safe asset imports.

No network calls, credentials, or external provider dependencies are used here.
"""
from __future__ import annotations

import hashlib
import json
import re
import zipfile
from pathlib import Path, PurePosixPath

MAX_ARCHIVE_BYTES = 500 * 1024 * 1024
MAX_TOTAL_UNCOMPRESSED_BYTES = 400 * 1024 * 1024
MAX_FILES = 250
MAX_ASSET_BYTES = 30 * 1024 * 1024
ALLOWED_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_MEDIA_TYPES = {"image/png", "image/jpeg", "image/webp"}


class MediaGatewayError(ValueError):
    """Invalid external media request or unsafe import archive."""


def safe_slug(value: str, field: str = "identifier") -> str:
    if not isinstance(value, str) or not value.strip():
        raise MediaGatewayError(field + " is required")
    slug = re.sub(r"[^a-zA-Z0-9_-]+", "-", value.strip()).strip("-_").lower()
    if not slug or len(slug) > 64:
        raise MediaGatewayError(field + " must resolve to a 1-64 character safe identifier")
    return slug


def _scene_prompts(script: dict, character_bibles) -> list[dict]:
    scenes = script.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        raise MediaGatewayError("approved script must contain scenes")
    if not isinstance(character_bibles, (dict, list)) or not character_bibles:
        raise MediaGatewayError("character_bibles are required")
    bible_text = json.dumps(character_bibles, ensure_ascii=False, indent=2)
    result, seen = [], set()
    for index, scene in enumerate(scenes, 1):
        if not isinstance(scene, dict):
            raise MediaGatewayError("script scene must be an object")
        scene_id = safe_slug(scene.get("scene_id", ""), "scene_id")
        if scene_id in seen:
            raise MediaGatewayError("duplicate scene_id: " + scene_id)
        seen.add(scene_id)
        description = scene.get("visual_description") or scene.get("visual") or ""
        if not isinstance(description, str):
            description = str(description)
        prompt = (
            "Create one production-ready image for this exact scene.\n"
            "Project: " + str(script.get("title", "")) + "\n"
            "Scene ID: " + scene_id + "\n"
            "Visual direction: " + description.strip() + "\n"
            "Character bibles (preserve identity, clothing, proportions and style):\n"
            + bible_text + "\n"
            "Do not add text, logos, characters, props or story events not specified. "
            "Maintain continuity with the supplied character bibles. "
            "Return the image file at the exact requested ZIP path. "
            "If the image cannot be created, report the scene as missing; do not substitute."
        )
        result.append({
            "scene_id": scene_id,
            "visual_description": description.strip(),
            "prompt": prompt,
            "required_zip_prefix": "projects/{project_id}/media/scenes/" + scene_id + "/assets/",
        })
    return result


def build_external_media_request(production: dict) -> dict:
    """Create a portable external-generation request from an approved production."""
    if not isinstance(production, dict):
        raise MediaGatewayError("production input must be an object")
    if production.get("script_approved") is not True:
        raise MediaGatewayError("script must be explicitly approved before media request creation")
    project_id = safe_slug(production.get("project_id", ""), "project_id")
    script = production.get("script")
    if not isinstance(script, dict):
        raise MediaGatewayError("approved script object is required")
    character_bibles = production.get("character_bibles")
    scenes = _scene_prompts(script, character_bibles)
    return {
        "schema_version": 1,
        "project_id": project_id,
        "project_title": str(script.get("title", "")),
        "delivery_root": "projects/" + project_id + "/media/scenes/",
        "required_files": [
            {
                "scene_id": scene["scene_id"],
                "zip_prefix": scene["required_zip_prefix"].format(project_id=project_id),
                "prompt": scene["prompt"],
                "visual_description": scene["visual_description"],
            }
            for scene in scenes
        ],
        "zip_contract": {
            "manifest_file": "media-manifest.json",
            "required_manifest_fields": [
                "schema_version", "project_id", "assets"
            ],
            "asset_fields": [
                "scene_id", "file", "media_type", "sha256", "prompt",
                "provider", "model", "license", "attribution"
            ],
            "allowed_formats": sorted(ALLOWED_SUFFIXES),
            "max_asset_bytes": MAX_ASSET_BYTES,
            "no_extra_files": True,
        },
        "human_review_required": True,
        "notice": (
            "This request pack does not connect to the internet or an image provider. "
            "The external provider must return a ZIP following the exact paths and manifest contract."
        ),
    }


def create_request_zip(production: dict, output_zip: str | Path) -> dict:
    request = build_external_media_request(production)
    destination = Path(output_zip)
    destination.parent.mkdir(parents=True, exist_ok=True)
    readme = [
        "# External media generation request",
        "",
        "Generate each requested image and return a ZIP with the exact paths below.",
        "Do not rename project, scene, or asset folders. Do not include unrelated files.",
        "If a scene cannot be generated, leave it absent and record it in missing_scenes.",
        "",
    ]
    for item in request["required_files"]:
        readme.extend([
            "## Scene " + item["scene_id"],
            "",
            "ZIP path prefix: `" + item["zip_prefix"] + "`",
            "",
            item["prompt"],
            "",
        ])
    template = {
        "schema_version": 1,
        "project_id": request["project_id"],
        "assets": [],
        "missing_scenes": [],
    }
    with zipfile.ZipFile(destination, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("request.json", json.dumps(request, ensure_ascii=False, indent=2))
        archive.writestr("PROMPTS.md", "\n".join(readme))
        archive.writestr("media-manifest.template.json", json.dumps(template, ensure_ascii=False, indent=2))
        for item in request["required_files"]:
            archive.writestr(item["zip_prefix"].format(project_id=request["project_id"]), "")
    return {"project_id": request["project_id"], "scene_count": len(request["required_files"]), "zip_path": str(destination)}


def _image_type(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return "image/png"
    if data.startswith(b"\xff\xd8\xff"):
        return "image/jpeg"
    if len(data) >= 12 and data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return "image/webp"
    return None


def _validate_archive_path(name: str) -> PurePosixPath:
    path = PurePosixPath(name)
    if path.is_absolute() or not path.parts or any(part in {"", ".", ".."} for part in path.parts):
        raise MediaGatewayError("archive contains an unsafe path")
    if "\\" in name or ":" in name:
        raise MediaGatewayError("archive contains a non-portable path")
    return path


def import_external_media_zip(
    archive_path: str | Path,
    repository_root: str | Path,
    expected_request: dict,
    expected_project_id: str | None = None,
) -> dict:
    """Validate all archive entries, then import into deterministic project folders."""
    if not isinstance(expected_request, dict) or expected_request.get("schema_version") != 1:
        raise MediaGatewayError("the original trusted request.json is required")
    archive_path = Path(archive_path)
    root = Path(repository_root).resolve()
    if not archive_path.is_file() or archive_path.stat().st_size > MAX_ARCHIVE_BYTES:
        raise MediaGatewayError("archive is missing or exceeds the size limit")

    try:
        archive = zipfile.ZipFile(archive_path)
    except (OSError, zipfile.BadZipFile):
        raise MediaGatewayError("input is not a valid ZIP archive") from None

    with archive:
        infos = archive.infolist()
        if len(infos) > MAX_FILES:
            raise MediaGatewayError("archive contains too many files")
        if sum(item.file_size for item in infos) > MAX_TOTAL_UNCOMPRESSED_BYTES:
            raise MediaGatewayError("archive expands beyond the total uncompressed size limit")
        names = [item.filename for item in infos]
        if len(names) != len(set(names)):
            raise MediaGatewayError("archive contains duplicate paths")
        for info in infos:
            path = _validate_archive_path(info.filename)
            if info.is_dir():
                continue
            if (info.external_attr >> 16) & 0o170000 == 0o120000:
                raise MediaGatewayError("symbolic links are not allowed")
            if info.file_size > MAX_ASSET_BYTES + 1024 * 1024:
                raise MediaGatewayError("archive entry exceeds size limit")

        if "media-manifest.json" not in names or "request.json" not in names:
            raise MediaGatewayError("request.json and media-manifest.json are required at ZIP root")
        try:
            request = json.loads(archive.read("request.json").decode("utf-8"))
            manifest = json.loads(archive.read("media-manifest.json").decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError, KeyError):
            raise MediaGatewayError("media manifest is invalid JSON") from None

        if not isinstance(manifest, dict) or manifest.get("schema_version") != 1:
            raise MediaGatewayError("unsupported media manifest schema")
        if not isinstance(request, dict) or request != expected_request:
            raise MediaGatewayError("returned ZIP request.json does not match the original request")
        project_id = safe_slug(manifest.get("project_id", ""), "project_id")
        if safe_slug(request.get("project_id", ""), "request project_id") != project_id:
            raise MediaGatewayError("request and manifest project_id do not match")
        required_files = request.get("required_files")
        if not isinstance(required_files, list) or not required_files:
            raise MediaGatewayError("request.json has no required_files")
        requested_scenes = {
            safe_slug(item.get("scene_id", ""), "requested scene_id")
            for item in required_files if isinstance(item, dict)
        }
        if not requested_scenes or len(requested_scenes) != len(required_files):
            raise MediaGatewayError("request.json contains invalid or duplicate scenes")
        missing_scenes = manifest.get("missing_scenes", [])
        if not isinstance(missing_scenes, list):
            raise MediaGatewayError("missing_scenes must be a list")
        missing_scenes = {safe_slug(item, "missing scene_id") for item in missing_scenes}
        if not missing_scenes.issubset(requested_scenes):
            raise MediaGatewayError("missing_scenes contains an unrequested scene")
        if expected_project_id and project_id != safe_slug(expected_project_id, "expected_project_id"):
            raise MediaGatewayError("ZIP project_id does not match the active project")
        assets = manifest.get("assets")
        if not isinstance(assets, list):
            raise MediaGatewayError("manifest assets must be a list")

        expected_paths, validated = set(), []
        for asset in assets:
            if not isinstance(asset, dict):
                raise MediaGatewayError("asset manifest entries must be objects")
            scene_id = safe_slug(asset.get("scene_id", ""), "scene_id")
            if scene_id not in requested_scenes or scene_id in missing_scenes:
                raise MediaGatewayError("asset scene_id is not an available requested scene")
            filename = asset.get("file")
            if not isinstance(filename, str) or Path(filename).name != filename:
                raise MediaGatewayError("asset filename must be a plain filename")
            suffix = Path(filename).suffix.lower()
            if suffix not in ALLOWED_SUFFIXES:
                raise MediaGatewayError("unsupported image file extension")
            zip_path = (
                "projects/" + project_id + "/media/scenes/" + scene_id
                + "/assets/" + filename
            )
            if zip_path in expected_paths:
                raise MediaGatewayError("duplicate asset destination")
            expected_paths.add(zip_path)
            if zip_path not in names:
                raise MediaGatewayError("manifest asset file is missing: " + zip_path)
            raw = archive.read(zip_path)
            if len(raw) > MAX_ASSET_BYTES:
                raise MediaGatewayError("asset exceeds size limit")
            media_type = _image_type(raw)
            expected_type = {
                ".png": "image/png",
                ".jpg": "image/jpeg",
                ".jpeg": "image/jpeg",
                ".webp": "image/webp",
            }[suffix]
            if media_type is None or media_type != asset.get("media_type") or media_type != expected_type:
                raise MediaGatewayError("image signature, extension, and declared media_type must match")
            digest = hashlib.sha256(raw).hexdigest()
            if asset.get("sha256") != digest:
                raise MediaGatewayError("SHA256 mismatch for " + filename)
            for field in ("prompt", "provider", "model", "license", "attribution"):
                if not isinstance(asset.get(field), str) or not asset[field].strip():
                    raise MediaGatewayError("asset manifest requires " + field)
            validated.append((zip_path, raw, {
                **asset,
                "scene_id": scene_id,
                "sha256": digest,
                "human_review_required": True,
                "review_status": "pending",
                "origin": "external_zip_import",
            }))

        imported_scenes = {item[2]["scene_id"] for item in validated}
        if imported_scenes | missing_scenes != requested_scenes:
            raise MediaGatewayError("each requested scene must have an asset or be listed in missing_scenes")
        allowed = {"media-manifest.json", "request.json"}
        allowed.update(expected_paths)
        extra_files = {name for name in names if not name.endswith("/")} - allowed
        if extra_files:
            raise MediaGatewayError("archive contains unlisted files: " + ", ".join(sorted(extra_files)[:5]))

        provenance_path = root / "projects" / project_id / "media" / "media-manifest.json"
        existing = []
        if provenance_path.exists():
            try:
                existing = json.loads(provenance_path.read_text(encoding="utf-8"))
            except (OSError, json.JSONDecodeError):
                raise MediaGatewayError("existing project media manifest is invalid") from None
            if not isinstance(existing, list):
                raise MediaGatewayError("existing project media manifest is invalid")
        if any((root / item[0]).exists() for item in validated):
            raise MediaGatewayError("one or more destination files already exist; refusing to overwrite")

        # Validation completes before any file is written.
        imported = []
        for zip_path, raw, record in validated:
            destination = (root / zip_path).resolve()
            if root not in destination.parents:
                raise MediaGatewayError("destination escapes repository root")
            destination.parent.mkdir(parents=True, exist_ok=True)
            destination.write_bytes(raw)
            imported.append({**record, "repository_path": zip_path, "bytes": len(raw)})

        provenance_path.parent.mkdir(parents=True, exist_ok=True)
        existing.extend(imported)
        provenance_path.write_text(json.dumps(existing, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    return {
        "project_id": project_id,
        "assets_imported": len(imported),
        "repository_paths": [item["repository_path"] for item in imported],
        "manifest_path": str(provenance_path.relative_to(root)),
        "review_required": True,
    }
