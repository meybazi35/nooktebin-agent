# Cartoon Pose Training Readiness

## 1. Audit the source-video split

```bash
python tools/cartoon_pose_training_readiness.py --input dataset-split.json --output training-readiness.json
```

The audit checks non-empty train/validation/test partitions, source-video leakage, instance counts, source-video counts and per-landmark observations. Sparse data produces warnings; empty partitions or leakage block training. Thresholds are guidance, not universal scientific minima.

## 2. Prepare YOLO pose export

Use the YOLO export from the previous stage and include image files:

```bash
python tools/cartoon_pose_training_export.py --input dataset-split.json --output exported-yolo --format yolo --image-root pose-frames
```

Inspect dataset.yaml, image/label pairing and left/right landmark flip mapping. Never use adjacent frames from one source video in different partitions.

## 3. Optional training (not automatic)

Install the optional packages in a dedicated environment:

```bash
pip install ultralytics pyyaml
```

Supply a **local** compatible YOLO pose checkpoint. This runner refuses to start if weights are missing, the readiness report fails, split folders are empty, or explicit confirmation is absent:

```bash
python tools/train_cartoon_pose_yolo.py --data exported-yolo/dataset.yaml --weights ./local-pose-checkpoint.pt --readiness-report training-readiness.json --epochs 50 --device cpu --confirm-training
```

No checkpoint is bundled, downloaded, or trained by CI. Training can consume substantial compute and storage; start with a small experiment and inspect results before scaling.

## 4. Evaluate honestly

Use predictions on held-out test videos with tools/cartoon_pose_evaluation.py. Do not tune on test results. Report per-landmark metrics and inspect overlays manually. A good keypoint score does not prove good animation, character identity tracking, or temporal consistency.
