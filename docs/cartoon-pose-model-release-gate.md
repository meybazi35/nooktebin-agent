# Cartoon pose model release gate

Run evaluation only against the reserved held-out test annotations:

```bash
python tools/cartoon_pose_evaluation.py \
  --ground-truth held-out-test-annotations.json \
  --predictions predictions.json \
  --split-name test \
  --output pose-evaluation.json
```

Then assess the result:

```bash
python tools/cartoon_pose_model_release_gate.py \
  --evaluation pose-evaluation.json \
  --output model-release-gate.json
```

The gate blocks a report that is not explicitly marked as held-out test evaluation or has too few instances/visible landmarks. It returns review when precision, recall, PCK, mean normalized error, missing-joint rate or per-landmark coverage falls below configurable thresholds.

A pass is named candidate_for_human_release_review, never released. It does not publish or deploy anything. The operator-supplied test-split label is not independently verified; the held-out data must genuinely remain separate from training and tuning. Defaults are conservative engineering heuristics, not universal scientific standards.
