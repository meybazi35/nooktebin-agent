# One-command cartoon pose experiment

First merge the per-video annotation exports and keep the extracted images in the merged image folder. Review the annotation overlay and the readiness report before training.

## Prepare only

```bash
python tools/run_cartoon_pose_experiment.py \
  --annotations merged-cartoon-pose-annotations.json \
  --images-root merged-pose-frames \
  --output-dir cartoon-pose-experiment \
  --prepare-only
```

This validates annotations, pins a chosen held-out video if supplied, creates source-video-disjoint splits, exports YOLO labels and writes a training-readiness report. It does not train.

## Start directly from per-video annotation exports

If you have not merged the video batches yet, pass each annotation JSON with its matching image folder. The runner merges them into collision-safe filenames before preparing the dataset:

```bash
python tools/run_cartoon_pose_experiment.py \
  --annotation-inputs episode-a.json episode-b.json episode-c.json \
  --images-roots frames/episode-a frames/episode-b frames/episode-c \
  --output-dir cartoon-pose-experiment \
  --prepare-only
```

For a single already-merged annotation JSON, use `--annotations` with `--images-root` as shown above. Do not mix the two input modes.

## Full opt-in experiment

The held-out video must be one of the source videos in the annotation file. Its ground-truth annotations must use the exact video filename as source_video and frame indices from that same test partition.

```bash
python tools/run_cartoon_pose_experiment.py \
  --annotations merged-cartoon-pose-annotations.json \
  --images-root merged-pose-frames \
  --output-dir cartoon-pose-experiment \
  --weights ./local-compatible-pose-checkpoint.pt \
  --checkpoint-contract ./verified-checkpoint-contract.json \
  --test-video ./held-out-test-video.mp4 \
  --test-annotations ./held-out-test-annotations.json \
  --epochs 50 --imgsz 640 --batch 8 --device cpu \
  --confirm-training
```

The runner pins the test video into the test partition, verifies that test annotations belong only to that video and those test frame indices, then calls the guarded trainer, inference, evaluation and release gate. All command logs and stage reports are retained under the output directory.

Training is never started without the explicit confirmation flag and passing readiness checks. Weights must already exist locally; no checkpoint download occurs. The release gate never deploys or publishes a model. A candidate still requires human visual review.

## Limits

The repository does not contain your labelled sticker-character dataset or a verified custom checkpoint. No model is trained by CI. The one-command runner is orchestration code; an actual experiment requires the real labelled frames, a compatible local checkpoint and held-out annotations.
