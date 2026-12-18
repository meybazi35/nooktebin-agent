# Cartoon Pose Temporal Identity Tracking

The YOLO inference adapter initially assigns frame-local detection IDs. This module adds a lightweight temporal association baseline using bounding-box IoU and normalized center distance.

It assigns stable `character_id` values across nearby sampled frames, preserves the original frame-local ID as `detection_id`, tolerates a configurable number of missed sampled frames, and emits a track summary.

## Scope and limitations

- No appearance embedding, color signature, learned re-identification, or optical flow.
- Close crossings, long occlusions, camera cuts, and similar-looking characters can cause identity switches.
- IDs are scoped to a source video.
- Review overlay and track summary before using identity labels as training truth.

This is a baseline association stage, not a fully reliable multi-object tracker.
