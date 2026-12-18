"""Run offline frame-difference and scene-change analysis on a video."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from video_motion_qc import analyze_video_motion, MediaToolError


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video_file")
    parser.add_argument("--out", default="video-motion-qc.json")
    parser.add_argument("--scene-threshold", type=float, default=10.0)
    args = parser.parse_args()
    try:
        report = analyze_video_motion(args.video_file, scene_threshold=args.scene_threshold)
    except (MediaToolError, FileNotFoundError) as exc:
        parser.error(str(exc))
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report.get("status"),
        "measurements": report.get("measurements", {}),
        "report": args.out,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
