# Cartoon Pose YOLO Inference Adapter

The runner uses a local Ultralytics-compatible pose checkpoint and a video. It samples frames, converts box/keypoint outputs to the canonical normalized landmark schema, and optionally writes a diagnostic overlay.

```bash
pip install ultralytics opencv-python-headless
python tools/run_cartoon_pose_yolo_inference.py --video input.mp4 --weights runs/cartoon-pose/sticker-pose-baseline/weights/best.pt --output predictions.json --overlay-video pose-overlay.mp4 --sample-fps 5 --device cpu
```

Then evaluate predictions against annotations from the held-out test video:

```bash
python tools/cartoon_pose_evaluation.py --ground-truth test-ground-truth.json --predictions predictions.json --output evaluation.json
```

## Important limitations

- Weights must already exist locally; no download or training is triggered.
- This adapter does not track character identity across frames. Detection IDs are frame-local.
- The model must output exactly the documented 15 keypoints in the canonical order.
- A generic human pose checkpoint is not automatically compatible with this cartoon-specific keypoint order.
- Confidence thresholds can hide uncertain landmarks; tune them only on validation videos.
- The overlay is a box-and-landmark diagnostic, not a proof of correct anatomy or animation quality.
