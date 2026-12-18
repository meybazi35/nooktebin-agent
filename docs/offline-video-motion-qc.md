# Offline Video Motion QC

This module measures frame-to-frame luminance difference and candidate scene changes using FFmpeg's `signalstats` and `scdet` filters.

## Run

```bash
python tools/run_video_motion_qc.py path/to/draft.mp4 --out video-motion-qc.json
```

Optional `--scene-threshold` changes the FFmpeg scene score threshold (default 10). The report includes sample count, mean/median/95th-percentile/maximum luma difference, and candidate scene-change count.

## Correct interpretation

Frame difference is a low-level pixel signal. Large values may come from intended character motion, camera movement, cuts, flashes, or unwanted jitter. Small values may indicate a still shot, but a still shot can be artistically correct. Scene-change scores can flag intentional transitions and fast edits.

The tool deliberately does not convert these measurements into an animation-quality score.

## Not measured yet

- Character identity, silhouette, clothing, scale, or position continuity.
- Pose correctness, body mechanics, arcs, weight, easing, anticipation, follow-through.
- Whether motion is intentional, expressive, or visually appealing.
- Camera movement quality or story continuity.
- Lip-sync, speech clarity, Persian pronunciation, or audio/video synchronization.

Those require visual tracking and semantic/multimodal review, not only pixel-difference metrics. No paid API or external service is called.
