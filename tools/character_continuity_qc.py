"""Deterministic QC for externally supplied per-frame character tracks."""
import math


def _valid_box(box):
    if not isinstance(box, dict):
        return False
    try:
        x, y, w, h = (float(box[k]) for k in ("x", "y", "w", "h"))
    except (KeyError, TypeError, ValueError):
        return False
    return all(math.isfinite(v) for v in (x, y, w, h)) and w > 0 and h > 0 and x >= 0 and y >= 0 and x + w <= 1 and y + h <= 1


def analyze_character_track(observations, max_center_jump=0.18, max_scale_ratio=1.8, min_appearance_similarity=0.55):
    """Review {frame, bbox, appearance_similarity?}; coordinates are normalized."""
    if not isinstance(observations, list):
        raise ValueError("observations must be a list")
    if max_center_jump <= 0 or max_scale_ratio <= 1:
        raise ValueError("invalid thresholds")
    rows = []
    for item in observations:
        if not isinstance(item, dict) or not _valid_box(item.get("bbox")):
            continue
        b = item["bbox"]
        rows.append({"frame": int(item["frame"]), "x": float(b["x"]), "y": float(b["y"]),
                     "w": float(b["w"]), "h": float(b["h"]),
                     "similarity": item.get("appearance_similarity")})
    rows.sort(key=lambda r: r["frame"])
    if len(rows) < 2:
        return {"status": "insufficient_observations", "observations_used": len(rows),
                "measurements": {}, "findings": [{"code": "track_too_short", "severity": "uncertain"}],
                "limitations": ["At least two valid observations are required."]}
    findings, jumps, scales, aspects = [], [], [], []
    for prev, cur in zip(rows, rows[1:]):
        if cur["frame"] <= prev["frame"]:
            findings.append({"code": "duplicate_or_reversed_frame", "severity": "issue"})
            continue
        pc = (prev["x"] + prev["w"] / 2, prev["y"] + prev["h"] / 2)
        cc = (cur["x"] + cur["w"] / 2, cur["y"] + cur["h"] / 2)
        jump = math.hypot(cc[0] - pc[0], cc[1] - pc[1])
        area_a, area_b = prev["w"] * prev["h"], cur["w"] * cur["h"]
        scale = max(area_a, area_b) / min(area_a, area_b)
        aspect_a, aspect_b = prev["w"] / prev["h"], cur["w"] / cur["h"]
        aspect = max(aspect_a, aspect_b) / min(aspect_a, aspect_b)
        jumps.append(jump); scales.append(scale); aspects.append(aspect)
        if jump > max_center_jump:
            findings.append({"code": "large_center_displacement", "severity": "review",
                             "from_frame": prev["frame"], "to_frame": cur["frame"], "value": round(jump, 5)})
        if scale > max_scale_ratio:
            findings.append({"code": "large_scale_change", "severity": "review",
                             "from_frame": prev["frame"], "to_frame": cur["frame"], "value": round(scale, 5)})
        if aspect > max_scale_ratio:
            findings.append({"code": "aspect_ratio_change", "severity": "review",
                             "from_frame": prev["frame"], "to_frame": cur["frame"], "value": round(aspect, 5)})
        similarity = cur["similarity"]
        if similarity is not None:
            similarity = float(similarity)
            if not 0 <= similarity <= 1:
                raise ValueError("appearance_similarity must be between 0 and 1")
            if similarity < min_appearance_similarity:
                findings.append({"code": "low_external_identity_similarity", "severity": "review",
                                 "frame": cur["frame"], "value": round(similarity, 5)})
    return {
        "status": "review" if findings else "metrics_within_thresholds",
        "observations_used": len(rows),
        "measurements": {
            "transitions_checked": len(jumps),
            "max_center_displacement": round(max(jumps), 5) if jumps else None,
            "max_area_scale_ratio": round(max(scales), 5) if scales else None,
            "max_aspect_ratio_change": round(max(aspects), 5) if aspects else None,
        },
        "findings": findings,
        "thresholds": {"max_center_jump_normalized": max_center_jump,
                       "max_area_scale_ratio": max_scale_ratio,
                       "min_external_appearance_similarity": min_appearance_similarity},
        "limitations": [
            "Bounding boxes must come from an external tracker or human annotation; this module does not detect characters.",
            "Appearance similarity is accepted only as an external score; no visual embedding is computed.",
            "Large changes may be intentional camera moves, perspective changes, occlusion, or character acting.",
            "Passing thresholds does not prove identity continuity or visual quality; human review is required.",
        ],
    }
