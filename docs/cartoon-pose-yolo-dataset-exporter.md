# Cartoon Pose YOLO Dataset Exporter

Converts the canonical 15-point annotation split JSON into Ultralytics YOLO Pose folder layout.

## Input
The input is the JSON produced by:

```bash
python tools/cartoon_pose_dataset.py --input cartoon-pose-annotations.json --report dataset-audit.json --split-output cartoon-pose-splits.json
```

The split must contain non-empty `train`, `validation`, and `test` groups, and each source video must belong to exactly one split. Relative image paths resolve from `--images-root`.

## Export

```bash
python tools/export_cartoon_pose_yolo_dataset.py \
  --input cartoon-pose-splits.json \
  --images-root pose-frames \
  --output-dir yolo-cartoon-pose
```

Optional `--quality-audit quality-audit.json` blocks export if the audit status is `blocked`. A `review` audit is exported but remains explicitly marked for human review.

## Output
- `images/{train,validation,test}/`: copied source images.
- `labels/{train,validation,test}/`: YOLO pose labels; multiple characters in one image share one label file.
- `dataset.yaml`: keypoint shape, names, flip mapping and split paths.
- `export-manifest.json`: canonical landmark order, skeleton edges, class mapping and split counts.

## Canonical keypoint order
1. head_center
2. neck
3. shoulder_left
4. elbow_left
5. wrist_left
6. shoulder_right
7. elbow_right
8. wrist_right
9. hip_center
10. hip_left
11. knee_left
12. ankle_left
13. hip_right
14. knee_right
15. ankle_right

The horizontal flip mapping is involutive and swaps left/right landmark groups. YOLO visibility values are mapped from the annotation's 0..1 value: 0 means unlabelled, 1 means labelled/low visibility, 2 means visible. If the source value is a model confidence rather than actual occlusion visibility, review this conversion before training.

All characters default to one generic class, `cartoon_character`. An optional `class_name` field supports multiple classes. `character_id` is identity/track metadata, not a class label.

## Safety and limitations
This exporter copies images locally and makes no network calls. It does not train a model, verify visual correctness, infer missing joints, or guarantee that a checkpoint uses this exact 15-point order. Compare the model's declared keypoint order and skeleton before training. Human review remains mandatory.
