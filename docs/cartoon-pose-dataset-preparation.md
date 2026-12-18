# One-command Cartoon Pose Dataset Preparation

Run after exporting annotations from the local browser annotator.

```bash
python tools/prepare_cartoon_pose_dataset.py \
  --input cartoon-pose-annotations.json \
  --images-root pose-frames \
  --output-dir prepared-cartoon-pose-dataset
```

The command:
1. Validates canonical annotation structure.
2. Produces per-character/per-landmark coverage and geometry audit.
3. Splits by whole source video (never adjacent frames from one video across splits).
4. Exports YOLO Pose images, labels, dataset.yaml and manifest.
5. Computes a separate training-readiness report from per-split instance counts and training landmark coverage.\n6. Writes a preparation report with review warnings and an explicit no-training status.

Use `--require-clean-audit` to block export unless the deterministic quality audit has no warnings. This strict gate may reject small early datasets, so the default exports a review candidate while retaining warnings.\n\nTraining-readiness defaults: 30 instances per split, 1 source video per split, and 5 visible observations per canonical landmark in train. Override with `--min-instances-per-split`, `--min-source-videos-per-split`, and `--min-train-landmark-observations`. Readiness is a conservative structural gate, not a model-quality guarantee.

No model is trained. Review frames and labels and verify the checkpoint's 15-keypoint order before training.
