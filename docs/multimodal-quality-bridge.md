# Multimodal Quality Bridge

The bridge converts already-produced media QC JSON into the shared agent-quality review format. It does not generate media, upload files, call a model, or infer missing measurements.

## Visual storyboard QC

Use an existing output from `tools/visual_agents/visual_qc.py`. The bridge maps recognized check names to the selected visual agent rubric:
- `pass` → 5
- `issue` → 2
- `uncertain` → 3

These are provisional model-review scores, not calibrated objective measurements. Unknown check names are ignored. If no check maps to the rubric, conversion fails instead of inventing scores.

Example:

```bash
python tools/run_multimodal_quality_bridge.py \
  --media-type visual \
  --agent visual-storyboard \
  --project Noktebin \
  --report visual-qc.json \
  --events artifacts/quality-reviews.jsonl
```

## Audio and video review packets

Audio and video adapters accept only explicit `criterion_scores` that match the selected agent's rubric. They do not derive scores from an MP3/MP4 file or pretend that a report's overall score is enough.

Example report shape:

```json
{
  "criterion_scores": {
    "cue_timing": 4,
    "mixing_clarity": 3
  }
}
```

For audio, use `--media-type audio --agent audio-director`. For video, use `--media-type video` and an appropriate visual specialist role.

## Human approval

Every adapted assessment is marked `pending_human_review` and `human_approved=false`. It is archived as compact metadata only. It cannot affect quality averages or trends until a human reviewer explicitly approves it through the review workflow.

## Limitations

- Visual check-name mapping is heuristic and intentionally conservative.
- The current bridge does not perform temporal video analysis.
- The current bridge does not perform waveform, intelligibility, pronunciation, or mix analysis.
- Audio/video require a separate reviewer to supply explicit rubric criterion scores.
- No paid vision/audio calls are made by this bridge.
- Knowledge compliance and media quality remain separate dimensions.
