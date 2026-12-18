# Cartoon Pose Dataset Quality Audit

A deterministic, local-first review stage for manually annotated cartoon/sticker pose data.

## Run

```bash
python tools/cartoon_pose_quality_audit.py --input cartoon-pose-annotations.json --output quality-audit.json
```

Optional thresholds: `--min-landmark-coverage 0.65`, `--min-character-instances 8`, `--bbox-tolerance 0.04`.

## Checks
- Duplicate source-video/frame-index pairs and repeated image references.
- Per-character instance counts and coverage for each of the 15 canonical landmarks.
- Low-visibility annotations.
- Landmarks that fall outside the character bounding box, with a configurable tolerance.
- Large bounding-box scale variation within a character track.
- Missing landmark types and insufficient source-video diversity.

## Status
- `blocked`: structural errors such as duplicate frame keys or invalid coordinates.
- `review`: deterministic warnings need human inspection.
- `checks_passed`: no deterministic errors or warnings; still requires human review.

## Limits
This does not inspect pixels, correct annotations, infer left/right labels, establish identity truth, or judge pose semantics. Cartoon poses may intentionally violate human anatomy. A clean audit is not proof of model readiness or accuracy. Review the overlay and source frames before training.
