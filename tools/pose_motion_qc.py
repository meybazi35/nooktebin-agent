"""Offline QC for externally supplied 2D pose landmarks.

This module evaluates pose tracks; it does not run pose estimation on raw video.
Coordinates must be normalized to [0, 1].
"""
import math


def _clean_pose(pose):
    if not isinstance(pose, dict):
        return {}
    cleaned = {}
    for name, point in pose.items():
        if not isinstance(point, dict):
            continue
        try:
            x, y = float(point["x"]), float(point["y"])
            confidence = float(point.get("confidence", 1.0))
        except (KeyError, TypeError, ValueError):
            continue
        if all(math.isfinite(v) for v in (x, y, confidence)) and 0 <= x <= 1 and 0 <= y <= 1 and 0 <= confidence <= 1:
            cleaned[str(name)] = (x, y, confidence)
    return cleaned


def analyze_pose_sequence(observations, min_confidence=0.35,
                          max_joint_speed=1.5, max_joint_acceleration=8.0,
                          max_missing_ratio=0.35):
    """Analyze [{frame:int, keypoints:{joint:{x,y,confidence?}}}, ...]."""
    if not isinstance(observations, list):
        raise ValueError("observations must be a list")
    if not 0 <= min_confidence <= 1 or not 0 <= max_missing_ratio <= 1:
        raise ValueError("confidence and missing-ratio thresholds must be in [0, 1]")
    if max_joint_speed <= 0 or max_joint_acceleration <= 0:
        raise ValueError("motion thresholds must be positive")
    rows = []
    for item in observations:
        if not isinstance(item, dict):
            continue
        try:
            frame = int(item["frame"])
        except (KeyError, TypeError, ValueError):
            continue
        pose = _clean_pose(item.get("keypoints"))
        rows.append({"frame": frame, "pose": pose})
    rows.sort(key=lambda r: r["frame"])
    if len(rows) < 2:
        return {"status": "insufficient_observations", "frames_used": len(rows),
                "measurements": {}, "findings": [{"code": "pose_track_too_short", "severity": "uncertain"}],
                "limitations": ["At least two valid pose observations are required."]}

    findings, speeds, accelerations = [], [], []
    observed = possible = 0
    previous_velocity = {}
    for index, row in enumerate(rows):
        pose = {name: p for name, p in row["pose"].items() if p[2] >= min_confidence}
        possible += len(set(row["pose"]) | (set(rows[index - 1]["pose"]) if index else set()))
        observed += len(pose)
        if index == 0:
            continue
        prev = rows[index - 1]
        delta_frames = row["frame"] - prev["frame"]
        if delta_frames <= 0:
            findings.append({"code": "duplicate_or_reversed_frame", "severity": "issue", "frame": row["frame"]})
            previous_velocity = {}
            continue
        common = set(prev["pose"]) & set(row["pose"])
        current_velocity = {}
        for joint in common:
            a, b = prev["pose"][joint], row["pose"][joint]
            if a[2] < min_confidence or b[2] < min_confidence:
                continue
            vx, vy = (b[0] - a[0]) / delta_frames, (b[1] - a[1]) / delta_frames
            speed = math.hypot(vx, vy)
            speeds.append(speed)
            current_velocity[joint] = (vx, vy)
            if speed > max_joint_speed:
                findings.append({"code": "high_joint_displacement_rate", "severity": "review",
                                 "joint": joint, "frame": row["frame"], "value": round(speed, 5)})
            if joint in previous_velocity:
                pv = previous_velocity[joint]
                acceleration = math.hypot(vx - pv[0], vy - pv[1]) / delta_frames
                accelerations.append(acceleration)
                if acceleration > max_joint_acceleration:
                    findings.append({"code": "high_joint_acceleration", "severity": "review",
                                     "joint": joint, "frame": row["frame"], "value": round(acceleration, 5)})
        previous_velocity = current_velocity

    low_conf = sum(1 for row in rows for p in row["pose"].values() if p[2] < min_confidence)
    all_points = sum(len(row["pose"]) for row in rows)
    low_conf_ratio = low_conf / all_points if all_points else 1.0
    if low_conf_ratio > max_missing_ratio:
        findings.append({"code": "low_pose_confidence_ratio", "severity": "review",
                         "value": round(low_conf_ratio, 5)})
    return {
        "status": "review" if findings else "metrics_within_thresholds",
        "frames_used": len(rows),
        "measurements": {
            "joint_samples": all_points,
            "low_confidence_ratio": round(low_conf_ratio, 5),
            "transitions_checked": max(0, len(rows) - 1),
            "max_joint_speed_normalized_per_frame": round(max(speeds), 5) if speeds else None,
            "max_joint_acceleration_normalized_per_frame2": round(max(accelerations), 5) if accelerations else None,
        },
        "findings": findings,
        "thresholds": {"min_confidence": min_confidence, "max_joint_speed": max_joint_speed,
                       "max_joint_acceleration": max_joint_acceleration,
                       "max_missing_ratio": max_missing_ratio},
        "limitations": [
            "Keypoints must be supplied by an external pose estimator or human annotation; no video pixels are analyzed.",
            "Fast or large movements can be intentional animation, camera motion, or perspective changes.",
            "2D landmarks cannot fully represent depth, occlusion, anatomy, or artistic style.",
            "Passing thresholds does not prove correct body mechanics or animation quality; human review is required.",
        ],
    }
