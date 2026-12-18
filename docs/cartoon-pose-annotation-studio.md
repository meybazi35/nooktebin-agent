# Cartoon Pose Annotation Studio

A low-cost, local-first workflow for preparing cartoon/sticker pose training data. No paid API or cloud upload is required.

## 1. Extract representative frames

Install OpenCV only for extraction:

```bash
pip install opencv-python-headless
python tools/extract_cartoon_pose_frames.py --video input.mp4 --output-dir pose-frames --sample-fps 2 --max-frames 500
```

The extractor samples at a configurable rate, uses difference-hash deduplication, and keeps detected scene transitions. It writes JPEG frames plus `frame-manifest.json`. Inspect the frames: perceptual deduplication is heuristic and may still retain near-duplicates or remove similar poses.

## 2. Annotate in a browser

Open `tools/cartoon_pose_annotator.html` in a modern browser. Select the extracted image files, enter the source video filename and a stable character ID, draw a bounding box, then select and click landmark positions. Export the annotation JSON. The page processes images locally in the browser; it does not upload them.

The first version annotates one character ID per pass. For multi-character frames, repeat annotation with a distinct ID; combine the exported frame records before validation. Keep character IDs stable across frames in the same source video.

## 3. Validate and split

```bash
python tools/cartoon_pose_dataset.py --input cartoon-pose-annotations.json --report audit.json --split-output split.json
```

The splitter assigns whole source videos to train/validation/test. Use several different source videos and characters; do not randomly split adjacent frames.

## Important limits

- Annotation is human-guided; the tool does not infer joints automatically.
- The first browser annotator stores annotations in memory until export; export regularly.
- Scene-change and perceptual-hash frame selection are heuristics. Review the selected images.
- The current export is a canonical intermediate JSON, not yet a YOLO training dataset. A separate exporter must match the exact model keypoint order and skeleton.
- Never treat dataset size or a successful audit as proof of model quality. Evaluate on held-out videos and review overlays.
