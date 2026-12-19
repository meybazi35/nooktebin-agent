"""Fail-closed full-video QC gate.

Performs media integrity checks with ffprobe/ffmpeg and validates a separate,
human/vision-review evidence manifest. It never labels a video approved from
technical checks alone.
"""
from __future__ import annotations
import argparse, json, shutil, subprocess, sys
from pathlib import Path

CATEGORIES = {
    "story_direction": 15, "animation_acting_motion": 20,
    "character_design_continuity": 10, "cinematography_layout_staging": 10,
    "lighting_color": 10, "sound": 10, "editing": 10,
    "compositing_vfx": 5, "technical_export": 5, "brief_brand_constraints": 5,
}
REQUIRED_EVIDENCE = (
    "full_video_reviewed", "all_shots_and_transitions_reviewed",
    "critical_motion_frames_reviewed", "full_audio_track_reviewed",
    "knowledge_packs_checked",
)
REQUIRED_PACKS = {
    "animation_principles", "character_performance",
    "character_design_continuity", "story_visual_storytelling",
    "cinematography_camera_language", "layout_staging_composition",
    "lighting_color", "motion_mechanics_physics", "editing_rhythm",
    "sound_design_mixing", "compositing_vfx", "color_management_finishing",
    "typography_localization", "delivery_platform_specs", "brand_project_identity",
}

def _run(args):
    return subprocess.run(args, check=True, capture_output=True, text=True).stdout

def inspect_media(video: Path):
    if not video.is_file() or video.stat().st_size == 0:
        raise ValueError("Video file is missing or empty")
    ffprobe, ffmpeg = shutil.which("ffprobe"), shutil.which("ffmpeg")
    if not ffprobe or not ffmpeg:
        raise RuntimeError("ffmpeg and ffprobe are required")
    raw = _run([ffprobe, "-v", "error", "-show_streams", "-show_format", "-of", "json", str(video)])
    info = json.loads(raw)
    streams = info.get("streams", [])
    v = [s for s in streams if s.get("codec_type") == "video"]
    a = [s for s in streams if s.get("codec_type") == "audio"]
    if not v: raise ValueError("No video stream found")
    duration = float(info.get("format", {}).get("duration", 0))
    if duration <= 0: raise ValueError("Invalid or missing video duration")
    _run([ffmpeg, "-v", "error", "-i", str(video), "-f", "null", "-"])
    return {"file": video.name, "bytes": video.stat().st_size, "duration_seconds": duration,
            "video_streams": len(v), "audio_streams": len(a),
            "width": v[0].get("width"), "height": v[0].get("height"),
            "video_codec": v[0].get("codec_name"),
            "full_decode_passed": True, "audio_stream_present": bool(a)}

def evaluate(manifest, media):
    gaps, issues = [], []
    if not isinstance(manifest, dict):
        return "REVIEW_PENDING", ["review manifest missing or invalid"], []
    evidence = manifest.get("evidence")
    if not isinstance(evidence, dict):
        evidence = {}
        gaps.append("Evidence object is missing or invalid")
    for key in REQUIRED_EVIDENCE:
        if evidence.get(key) is not True:
            gaps.append("Missing evidence: " + key)

    packs = manifest.get("knowledge_packs_checked")
    if not isinstance(packs, list) or any(not isinstance(x, str) for x in packs):
        gaps.append("Knowledge-pack identifiers are missing or invalid")
    elif set(packs) != REQUIRED_PACKS or len(packs) != len(REQUIRED_PACKS):
        gaps.append("The exact set of 15 mandatory knowledge packs has not been confirmed")

    scores = manifest.get("category_scores")
    valid_scores = isinstance(scores, dict) and set(scores) == set(CATEGORIES)
    if not valid_scores:
        gaps.append("Category score set is incomplete or contains unexpected categories")
    else:
        for key, maximum in CATEGORIES.items():
            value = scores[key]
            if isinstance(value, bool) or not isinstance(value, (int, float)) or not 0 <= value <= maximum:
                gaps.append("Invalid score: " + key)
            elif value < maximum * .90:
                issues.append("Below 90% category minimum: " + key)
    total = sum(scores.values()) if valid_scores and all(
        not isinstance(x, bool) and isinstance(x, (int, float)) and 0 <= x <= CATEGORIES[k]
        for k, x in scores.items()) else 0
    if total < 95:
        issues.append("Total score below 95/100")

    for field in ("critical_issues", "unresolved_major_issues"):
        count = manifest.get(field)
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            gaps.append("Invalid or missing issue count: " + field)
        elif count != 0:
            issues.append(field.replace("_", " ") + " must equal zero")

    if not media.get("audio_stream_present") and manifest.get("audio_expected") is True:
        issues.append("Required audio stream is absent")
    reviewer = manifest.get("reviewer")
    if not isinstance(reviewer, str) or not reviewer.strip():
        gaps.append("Reviewer identity is missing or invalid")

    if gaps:
        return "REVIEW_PENDING", gaps, issues
    if issues:
        return "REVISION_REQUIRED", gaps, issues
    return "APPROVED_FOR_DELIVERY", [], []

def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("video", type=Path)
    parser.add_argument("--manifest", type=Path, help="Human/vision review evidence JSON")
    parser.add_argument("--report", type=Path, default=Path("video-qc-report.json"))
    args=parser.parse_args(argv)
    try:
        media=inspect_media(args.video)
        manifest=json.loads(args.manifest.read_text(encoding="utf-8")) if args.manifest and args.manifest.is_file() else None
        status,gaps,issues=evaluate(manifest,media)
        report={"status":status,"media":media,"score":sum(manifest["category_scores"].values()) if isinstance(manifest,dict) and isinstance(manifest.get("category_scores"),dict) and all(isinstance(x,(int,float)) and not isinstance(x,bool) for x in manifest["category_scores"].values()) else None,
                "gaps":gaps,"issues":issues,"policy":"Elite Studio QC v2.0"}
        args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps(report,ensure_ascii=False,indent=2))
        return 0 if status=="APPROVED_FOR_DELIVERY" else 2
    except (ValueError, RuntimeError, OSError, json.JSONDecodeError, subprocess.CalledProcessError) as exc:
        report={"status":"REVIEW_PENDING","fatal_error":str(exc)}
        args.report.write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        print(json.dumps(report,ensure_ascii=False,indent=2))
        return 2

if __name__=="__main__": sys.exit(main())
