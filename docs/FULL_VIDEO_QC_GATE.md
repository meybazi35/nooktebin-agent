# Full-video QC gate

This executable gate complements (does not replace) the Elite Studio QC v2.0 policy.

## Local / Termux invocation

Install FFmpeg, then run:

```bash
python tools/video_qc_gate.py rendered.mp4 --manifest qc-review.json --report video-qc-report.json
```

The command decodes the complete media file using FFmpeg and inspects its streams. It then validates the supplied review evidence. It does **not** infer artistic quality from metadata, and does not call a paid vision API. Missing review evidence returns `REVIEW_PENDING` and exit code 2.

## Evidence manifest

Use this JSON structure only after the video has actually been reviewed from beginning to end by the designated reviewers. Every required key must be explicitly true; all 15 knowledge packs must be checked; each category must reach at least 90% of its available points; total must be at least 95/100; critical and unresolved major issues must both be zero.

```json
{
  "reviewer": "reviewer-id",
  "evidence": {
    "full_video_reviewed": true,
    "all_shots_and_transitions_reviewed": true,
    "critical_motion_frames_reviewed": true,
    "full_audio_track_reviewed": true,
    "knowledge_packs_checked": true
  },
  "knowledge_packs_checked": ["...15 verified pack identifiers..."],
  "category_scores": {
    "story_direction": 15,
    "animation_acting_motion": 20,
    "character_design_continuity": 10,
    "cinematography_layout_staging": 10,
    "lighting_color": 10,
    "sound": 10,
    "editing": 10,
    "compositing_vfx": 5,
    "technical_export": 5,
    "brief_brand_constraints": 5
  },
  "critical_issues": 0,
  "unresolved_major_issues": 0,
  "audio_expected": true
}
```

Do not copy the example as proof of review. Replace every field with observed evidence. Statuses: `APPROVED_FOR_DELIVERY`, `REVISION_REQUIRED`, `REVIEW_PENDING`. A render success or passing automated decode is never artistic approval.

## Reusable GitHub Actions integration

A producer workflow can call this gate after its render and review-manifest steps:

```yaml
jobs:
  final-qc:
    uses: ./.github/workflows/video-qc-gate.yml
    with:
      video_path: path/to/rendered.mp4
      manifest_path: path/to/qc-review.json
```

The caller must check out the repository and make the rendered video and manifest available in its workspace before this job runs. The gate uploads a JSON report. It fails the job unless the status is approved.
