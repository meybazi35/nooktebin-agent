"""Validate and split manually annotated cartoon-pose datasets without video leakage."""
from __future__ import annotations
import argparse, json, math, random
from collections import Counter
from pathlib import Path

CANONICAL_LANDMARKS = (
    "head_center", "neck", "shoulder_left", "elbow_left", "wrist_left",
    "shoulder_right", "elbow_right", "wrist_right", "hip_center",
    "hip_left", "knee_left", "ankle_left", "hip_right", "knee_right", "ankle_right",
)

def _finite_unit(value):
    return isinstance(value, (int, float)) and math.isfinite(value) and 0.0 <= value <= 1.0

def validate_dataset(payload):
    errors, warnings = [], []
    if not isinstance(payload, dict) or not isinstance(payload.get("frames"), list):
        return {"valid": False, "errors": ["dataset must be an object with a frames array"], "warnings": [], "summary": {}}
    frames = payload["frames"]
    groups, seen, joint_counts = set(), set(), Counter()
    characters = 0
    for fi, frame in enumerate(frames):
        prefix = f"frames[{fi}]"
        if not isinstance(frame, dict):
            errors.append(f"{prefix} must be an object"); continue
        video = frame.get("source_video")
        if not isinstance(video, str) or not video.strip():
            errors.append(f"{prefix}.source_video is required"); continue
        groups.add(video)
        frame_index = frame.get("frame_index")
        if not isinstance(frame_index, int) or frame_index < 0:
            errors.append(f"{prefix}.frame_index must be a non-negative integer")
        image = frame.get("image")
        if image is not None and not isinstance(image, str):
            errors.append(f"{prefix}.image must be a path string")
        people = frame.get("characters")
        if not isinstance(people, list) or not people:
            warnings.append(f"{prefix} has no annotated characters"); continue
        local_ids = set()
        for ci, character in enumerate(people):
            characters += 1
            cp = f"{prefix}.characters[{ci}]"
            if not isinstance(character, dict):
                errors.append(f"{cp} must be an object"); continue
            cid = character.get("character_id")
            if not isinstance(cid, str) or not cid.strip():
                errors.append(f"{cp}.character_id is required")
            elif cid in local_ids:
                errors.append(f"{cp} duplicates character_id in the same frame")
            else: local_ids.add(cid)
            bbox = character.get("bbox")
            if not isinstance(bbox, list) or len(bbox) != 4 or not all(_finite_unit(v) for v in bbox):
                errors.append(f"{cp}.bbox must be normalized [x,y,width,height]")
            elif bbox[2] <= 0 or bbox[3] <= 0 or bbox[0] + bbox[2] > 1.000001 or bbox[1] + bbox[3] > 1.000001:
                errors.append(f"{cp}.bbox is outside image bounds or has zero area")
            landmarks = character.get("landmarks")
            if not isinstance(landmarks, dict) or not landmarks:
                errors.append(f"{cp}.landmarks must be a non-empty object"); continue
            unknown = sorted(set(landmarks) - set(CANONICAL_LANDMARKS))
            if unknown: errors.append(f"{cp} has unknown landmarks: {', '.join(unknown)}")
            for name, point in landmarks.items():
                if not isinstance(point, dict) or not _finite_unit(point.get("x")) or not _finite_unit(point.get("y")):
                    errors.append(f"{cp}.landmarks.{name} needs normalized x and y")
                    continue
                visibility = point.get("visibility", 1.0)
                if not _finite_unit(visibility):
                    errors.append(f"{cp}.landmarks.{name}.visibility must be between 0 and 1")
                    continue
                joint_counts[name] += 1
    if not frames: errors.append("dataset contains no frames")
    if len(groups) < 3: warnings.append("at least 3 distinct source videos are recommended for train/validation/test splits")
    missing = sorted(set(CANONICAL_LANDMARKS) - set(joint_counts))
    if missing: warnings.append("landmarks not yet represented: " + ", ".join(missing))
    return {"valid": not errors, "errors": errors, "warnings": warnings,
            "summary": {"frames": len(frames), "source_videos": len(groups),
                        "character_instances": characters, "landmark_counts": dict(sorted(joint_counts.items()))}}

def split_by_source_video(payload, validation=0.15, test=0.15, seed=17, held_out_test_videos=None):
    """Split whole videos; optionally pin specified source videos to the test set."""
    if not 0 < validation < 1 or not 0 < test < 1 or validation + test >= 1:
        raise ValueError("validation and test fractions must be positive and sum to less than 1")
    report=validate_dataset(payload)
    if not report["valid"]:raise ValueError("invalid dataset: "+"; ".join(report["errors"][:5]))
    groups=sorted({f["source_video"] for f in payload["frames"]})
    if len(groups)<3:raise ValueError("at least 3 distinct source_video groups are required")
    rng=random.Random(seed)
    if held_out_test_videos:
        requested={str(v) for v in held_out_test_videos}
        unknown=requested-set(groups)
        if unknown:raise ValueError("held-out test videos not present in annotations: "+", ".join(sorted(unknown)))
        remaining=[g for g in groups if g not in requested]
        if len(remaining)<2:raise ValueError("explicit held-out test selection must leave at least two videos for train and validation")
        rng.shuffle(remaining)
        n_val=max(1,round(len(groups)*validation))
        n_val=min(n_val,len(remaining)-1)
        test_groups=requested
        val_groups=set(remaining[:n_val])
        train_groups=set(remaining[n_val:])
    else:
        rng.shuffle(groups);n=len(groups)
        n_test=max(1,round(n*test));n_val=max(1,round(n*validation))
        while n_test+n_val>=n:
            if n_val>1:n_val-=1
            else:n_test-=1
        test_groups=set(groups[:n_test]);val_groups=set(groups[n_test:n_test+n_val])
        train_groups=set(groups)-test_groups-val_groups
    assignment={g:("test" if g in test_groups else "validation" if g in val_groups else "train") for g in groups}
    result={"schema_version":"1.0","seed":seed,"source_video_split":assignment,
            "held_out_test_videos":sorted(test_groups),"splits":{"train":[],"validation":[],"test":[]}}
    for frame in payload["frames"]:result["splits"][assignment[frame["source_video"]]].append(frame)
    return result

def main():
    parser = argparse.ArgumentParser(description="Validate and split cartoon pose annotations")
    parser.add_argument("--input", required=True); parser.add_argument("--report", default="dataset-audit.json")
    parser.add_argument("--split-output"); parser.add_argument("--validation", type=float, default=.15)
    parser.add_argument("--test", type=float, default=.15); parser.add_argument("--seed", type=int, default=17)\n    parser.add_argument("--held-out-test-video", action="append", default=[])
    args = parser.parse_args()
    payload = json.loads(Path(args.input).read_text(encoding="utf-8"))
    report = validate_dataset(payload)
    Path(args.report).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    if args.split_output and report["valid"]:
        split = split_by_source_video(payload, args.validation, args.test, args.seed, args.held_out_test_video or None)
        Path(args.split_output).write_text(json.dumps(split, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    if not report["valid"]: raise SystemExit(2)

if __name__ == "__main__": main()
