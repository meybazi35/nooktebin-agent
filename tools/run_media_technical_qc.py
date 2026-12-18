"""Run offline technical QC on an audio/video file."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from media_technical_qc import analyze_media, MediaToolError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media_file")
    parser.add_argument("--out", default="media-technical-qc.json")
    args = parser.parse_args()
    try:
        report = analyze_media(args.media_file)
    except (MediaToolError, FileNotFoundError) as exc:
        parser.error(str(exc))
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "file": report.get("file"),
        "duration_seconds": report.get("duration_seconds"),
        "audio": report.get("audio", {}).get("status"),
        "video": report.get("video", {}).get("status"),
        "report": args.out,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
