#!/usr/bin/env python3
"""Phone-triggerable, zero-key Wikimedia Commons media intake."""
import argparse
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.media_acquisition import (  # noqa: E402
    MediaAcquisitionError,
    download_candidate,
    search_commons,
)
from core.scene_media_plan import (  # noqa: E402
    build_scene_media_tasks,
    scene_plan_from_approved_discovery_data,
)


def _collect_for_query(query: str, assets_dir: Path, limit: int) -> dict:
    candidates = search_commons(query, limit=limit)
    downloaded, failures = [], []
    for candidate in candidates:
        try:
            downloaded.append(download_candidate(candidate, assets_dir))
        except MediaAcquisitionError as exc:
            failures.append({"title": candidate.get("title", ""), "reason": str(exc)})
    return {
        "query": query,
        "candidates_found": len(candidates),
        "assets_downloaded": len(downloaded),
        "downloaded": downloaded,
        "failures": failures,
    }


def build_package(query: str, output_dir: Path, limit: int = 5, scene_plan=None) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    if not isinstance(limit, int) or limit < 1 or limit > 10:
        raise ValueError("limit must be between 1 and 10")

    scene_results = []
    if scene_plan is not None:
        tasks = build_scene_media_tasks(scene_plan, max_scenes=20)
        for task in tasks:
            result = _collect_for_query(
                task.query, output_dir / "scenes" / task.scene_id / "assets", limit
            )
            result.update({
                "scene_id": task.scene_id,
                "visual_purpose": task.visual_purpose,
                "must_verify": task.must_verify,
            })
            scene_results.append(result)
        total_candidates = sum(item["candidates_found"] for item in scene_results)
        total_downloaded = sum(item["assets_downloaded"] for item in scene_results)
        failures = [
            {"scene_id": item["scene_id"], **failure}
            for item in scene_results for failure in item["failures"]
        ]
        manifest_entries = [
            {"scene_id": item["scene_id"], **asset}
            for item in scene_results for asset in item["downloaded"]
        ]
        mode = "scene_plan"
    else:
        if not isinstance(query, str) or not query.strip():
            raise ValueError("query is required when scene_plan is not supplied")
        result = _collect_for_query(query.strip(), output_dir / "assets", limit)
        total_candidates = result["candidates_found"]
        total_downloaded = result["assets_downloaded"]
        failures = result["failures"]
        manifest_entries = result["downloaded"]
        scene_results = [result]
        mode = "single_query"

    summary = {
        "mode": mode,
        "query": query,
        "provider": "Wikimedia Commons public API",
        "scenes": scene_results if mode == "scene_plan" else [],
        "scene_count": len(scene_results) if mode == "scene_plan" else 0,
        "candidates_found": total_candidates,
        "assets_downloaded": total_downloaded,
        "failures": failures,
        "manifest": manifest_entries,
        "review_required": True,
        "note": (
            "Review each source page and license before publication. "
            "Search relevance and license labels do not prove the depicted subject."
        ),
    }
    (output_dir / "intake-summary.json").write_text(
        json.dumps(summary, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )
    package = output_dir / "media-package.zip"
    with zipfile.ZipFile(package, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in sorted(output_dir.rglob("*")):
            if path.is_file() and path != package:
                archive.write(path, path.relative_to(output_dir))
    return summary


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--query", help="Single media search phrase")
    parser.add_argument("--scene-plan", help="JSON file containing an array of scenes")
    parser.add_argument(
        "--approved-discovery",
        help="JSON file containing a complete, user-approved Discovery Brief",
    )
    parser.add_argument("--output", default="media-output", help="Output directory")
    parser.add_argument("--limit", type=int, default=5, choices=range(1, 11))
    args = parser.parse_args()

    selected = [bool(args.query), bool(args.scene_plan), bool(args.approved_discovery)]
    if sum(selected) != 1:
        parser.error("provide exactly one of --query, --scene-plan, or --approved-discovery")

    try:
        plan = None
        query = args.query or ""
        if args.scene_plan:
            plan = json.loads(Path(args.scene_plan).read_text(encoding="utf-8"))
        elif args.approved_discovery:
            brief_data = json.loads(
                Path(args.approved_discovery).read_text(encoding="utf-8")
            )
            plan = scene_plan_from_approved_discovery_data(brief_data)
        summary = build_package(query, Path(args.output), args.limit, scene_plan=plan)
    except (MediaAcquisitionError, OSError, ValueError, json.JSONDecodeError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 2

    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Package: {Path(args.output) / 'media-package.zip'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
