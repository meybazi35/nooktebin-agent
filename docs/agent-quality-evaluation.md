# Agent Quality Evaluation

This layer measures output quality separately from knowledge delivery/compliance.

## Rubrics

Role-specific weighted criteria are defined in `tools/agent_quality_evaluator.py` for:
- Visual art direction
- Storyboarding
- Visual prompt building
- Audio direction
- Editorial work
- Generic agents

Each criterion is rated from 1 to 5. Missing criteria are not imputed; the report records coverage.

## Approval boundary

A review can originate from a human or a model-assisted reviewer. Model-originated scores remain pending and are excluded from trend calculations until a human explicitly approves them with a reviewer identifier. A score is a structured judgment, not objective ground truth.

Only compact review metadata, criterion scores, and reviewer approval status should be stored. Do not store prompts, full outputs, dialogue, private evidence, or credentials in the event archive.

## Run locally

Prepare a JSON array or JSONL file containing review objects with `agent`, `scores`, and optionally `source`, `human_approved`, `reviewer`, `project`, and `recorded_at`.

```bash
python tools/run_agent_quality_evaluation.py --reviews quality-reviews.json --out agent-quality-dashboard.json
```

## Interpretation

- Minimum four human-approved reviews per agent before trend calculation.
- Early and recent samples are compared chronologically.
- No trend is reported for smaller samples.
- This measures human-approved rubric judgments, not proof of model learning.
- Knowledge-governance pass rates and quality scores remain separate metrics.
- Vision/audio model reviews should be added only through explicit opt-in and must remain human-reviewed.

## Next integration stage

Connect the evaluator to the visual/audio review gates after real outputs are available. The current module and CLI are implemented and tested independently; automatic extraction of semantic scores from media is not claimed.
