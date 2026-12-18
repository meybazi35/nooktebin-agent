# Cartoon Pose Training Export and Evaluation

This stage converts audited, source-video-grouped annotations into common training formats and evaluates model predictions on held-out data.

## Export

First produce a grouped split with `tools/cartoon_pose_dataset.py`. Then:

```bash
python tools/cartoon_pose_training_export.py --input dataset-split.json --output exported-coco --format coco
python tools/cartoon_pose_training_export.py --input dataset-split.json --output exported-yolo --format yolo --image-root pose-frames
```

COCO output contains normalized bounding boxes and a fixed 15-landmark schema. YOLO output writes one normalized pose row per character instance and a dataset YAML. The exact keypoint order is documented in `landmark_names`.

**Important:** verify the chosen trainer's keypoint order and left/right flip mapping before training. The generated YOLO config intentionally uses identity `flip_idx` as a safe placeholder; configure mirrored left/right indices in the trainer-specific config before augmentation. Export does not train a model.

## Evaluation

Prediction JSON uses the same canonical frame schema as the annotations. Evaluate only on the held-out test videos:

```bash
python tools/cartoon_pose_evaluation.py --ground-truth test-ground-truth.json --predictions model-predictions.json --output evaluation.json
```

Metrics include instance recall after bounding-box matching, PCK using normalized landmark error relative to character box diagonal, mean normalized joint error, missing joint predictions, and unmatched instances.

## Interpretation

Metrics are geometric diagnostics, not animation-quality scores. Report results per landmark and per style/character in production use; manually inspect overlays for occlusion, identity switches, and unusual poses. Keep test videos untouched during model selection. No model training or inference is included in this stage.
