"""Evaluate predicted cartoon landmarks against held-out annotations."""
import argparse
import json
import math
from pathlib import Path

def iou(a, b):
    ax, ay, aw, ah = a
    bx, by, bw, bh = b
    x1, y1 = max(ax, bx), max(ay, by)
    x2, y2 = min(ax + aw, bx + bw), min(ay + ah, by + bh)
    intersection = max(0, x2 - x1) * max(0, y2 - y1)
    union = aw * ah + bw * bh - intersection
    return intersection / union if union > 0 else 0.0

def evaluate(ground_truth, predictions, pck_threshold=.05, match_iou=.25):
    gt_frames = ground_truth.get("frames", [])
    pred_frames = predictions.get("frames", [])
    pred_map = {(f.get("source_video"), f.get("frame_index")): list(f.get("characters", [])) for f in pred_frames}
    total_predictions = sum(len(f.get("characters", [])) for f in pred_frames)
    total_gt = matched = joint_total = joint_correct = 0
    errors, missed = [], []\n    per_joint = {}
    for frame in gt_frames:
        key = (frame.get("source_video"), frame.get("frame_index"))
        candidates = pred_map.get(key, [])
        for gt in frame.get("characters", []):
            total_gt += 1
            best_index, best_score = None, 0.0
            for index, prediction in enumerate(candidates):
                score = iou(gt.get("bbox", [0, 0, 0, 0]), prediction.get("bbox", [0, 0, 0, 0]))
                if score > best_score:
                    best_index, best_score = index, score
            if best_index is None or best_score < match_iou:
                missed.append({"source_video": key[0], "frame_index": key[1],
                               "character_id": gt.get("character_id"), "reason": "no_bbox_match"})
                continue
            prediction = candidates.pop(best_index)
            matched += 1
            scale = max(1e-8, math.sqrt(gt["bbox"][2] ** 2 + gt["bbox"][3] ** 2))
            for name, point in gt.get("landmarks", {}).items():
                if float(point.get("visibility", 1)) <= 0:
                    continue
                predicted_point = prediction.get("landmarks", {}).get(name)
                joint_total += 1
                if not predicted_point or float(predicted_point.get("visibility", 1)) <= 0:
                    errors.append(None)
                    continue
                error = math.hypot(float(point["x"]) - float(predicted_point["x"]),
                                   float(point["y"]) - float(predicted_point["y"])) / scale
                errors.append(error)
                if error <= pck_threshold:
                    joint_correct += 1
    valid_errors = [error for error in errors if error is not None]
    false_positives = max(0, total_predictions - matched)
    return {
        "status": "evaluated",
        "ground_truth_instances": total_gt,
        "predicted_instances": total_predictions,
        "matched_instances": matched,
        "instance_recall": matched / total_gt if total_gt else 0.0,
        "instance_precision": matched / total_predictions if total_predictions else 0.0,
        "false_positive_instances": false_positives,
        "visible_ground_truth_joints": joint_total,
        "pck_threshold_normalized_by_bbox_diagonal": pck_threshold,
        "pck": joint_correct / joint_total if joint_total else 0.0,
        "mean_normalized_joint_error": sum(valid_errors) / len(valid_errors) if valid_errors else None,
        "missing_joint_predictions": sum(error is None for error in errors),\n        "per_landmark": per_joint_report,
        "unmatched_instances": missed,
        "limitations": [
            "PCK is a geometric metric, not an artistic-quality score.",
            "Predictions must use the same normalized landmark schema.",
            "Review identity matching and occlusion cases manually."
        ]
    }

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--ground-truth", required=True)
    parser.add_argument("--predictions", required=True)
    parser.add_argument("--output", default="pose-evaluation.json")
    parser.add_argument("--pck-threshold", type=float, default=.05)
    args = parser.parse_args()
    ground_truth = json.loads(Path(args.ground_truth).read_text(encoding="utf-8"))
    predictions = json.loads(Path(args.predictions).read_text(encoding="utf-8"))
    report = evaluate(ground_truth, predictions, args.pck_threshold)
    Path(args.output).write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))

if __name__ == "__main__":
    main()
