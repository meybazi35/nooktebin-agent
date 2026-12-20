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


def build_package(query: str, output_dir: Path, limit: int = 5) -> dict:
    output_dir.mkdir(parents=True, exist_ok=True)
    candidates = search_commons(query, limit=limit)
    downloaded = []
    failures = []
    assets_dir = output_dir / "assets"
    for candidate in candidates:
        try:
            downloaded.append(download_candidate(candidate, assets_dir))
        except MediaAcquisitionError as exc:
            failures.append({
                "title": candidate.get("title", ""),
                "reason": str(exc),
            })

    summary = {
        "query": query,
        "provider": "Wikimedia Commons public API",
        "candidates_found": len(candidates),
        "assets_downloaded": len(downloaded),
        "failures": failures,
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
    parser.add_argument("--query", required=True, help="Media search phrase")
    parser.add_argument("--output", default="media-output", help="Output directory")
    parser.add_argument("--limit", type=int, default=5, choices=range(1, 11))
    args = parser.parse_args()
    try:
        summary = build_package(args.query, Path(args.output), args.limit)
    except (MediaAcquisitionError, OSError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}, ensure_ascii=False))
        return 2
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Package: {Path(args.output) / 'media-package.zip'}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
