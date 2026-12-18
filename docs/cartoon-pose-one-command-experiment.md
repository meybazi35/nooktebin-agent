# One-command cartoon pose experiment

You can start with either one merged annotation export or several per-video annotation exports. The runner merges per-video batches and stages their images automatically. After preparation, review the annotation overlays and the readiness report before any training.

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

## Practical order of work

1. Collect several short source clips with the same character designs, including different poses, sizes and camera views.
2. Extract frames at a modest sampling rate; avoid keeping many nearly identical adjacent frames.
3. Annotate the same 15 canonical landmarks consistently. Keep each clip's annotation JSON and image folder paired.
4. Review overlays and correct missing, swapped or misplaced landmarks before combining batches.
5. Run this workflow with `--prepare-only`; inspect split membership, dataset samples and the readiness report.
6. Only after a compatible checkpoint and a genuinely held-out clip are available should a training run be considered.

Keep all frames from one source video in a single split. Do not use the held-out test clip to tune labels, thresholds or training settings.

## Limits

The repository does not contain your labelled sticker-character dataset or a verified custom checkpoint. No model is trained by CI. The one-command runner is orchestration code; an actual experiment requires the real labelled frames, a compatible local checkpoint and held-out annotations. The SHA-256 contract binds a declaration to a particular file; it does not prove that the checkpoint learned the required landmark semantics.
