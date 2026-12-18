# Pose & Motion QC

Deterministic offline checks over externally supplied 2D pose landmarks.

## Input
Each observation contains a frame index and a map of joints to normalized coordinates:
`{"frame": 1, "keypoints": {"wrist": {"x": 0.4, "y": 0.5, "confidence": 0.9}}}`.
Coordinates and confidence must be in [0, 1]. Confidence is optional and defaults to 1.

## Checks
- Confidence coverage.
- Per-frame normalized joint displacement rate.
- Approximate per-frame change in joint velocity (acceleration).
- Invalid and insufficient observations.

## Boundaries
This is not a pose-estimation model. It does not read video pixels or detect joints; keypoints must come from a separate estimator or human annotation. High motion metrics may be intentional. 2D points cannot fully assess 3D anatomy, depth, contact, weight, or artistic quality. Findings require human review.
