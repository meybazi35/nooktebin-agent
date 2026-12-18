"""Offline frame-difference and scene-change metrics for video drafts.

These are technical motion signals, not semantic judgments about animation quality.
Requires ffmpeg and ffprobe. No network or model calls are made.
"""
import json
import math
import re
import shutil
import statistics
import subprocess
from pathlib import Path

from media_technical_qc import MediaToolError, probe_media


def _run(args):
    try:
        result = subprocess.run(args, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        raise MediaToolError((exc.stderr or str(exc)).strip()) from exc
    return result.stdout + "\n" + result.stderr


def _require_ffmpeg():
    missing = [name for name in ("ffmpeg",) if not shutil.which(name)]
    if missing:
        raise MediaToolError("Missing required executable: " + ", ".join(missing))


def _percentile(values, p):
    if not values:
        return None
    ordered = sorted(values)
    index = (len(ordered) - 1) * p
    low = int(math.floor(index))
    high = int(math.ceil(index))
    if low == high:
        return ordered[low]
    return ordered[low] * (high - index) + ordered[high] * (index - low)


def parse_frame_metrics(output):
    differences, scene_scores = [], []
    for line in output.splitlines():
        match = re.search(r"lavfi\.signalstats\.YDIF=([-+0-9.eE]+)", line)
        if match:
            try:
                value = float(match.group(1))
                if math.isfinite(value):
                    differences.append(value)
            except ValueError:
                pass
        match = re.search(r"lavfi\.scd\.score=([-+0-9.eE]+)", line)
        if match:
            try:
                value = float(match.group(1))
                if math.isfinite(value):
                    scene_scores.append(value)
            except ValueError:
                pass
    return differences, scene_scores


def analyze_video_motion(path, scene_threshold=10.0):
    _require_ffmpeg()
    info = probe_media(path)
    if not any(s.get("codec_type") == "video" for s in info["streams"]):
        return {"status": "no_video_stream", "measurements": {}, "limitations": []}
    output = _run([
        "ffmpeg", "-hide_banner", "-i", str(path),
        "-vf", "signalstats,scdet,metadata=print:file=-",
        "-an", "-f", "null", "-",
    ])
    differences, scores = parse_frame_metrics(output)
    if not differences:
        return {
            "status": "metrics_unavailable",
            "measurements": {"frame_difference_samples": 0},
            "limitations": ["FFmpeg did not expose frame-difference metadata for this file."],
        }
    mean = statistics.fmean(differences)
    median = statistics.median(differences)
    p95 = _percentile(differences, 0.95)
    abrupt = sum(1 for score in scores if score >= scene_threshold)
    return {
        "status": "analyzed",
        "media_type": "video_motion",
        "duration_seconds": info["duration_seconds"],
        "measurements": {
            "frame_difference_samples": len(differences),
            "mean_luma_difference": round(mean, 5),
            "median_luma_difference": round(median, 5),
            "p95_luma_difference": round(p95, 5),
            "max_luma_difference": round(max(differences), 5),
            "scene_score_samples": len(scores),
            "candidate_scene_changes": abrupt,
            "scene_change_threshold": scene_threshold,
        },
        "interpretation": {
            "frame_difference": "Measures pixel-luminance change between adjacent frames; both intended motion and unwanted jitter can increase it.",
            "scene_changes": "Candidate cuts only; fast edits, flashes, and transitions may also trigger them.",
        },
        "limitations": [
            "Does not identify characters or track their identity, shape, clothing, or position.",
            "Does not distinguish intentional motion from jitter or animation defects.",
            "Does not assess arcs, weight, timing, acting, camera intent, or story continuity.",
            "Does not measure lip-sync or audio/video synchronization.",
            "Metrics depend on resolution, frame rate, compression, and scene content; compare like-for-like clips.",
        ],
    }
