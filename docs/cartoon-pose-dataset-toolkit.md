# Cartoon Pose Dataset Toolkit

This toolkit prepares a clean, auditable dataset before training a cartoon/sticker pose model. It does not label images automatically and does not train a model.

## Annotation schema

Each frame is one sampled image and must identify its source video. Coordinates are normalized to 0..1.

```json
{
  "frames": [{
    "source_video": "episode-01.mp4",
    "frame_index": 120,
    "image": "frames/episode-01-000120.png",
    "characters": [{
      "character_id": "blue-ninja",
      "bbox": [0.2, 0.1, 0.3, 0.7],
      "landmarks": {
        "head_center": {"x": 0.35, "y": 0.2, "visibility": 1.0},
        "shoulder_left": {"x": 0.3, "y": 0.35, "visibility": 0.9},
        "elbow_left": {"x": 0.25, "y": 0.45, "visibility": 0.8}
      }
    }]
  }]
}
```

Canonical landmark names: head_center, neck, shoulder_left/right, elbow_left/right, wrist_left/right, hip_center, hip_left/right, knee_left/right, ankle_left/right.

## Run

```bash
python tools/cartoon_pose_dataset.py --input annotations.json --report audit.json --split-output dataset-split.json --validation 0.15 --test 0.15 --seed 17
```

The audit checks normalized coordinates, bounding boxes, IDs, landmark vocabulary, and coverage. Warnings are not errors.

## Leakage prevention

The splitter assigns entire source videos to train, validation, or test. It never distributes adjacent frames from one source video across partitions. At least three distinct source videos are required; more are strongly recommended. For robust generalization, also keep characters/styles represented in the held-out test set that do not appear in training when feasible.

## Training is a later stage

After annotation review and audit, export labels into the exact format required by the chosen pose model. The number/order of keypoints and skeleton definition must match the model configuration. Report per-joint PCK/OKS, missed detections, identity switches, and temporal jitter on held-out videos. A successful dataset audit is not proof of model accuracy.
