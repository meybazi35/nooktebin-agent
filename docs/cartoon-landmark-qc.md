# Cartoon Landmark QC

## Purpose
A character-specific 2D landmark annotation format for flat cartoons and sticker characters. It complements the HSV sticker tracker; it does not pretend color components are joints.

## Standard landmarks
- Head/torso: `head_center`, `neck`, `hip_center`
- Left/right arms: `shoulder_*`, `elbow_*`, `wrist_*`, `hand_*`
- Left/right legs: `hip_*`, `knee_*`, `ankle_*`, `foot_*`

Coordinates are normalized to the frame (0..1), origin at top-left. Each point is `[x,y]` or `[x,y,confidence]`. Confidence is 0..1. Omitted points represent occlusion or not-applicable anatomy.

## Annotation structure
```json
{
  "schema_version": "1.0",
  "fps": 30,
  "frames": [
    {
      "frame": 0,
      "characters": [
        {
          "track_id": "red-ninja-A",
          "landmarks": {
            "head_center": [0.50, 0.20, 0.95],
            "neck": [0.50, 0.29, 0.90],
            "shoulder_left": [0.43, 0.32, 0.90],
            "elbow_left": [0.38, 0.40, 0.85],
            "wrist_left": [0.34, 0.47, 0.80],
            "hand_left": [0.32, 0.49, 0.80],
            "hip_center": [0.50, 0.56, 0.90],
            "hip_left": [0.46, 0.57, 0.85],
            "knee_left": [0.43, 0.70, 0.85],
            "ankle_left": [0.42, 0.84, 0.80],
            "foot_left": [0.38, 0.86, 0.80]
          }
        }
      ]
    }
  ]
}
```

The example points are illustrative coordinates, not a prescribed character anatomy or pose. For a character with different proportions, annotate the corresponding visible joints consistently.

## Run
```bash
python tools/cartoon_landmark_qc.py --annotations labels.json --output report.json
python tools/cartoon_landmark_qc.py --annotations labels.json --video input.mp4 --overlay-video labeled-overlay.mp4
```

## Outputs
- Per-joint visibility ratio and normalized path length.
- Peak normalized joint speed per second.
- Sampled elbow, knee, and shoulder angles where all three points are present.
- Optional skeleton/label overlay rendered at the annotated frame indices.

## Boundaries
This is an annotation validator and geometric measurement layer. It does not automatically find cartoon landmarks, identify characters, decide whether a pose is anatomically correct, infer depth/contact/weight transfer, or grade acting quality. Human annotation or an external cartoon-capable detector is still required. Human review remains mandatory.
