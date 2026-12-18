"""Deterministic animation-motion signal analysis over 2D pose tracks.

The module reports review prompts, not semantic animation-quality judgments.
"""
import math


def _point(value):
    if not isinstance(value, dict):
        return None
    try:
        x, y = float(value["x"]), float(value["y"])
        confidence = float(value.get("confidence", 1.0))
    except (KeyError, TypeError, ValueError):
        return None
    if not all(math.isfinite(v) for v in (x, y, confidence)):
        return None
    if not (0 <= x <= 1 and 0 <= y <= 1 and 0 <= confidence <= 1):
        return None
    return (x, y, confidence)


def analyze_animation_signals(observations, min_confidence=0.35,
                              minimum_motion=0.008):
    """Return per-joint timing/path signals and human-review prompts.

    Input format matches pose_motion_qc: [{frame, keypoints:{joint:{x,y,confidence}}}].
    """
    if not isinstance(observations, list):
        raise ValueError("observations must be a list")
    if not 0 <= min_confidence <= 1 or minimum_motion < 0:
        raise ValueError("invalid confidence or minimum_motion threshold")

    ordered = []
    for item in observations:
        if not isinstance(item, dict):
            continue
        try:
            frame = int(item["frame"])
        except (KeyError, TypeError, ValueError):
            continue
        pose = {}
        for name, value in (item.get("keypoints") or {}).items():
            point = _point(value)
            if point and point[2] >= min_confidence:
                pose[str(name)] = point[:2]
        ordered.append((frame, pose))
    ordered.sort(key=lambda item: item[0])

    joint_names = sorted({name for _, pose in ordered for name in pose})
    joint_reports = {}
    review_prompts = []
    for joint in joint_names:
        track = [(frame, pose[joint]) for frame, pose in ordered if joint in pose]
        if len(track) < 3:
            continue
        vectors, speeds = [], []
        path_length = 0.0
        for (frame_a, a), (frame_b, b) in zip(track, track[1:]):
            gap = frame_b - frame_a
            if gap <= 0:
                continue
            dx, dy = b[0] - a[0], b[1] - a[1]
            distance = math.hypot(dx, dy)
            path_length += distance
            vectors.append({"from": frame_a, "to": frame_b, "dx": dx, "dy": dy,
                            "distance": distance, "speed": distance / gap})
            speeds.append(distance / gap)
        if len(vectors) < 2:
            continue
        start, end = track[0][1], track[-1][1]
        net_dx, net_dy = end[0] - start[0], end[1] - start[1]
        net_distance = math.hypot(net_dx, net_dy)
        arc_ratio = path_length / net_distance if net_distance > 1e-8 else None
        peak_index = max(range(len(speeds)), key=lambda i: speeds[i])
        peak_speed = speeds[peak_index]
        first = vectors[0]
        first_dot = first["dx"] * net_dx + first["dy"] * net_dy
        first_mag = math.hypot(first["dx"], first["dy"])
        possible_anticipation = (
            net_distance >= minimum_motion and first_mag >= minimum_motion
            and first_dot < -0.5 * first_mag * net_distance
        )
        post_speeds = speeds[peak_index + 1:]
        post_distance = sum(v["distance"] for v in vectors[peak_index + 1:])
        end_speed = speeds[-1]
        possible_follow_through = (
            len(post_speeds) >= 2 and peak_speed > 0
            and post_distance >= minimum_motion
            and end_speed <= peak_speed * 0.65
        )
        possible_settle = peak_speed > 0 and end_speed <= peak_speed * 0.25
        curved_path = arc_ratio is not None and arc_ratio >= 1.18
        sorted_speeds = sorted(speeds)
        median_speed = sorted_speeds[len(sorted_speeds) // 2]
        abrupt_peak = peak_speed >= max(minimum_motion, median_speed * 2.8)

        metrics = {
            "observations": len(track),
            "start_frame": track[0][0],
            "end_frame": track[-1][0],
            "path_length_normalized": round(path_length, 6),
            "net_displacement_normalized": round(net_distance, 6),
            "path_to_displacement_ratio": round(arc_ratio, 4) if arc_ratio is not None else None,
            "peak_speed_normalized_per_frame": round(peak_speed, 6),
            "peak_speed_transition": peak_index,
            "end_speed_normalized_per_frame": round(end_speed, 6),
            "possible_anticipation": bool(possible_anticipation),
            "possible_follow_through": bool(possible_follow_through),
            "possible_settle": bool(possible_settle),
            "curved_path_signal": bool(curved_path),
            "abrupt_peak_signal": bool(abrupt_peak),
        }
        joint_reports[joint] = metrics
        if possible_anticipation:
            review_prompts.append({"code": "possible_anticipation", "joint": joint,
                                   "frame": vectors[0]["from"],
                                   "note": "Initial movement opposes the overall displacement; verify it is intentional preparation, not tracking noise."})
        if possible_follow_through:
            review_prompts.append({"code": "possible_follow_through", "joint": joint,
                                   "frame": vectors[peak_index]["to"],
                                   "note": "Movement continues after the peak and slows toward the end; review overlap and settling."})
        if curved_path:
            review_prompts.append({"code": "curved_path_signal", "joint": joint,
                                   "note": "The sampled path is longer than its direct displacement; inspect whether the arc is intentional and readable."})
        if abrupt_peak:
            review_prompts.append({"code": "abrupt_peak_signal", "joint": joint,
                                   "frame": vectors[peak_index]["to"],
                                   "note": "A sharp speed peak is present; review timing, spacing, and whether the accent is motivated."})

    return {
        "status": "signals_available" if joint_reports else "insufficient_track_data",
        "analysis_type": "deterministic_2d_motion_signals",
        "joints_analyzed": len(joint_reports),
        "joint_metrics": joint_reports,
        "review_prompts": review_prompts,
        "principles_considered": ["anticipation", "follow_through", "arcs", "timing_spacing", "settle"],
        "not_measured": ["true 3D weight transfer", "center of mass", "contact forces",
                         "character intent", "facial acting", "secondary motion unless tracked",
                         "artistic quality and story appropriateness"],
        "human_review_required": True,
        "limitations": [
            "These are geometric proxies from 2D landmarks, not semantic recognition of animation principles.",
            "Camera movement, perspective, occlusion, detector jitter, and missed frames can create false signals.",
            "A missing signal does not mean the animation principle is absent.",
            "Human pose models may not track stylized cartoons or sticker characters reliably.",
        ],
    }
