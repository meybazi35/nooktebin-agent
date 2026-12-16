"""Runtime skill and artifact gates for Noktebin video rendering."""
from __future__ import annotations
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

from skill_registry import load_task_skills

ROOT = Path(__file__).resolve().parents[1]

def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as stream:
        for chunk in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()

def preflight(props_path: Path, output_path: Path) -> dict:
    records, _instructions = load_task_skills("video-render")
    props = json.loads(props_path.read_text(encoding="utf-8"))
    problems = []
    if not isinstance(props.get("narrationText"), str) or not props["narrationText"].strip():
        problems.append("missing_narration_text")
    scenes = props.get("scenes")
    if not isinstance(scenes, list) or not scenes:
        problems.append("missing_directed_scenes")
    if not isinstance(props.get("productionQc"), list) or not props["productionQc"]:
        problems.append("missing_production_qc_checklist")
    duration = props.get("durationSeconds")
    if not isinstance(duration, (int, float)) or not 10 <= duration <= 180:
        problems.append("invalid_target_duration")
    report = {
        "phase": "preflight",
        "task_profile": "video-render",
        "skills": records,
        "props_path": str(props_path),
        "target_duration_seconds": duration,
        "scene_count": len(scenes) if isinstance(scenes, list) else 0,
        "checks": {
            "narration_present": "PASS" if "missing_narration_text" not in problems else "FAIL",
            "directed_scenes_present": "PASS" if "missing_directed_scenes" not in problems else "FAIL",
            "production_checklist_present": "PASS" if "missing_production_qc_checklist" not in problems else "FAIL",
        },
        "problems": problems,
        "status": "BLOCKED" if problems else "PREFLIGHT_PASS_HUMAN_REVIEW_REQUIRED",
        "publication_approved": False,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if problems:
        raise RuntimeError("Media preflight blocked: " + ", ".join(problems))
    return report

def postflight(video_path: Path, probe_path: Path, output_path: Path, frames_dir: Path) -> dict:
    records, _instructions = load_task_skills("video-render")
    if not video_path.is_file():
        raise FileNotFoundError(f"Rendered MP4 not found: {video_path}")
    probe = json.loads(probe_path.read_text(encoding="utf-8"))
    streams = probe.get("streams", [])
    video = next((s for s in streams if s.get("codec_type") == "video"), None)
    audio = next((s for s in streams if s.get("codec_type") == "audio"), None)
    duration = float(probe.get("format", {}).get("duration", 0))
    fps = video.get("r_frame_rate") if video else None
    checks = {
        "file_exists": "PASS",
        "video_stream": "PASS" if video else "FAIL",
        "audio_stream": "PASS" if audio else "FAIL",
        "duration_15s": "PASS" if abs(duration - 15.0) <= 1/30 else "FAIL",
        "vertical_1080x1920": "PASS" if video and (video.get("width"), video.get("height")) == (1080, 1920) else "FAIL",
        "frame_rate_30fps": "PASS" if video and fps == "30/1" else "FAIL",
    }
    frames_dir.mkdir(parents=True, exist_ok=True)
    contact_sheet = frames_dir / "review-contact-sheet.png"
    # Three time-spaced frames are a review aid, not an automated visual-quality verdict.
    cmd = [
        "ffmpeg", "-y", "-ss", "0.5", "-i", str(video_path),
        "-ss", "7", "-i", str(video_path), "-ss", "13.5", "-i", str(video_path),
        "-filter_complex", "[0:v]scale=360:-1[a];[1:v]scale=360:-1[b];[2:v]scale=360:-1[c];[a][b][c]hstack=inputs=3",
        "-frames:v", "1", str(contact_sheet),
    ]
    frame_result = subprocess.run(cmd, capture_output=True, text=True)
    checks["review_contact_sheet_created"] = "PASS" if frame_result.returncode == 0 and contact_sheet.is_file() else "FAIL"
    technical_failures = [name for name, value in checks.items() if value == "FAIL"]
    report = {
        "phase": "postflight",
        "task_profile": "video-render",
        "skills": records,
        "artifact": {
            "path": str(video_path),
            "size_bytes": video_path.stat().st_size,
            "sha256": sha256_file(video_path),
            "duration_seconds": duration,
            "width": video.get("width") if video else None,
            "height": video.get("height") if video else None,
            "frame_rate": fps,
            "audio_codec": audio.get("codec_name") if audio else None,
        },
        "checks": checks,
        "review_assets": [str(contact_sheet)] if contact_sheet.is_file() else [],
        "human_review": {
            "full_visual_review": "UNVERIFIED",
            "persian_pronunciation_and_intelligibility": "UNVERIFIED",
            "music_and_sfx_balance": "UNVERIFIED",
            "audio_video_sync": "UNVERIFIED",
            "publication_approval": False,
        },
        "technical_status": "FAIL" if technical_failures else "PASS",
        "overall_status": "BLOCKED" if technical_failures else "TECHNICAL_PASS_HUMAN_REVIEW_REQUIRED",
        "technical_failures": technical_failures,
        "publication_approved": False,
    }
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    if technical_failures:
        raise RuntimeError("Media postflight failed: " + ", ".join(technical_failures))
    return report

def main():
    parser = argparse.ArgumentParser()
    sub = parser.add_subparsers(dest="phase", required=True)
    pre = sub.add_parser("preflight")
    pre.add_argument("--props", type=Path, required=True)
    pre.add_argument("--output", type=Path, required=True)
    post = sub.add_parser("postflight")
    post.add_argument("--video", type=Path, required=True)
    post.add_argument("--probe", type=Path, required=True)
    post.add_argument("--output", type=Path, required=True)
    post.add_argument("--frames-dir", type=Path, required=True)
    args = parser.parse_args()
    if args.phase == "preflight":
        report = preflight(args.props, args.output)
    else:
        report = postflight(args.video, args.probe, args.output, args.frames_dir)
    print(json.dumps({"phase": args.phase, "status": report["status"] if "status" in report else report["overall_status"]}, ensure_ascii=False))

if __name__ == "__main__":
    main()
