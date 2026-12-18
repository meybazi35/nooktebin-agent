# End-to-end cartoon pose training and evaluation

This stage closes the pipeline from labelled annotations to a guarded local model experiment. It does not download model weights, train automatically, or send media to a service.

## A. Prepare and inspect the dataset

Use the annotation merger, preparation command, and visual review studio from the preceding PRs. Review the source frames and overlays. Keep source videos grouped when splitting; do not allow adjacent frames from one source video into different partitions.

The preparation command writes `training-readiness.json`. Its structural thresholds are conservative guardrails, not a guarantee of accuracy.

## B. Declare and verify checkpoint keypoint compatibility

The custom model must have been trained with the same 15 landmarks in the exact canonical order and left/right flip mapping. A generic human-pose checkpoint is not automatically compatible.

Copy `examples/cartoon-pose-checkpoint-contract.example.json` and complete it only from verified checkpoint documentation or training metadata. Replace `checkpoint_sha256` with the exact digest of the local checkpoint (for example, run `sha256sum local-compatible-pose-checkpoint.pt` in Termux). The runner rejects a contract whose digest does not match the selected checkpoint. The contract is a declaration; the runner cannot inspect the semantic meaning of weight tensors. If compatibility is unknown, do not train or evaluate against the custom labels.

## C. Optional local training

Install optional packages in a dedicated environment:

```bash
pip install -r requirements-cartoon-pose-training.txt
```

Then run only after reviewing dataset, license, local compute/storage costs and checkpoint compatibility:

```bash
python tools/train_cartoon_pose_yolo_guarded.py \
  --data prepared-cartoon-pose-dataset/yolo-dataset/dataset.yaml \
  --weights ./local-compatible-pose-checkpoint.pt \
  --readiness-report prepared-cartoon-pose-dataset/training-readiness.json \
  --checkpoint-contract ./verified-checkpoint-contract.json \
  --epochs 50 --imgsz 640 --batch 8 --device cpu \
  --confirm-training
```

The runner requires explicit confirmation, local weights, non-empty image and label folders for train/validation/test, a passing readiness report, and an exact checkpoint contract. CI never imports Ultralytics or starts training.

## D. Run inference on a held-out video

```bash
python tools/run_cartoon_pose_yolo_inference.py \
  --video ./held-out-test-video.mp4 \
  --weights ./runs/cartoon-pose/cartoon-pose-baseline/weights/best.pt \
  --output predictions.json --overlay-video predictions-overlay.mp4 \
  --sample-fps 5 --device cpu
```

Inference outputs canonical normalized landmark JSON and an optional overlay. Detection IDs are frame-local; use the temporal identity tracker as a separate review aid where appropriate.

## E. Evaluate against held-out annotations

```bash
python tools/cartoon_pose_evaluation.py \
  --ground-truth held-out-test-annotations.json \
  --predictions predictions.json \
  --output pose-evaluation.json --pck-threshold 0.05
```

Report instance precision/recall, false positives, PCK and normalized landmark error. Inspect per-character overlays and failure cases. Never tune repeatedly against the held-out test set; keep it reserved for final evaluation.

## Limits

- No actual custom labelled training dataset or compatible checkpoint is bundled.
- A contract declaration is not cryptographic or semantic proof that a checkpoint's learned keypoint order matches.
- YOLO metrics do not measure character acting, animation principles, temporal smoothness or artistic quality.
- Inference IDs are frame-local unless a temporal tracker is explicitly applied.
- Human review remains mandatory.
