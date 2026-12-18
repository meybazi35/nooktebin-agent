# Knowledge Performance Dashboard

A deterministic, offline report generator for the knowledge-governance system.

## Inputs
- Audit reports as JSON or JSONL. Supports a single auditor report with `findings`, or a pipeline wrapper with `reports`.
- Reviewed correction events emitted by `build_learning_record`.
- Optional JSON object mapping knowledge domains to their current version strings.

Directories are scanned recursively for `.json` and `.jsonl` files.

## Run
```bash
python tools/knowledge_dashboard.py --audits artifacts/audits --learning artifacts/learning --versions config/knowledge-versions.json --out artifacts/knowledge-dashboard
```
The command writes JSON and Persian Markdown reports.

## Metrics and limitations
- Structural pass rate = passed deterministic findings / all recognized pass, fail, warn and uncertain findings. It is not semantic compliance and does not replace vision/audio review.
- Failure frequency is grouped by stable rule ID.
- Correction totals count only supplied, reviewed learning events.
- Pending-review count and unknown domain versions are not inferred.
- Empty inputs produce an explicitly unavailable pass rate, never a fabricated zero-percent score.
- No network, LLM, paid API, automatic knowledge mutation, or merge is performed.
- Human review remains mandatory.


## Longitudinal agent progress (schema 1.1)
- Each timestamped audit report contributes one deterministic pass-rate observation using only pass/fail findings.
- Observations are sorted chronologically; the first half is compared with the latest half.
- At least four report observations are required. Smaller samples are labelled `insufficient_sample` and have no trend score.
- Change is reported in percentage points, with a one-point deadband for stable results.
- This is a structural trend, not proof that an agent learned or that semantic output quality improved. Task difficulty and sample composition can affect the comparison.
