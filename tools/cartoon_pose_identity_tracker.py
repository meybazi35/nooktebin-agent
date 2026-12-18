"""Greedy temporal association for frame-sampled cartoon detections.

This is a geometry-only baseline. It does not use appearance embeddings or guarantee
identity through occlusion, scene cuts, or close crossings.
"""
from copy import deepcopy
import math

def _iou(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    x1, y1 = max(ax, bx), max(ay, by)
    x2, y2 = min(ax + aw, bx + bw), min(ay + ah, by + bh)
    inter = max(0.0, x2 - x1) * max(0.0, y2 - y1)
    union = aw * ah + bw * bh - inter
    return inter / union if union > 0 else 0.0

def _center_distance(a, b):
    ac = (a[0] + a[2] / 2, a[1] + a[3] / 2)
    bc = (b[0] + b[2] / 2, b[1] + b[3] / 2)
    return math.hypot(ac[0] - bc[0], ac[1] - bc[1])

def assign_track_ids(frames, max_missed_frames=2, max_center_distance=.20, min_iou=.02):
    """Return copied frames with stable character_id values and a tracking summary."""
    if max_missed_frames < 0 or max_center_distance <= 0 or not 0 <= min_iou <= 1:
        raise ValueError("invalid tracking thresholds")
    ordered = sorted(enumerate(frames), key=lambda item: (item[1].get("source_video", ""), item[1].get("frame_index", 0)))
    output = [None] * len(frames)
    active = {}
    next_id = 1
    track_stats = {}
    current_video = None
    position = -1
    for original_index, source_frame in ordered:
        frame = deepcopy(source_frame)
        video = frame.get("source_video", "")
        if video != current_video:
            active = {}
            current_video = video
            position = -1
        position += 1
        detections = frame.get("characters", [])
        candidates = []
        for track_id, track in active.items():
            gap = position - track["last_position"]
            if gap > max_missed_frames + 1:
                continue
            for detection_index, detection in enumerate(detections):
                box = detection.get("bbox")
                if not isinstance(box, list) or len(box) != 4:
                    continue
                overlap = _iou(track["bbox"], box)
                distance = _center_distance(track["bbox"], box)
                if overlap < min_iou and distance > max_center_distance:
                    continue
                cost = .65 * (1.0 - overlap) + .35 * min(1.0, distance / max_center_distance)
                candidates.append((cost, track_id, detection_index))
        used_tracks, used_detections = set(), set()
        assignments = {}
        for _, track_id, detection_index in sorted(candidates):
            if track_id in used_tracks or detection_index in used_detections:
                continue
            used_tracks.add(track_id)
            used_detections.add(detection_index)
            assignments[detection_index] = track_id
        for detection_index, detection in enumerate(detections):
            track_id = assignments.get(detection_index)
            if track_id is None:
                track_id = f"track-{next_id:04d}"
                next_id += 1
                active[track_id] = {}
                track_stats[track_id] = {"track_id": track_id, "detections": 0,
                                         "source_video": video, "first_frame_index": frame.get("frame_index"),
                                         "last_frame_index": frame.get("frame_index")}
            previous_id = detection.get("character_id")
            detection["detection_id"] = previous_id
            detection["character_id"] = track_id
            active[track_id] = {"bbox": detection["bbox"], "last_position": position}
            stats = track_stats[track_id]
            stats["detections"] += 1
            stats["last_frame_index"] = frame.get("frame_index")
        active = {tid: state for tid, state in active.items()
                  if position - state.get("last_position", position) <= max_missed_frames + 1}
        output[original_index] = frame
    return output, {
        "method": "greedy_iou_and_center_distance",
        "tracks": list(track_stats.values()),
        "track_count": len(track_stats),
        "max_missed_frames": max_missed_frames,
        "max_center_distance": max_center_distance,
        "min_iou": min_iou,
        "limitations": [
            "No appearance embeddings or learned re-identification.",
            "Identity may switch during crossings, long occlusions, or scene cuts.",
            "Track IDs are only meaningful within each source video."
        ]
    }
