# Character Continuity QC

Offline deterministic checks for per-frame character-track observations.

## Input
Call `analyze_character_track(observations)` with observations containing:
- `frame`: integer frame index
- `bbox`: normalized `x, y, w, h` in [0, 1]
- optional `appearance_similarity`: externally produced score in [0, 1]

The module checks center displacement, bounding-box area scale, aspect-ratio changes, and optional external similarity.

## Boundaries
This is a track-quality checker, not a character detector or re-identification model. It does not inspect raw video pixels, clothing, or facial identity. Bounding boxes and similarity scores must come from a separate tracker or human annotation. Large changes can be intentional (camera movement, perspective, action, occlusion), so findings require review. Passing thresholds is not semantic approval.
