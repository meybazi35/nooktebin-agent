# Cartoon Pose Detector Adapter

## What it does
This optional adapter runs a YOLO pose checkpoint on a video, converts detected keypoints into the repository's canonical cartoon landmark annotation format, assigns heuristic track IDs using bounding-box IoU, and optionally renders an overlay.

## Critical model limitation
The adapter is an inference bridge, not a pre-trained cartoon detector. A stock human pose checkpoint is included only as a pipeline smoke test and is not expected to work reliably on sticker characters, unusual proportions, or non-human creatures. Real cartoon detection requires a pose checkpoint trained/fine-tuned on representative cartoon frames with matching landmark definitions.

## Install
```bash
pip install -r requirements-cartoon-pose.txt
```

## Run with custom cartoon weights
```bash
python tools/cartoon_pose_detector.py \
  --video input.mp4 \
  --weights cartoon-pose-best.pt \
  --output cartoon-landmarks.json \
  --overlay-video cartoon-pose-overlay.mp4 \
  --sample-fps 5
```

The generated JSON is compatible with `tools/cartoon_landmark_qc.py`:
```bash
python tools/cartoon_landmark_qc.py \
  --annotations cartoon-landmarks.json \
  --output cartoon-motion-report.json
```

## Keypoint mapping
Default mapping expects the standard COCO-17 names exposed by common YOLO pose checkpoints. The adapter maps nose to head center, arms, hips, knees and ankles, and derives neck/hip center from paired points. Hand and foot endpoints are approximated from wrist/ankle and should be treated as proxies.

For a custom cartoon model, provide a JSON array with the source keypoint names in the exact model output order using `--source-keypoint-names names.json`, and a JSON object mapping canonical names to those source names using `--keypoint-map map.json`, for example:
```json
{"head_center":"head","neck":"neck_base","shoulder_left":"left_shoulder"}
```
Only mapped keypoints emitted by the model are used. Derived landmarks are computed only when their required inputs are present.

## Dataset and training
Create a representative dataset with the exact canonical landmark set and consistent left/right conventions. Include multiple styles, poses, camera scales, occlusion, action frames, and backgrounds. Split by source video/character rather than random adjacent frames to avoid leakage. Keep a held-out evaluation set.

Ultralytics pose training can then be run with a dataset YAML and a compatible pose model checkpoint, for example:
```bash
yolo pose train model=yolo11n-pose.pt data=cartoon-pose.yaml imgsz=640 epochs=100
```
The dataset YAML and labels must match the model's keypoint count and skeleton specification. Do not assume a COCO-17 checkpoint can directly emit the repository's full custom landmark set without training/configuration.

## Quality gates
Measure per-joint precision/recall or OKS/PCK on held-out cartoon frames, missed-character rate, identity switches, and temporal jitter. Review overlays manually. Do not treat successful inference or unit tests as proof of cartoon accuracy.
