"""Offline technical QC for audio/video files using ffprobe and ffmpeg.

This measures file/stream properties and obvious signal anomalies only. It does
not assess speech intelligibility, pronunciation, animation quality, or meaning.
"""
import json
import math
import shutil
import subprocess
from pathlib import Path


class MediaToolError(RuntimeError):
    pass


def _require_tools():
    missing = [name for name in ("ffprobe", "ffmpeg") if not shutil.which(name)]
    if missing:
        raise MediaToolError("Missing required executables: " + ", ".join(missing))


def _run(args):
    try:
        result = subprocess.run(args, check=True, capture_output=True, text=True)
    except subprocess.CalledProcessError as exc:
        raise MediaToolError((exc.stderr or str(exc)).strip()) from exc
    return result.stdout + "\n" + result.stderr


def probe_media(path):
    _require_tools()
    target = Path(path)
    if not target.is_file():
        raise FileNotFoundError(str(target))
    raw = _run([
        "ffprobe", "-v", "error", "-show_format", "-show_streams",
        "-of", "json", str(target),
    ])
    try:
        data = json.loads(raw)
    except json.JSONDecodeError as exc:
        raise MediaToolError("ffprobe returned invalid JSON") from exc
    streams = data.get("streams", [])
    fmt = data.get("format", {})
    return {
        "path_name": target.name,
        "duration_seconds": _number(fmt.get("duration")),
        "size_bytes": _integer(fmt.get("size")),
        "streams": streams,
    }


def _number(value):
    try:
        result = float(value)
        return result if math.isfinite(result) else None
    except (TypeError, ValueError):
        return None


def _integer(value):
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def _ratio(value):
    if not isinstance(value, str) or "/" not in value:
        return _number(value)
    left, right = value.split("/", 1)
    a, b = _number(left), _number(right)
    return a / b if a is not None and b not in (None, 0) else None


def analyze_audio(path):
    info = probe_media(path)
    streams = [s for s in info["streams"] if s.get("codec_type") == "audio"]
    if not streams:
        return {"status": "no_audio_stream", "technical_checks": [], "measurements": {}}
    stream = streams[0]
    duration = info["duration_seconds"]
    checks = []
    rate = _integer(stream.get("sample_rate"))
    channels = _integer(stream.get("channels"))
    if rate is not None:
        checks.append({"name": "sample_rate_present", "status": "pass" if rate >= 16000 else "issue"})
    if channels is not None:
        checks.append({"name": "channel_count_present", "status": "pass" if channels in (1, 2) else "uncertain"})
    peak = _run([
        "ffmpeg", "-hide_banner", "-i", str(path), "-vn",
        "-af", "astats=metadata=1:reset=0,silencedetect=noise=-45dB:d=0.5",
        "-f", "null", "-",
    ])
    peak_line = next((line for line in peak.splitlines() if "Peak level dB" in line), "")
    rms_line = next((line for line in peak.splitlines() if "RMS level dB" in line), "")
    def parse_db(line):
        try:
            return float(line.rsplit(":", 1)[1].strip().split()[0])
        except (ValueError, IndexError):
            return None
    peak_db, rms_db = parse_db(peak_line), parse_db(rms_line)
    silence_count = sum(1 for line in peak.splitlines() if "silence_start:" in line)
    if peak_db is not None:
        checks.append({"name": "peak_not_clipped", "status": "pass" if peak_db < -0.1 else "issue"})
    if rms_db is not None:
        checks.append({"name": "rms_level_measured", "status": "pass" if rms_db > -55 else "uncertain"})
    if silence_count:
        checks.append({"name": "silence_segments", "status": "uncertain"})
    return {
        "status": "analyzed",
        "media_type": "audio",
        "duration_seconds": duration,
        "technical_checks": checks,
        "measurements": {
            "codec": stream.get("codec_name"),
            "sample_rate_hz": rate,
            "channels": channels,
            "channel_layout": stream.get("channel_layout"),
            "peak_db": peak_db,
            "rms_db": rms_db,
            "silence_segment_count": silence_count,
        },
        "limitations": [
            "No speech recognition or intelligibility assessment.",
            "No Persian pronunciation or consonant-clarity assessment.",
            "Peak and RMS levels do not establish good mixing or perceived loudness.",
        ],
    }


def analyze_video(path):
    info = probe_media(path)
    streams = [s for s in info["streams"] if s.get("codec_type") == "video"]
    if not streams:
        return {"status": "no_video_stream", "technical_checks": [], "measurements": {}}
    stream = streams[0]
    duration = info["duration_seconds"]
    fps = _ratio(stream.get("avg_frame_rate"))
    width, height = _integer(stream.get("width")), _integer(stream.get("height"))
    checks = []
    if duration is not None:
        checks.append({"name": "duration_present", "status": "pass" if duration > 0 else "issue"})
    if fps is not None:
        checks.append({"name": "frame_rate", "status": "pass" if fps >= 23 else "uncertain"})
    if width and height:
        checks.append({"name": "resolution_present", "status": "pass"})
    filters = _run([
        "ffmpeg", "-hide_banner", "-i", str(path), "-vf",
        "blackdetect=d=0.25:pix_th=0.10,freezedetect=n=-50dB:d=1.5",
        "-an", "-f", "null", "-",
    ])
    black_count = sum(1 for line in filters.splitlines() if "black_start:" in line)
    freeze_count = sum(1 for line in filters.splitlines() if "freeze_start:" in line)
    if duration and black_count:
        checks.append({"name": "black_segments", "status": "uncertain"})
    if duration and freeze_count:
        checks.append({"name": "freeze_segments", "status": "uncertain"})
    if duration and not black_count and not freeze_count:
        checks.append({"name": "no_obvious_black_or_freeze_segments", "status": "pass"})
    return {
        "status": "analyzed",
        "media_type": "video",
        "duration_seconds": duration,
        "technical_checks": checks,
        "measurements": {
            "codec": stream.get("codec_name"),
            "width": width,
            "height": height,
            "fps": round(fps, 3) if fps is not None else None,
            "pixel_format": stream.get("pix_fmt"),
            "black_segment_count": black_count,
            "freeze_segment_count": freeze_count,
        },
        "limitations": [
            "Black/freeze detection can flag intentional artistic holds or fades.",
            "No frame-by-frame character continuity or motion quality assessment.",
            "No camera-language or story-semantic assessment.",
        ],
    }


def analyze_media(path):
    info = probe_media(path)
    kinds = {s.get("codec_type") for s in info["streams"]}
    result = {"file": info["path_name"], "duration_seconds": info["duration_seconds"], "size_bytes": info["size_bytes"]}
    if "video" in kinds:
        result["video"] = analyze_video(path)
    if "audio" in kinds:
        result["audio"] = analyze_audio(path)
    if not kinds:
        result["status"] = "no_media_streams"
    return result
