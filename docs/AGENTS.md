# Six executable editorial agents

The six selected roles are implemented as separate Python modules under `tools/agents/`:

1. `yt-viral`: turns a topic and supplied sources into a research brief. It does not claim to measure live virality.
2. `yt-script`: consumes the research brief and creates a Persian script structure, hook, timing beats, and fact-check queue.
3. `yt-package`: consumes the script hook and duration to draft title and thumbnail directions.
4. `yt-plan`: consumes script and packaging outputs to propose a publishing cadence and production order.
5. `yt-audit`: receives the prior stage outputs plus supplied analytics and proposes review questions; it never invents metrics.
6. `yt-seo`: consumes script and packaging outputs to draft descriptions, keywords, and hashtags.

## Sequential handoff

The pipeline now passes each complete, reviewable agent envelope to every subsequent stage under `upstream`. Agents explicitly read the relevant prior payloads; the output records handoff metadata so tests can verify that the chain is working.

## Run locally

Requires Python 3.11+ and no third-party packages.

```bash
python tools/run_pipeline.py examples/brief.example.json output.json
python -m unittest discover -s tests -v
```

Run from the repository root. Each output is a draft and has `requires_human_review: true`. The pipeline always returns `publication_approved: false`.

## Important capability boundary

This release is a deterministic workflow engine with explicit sequential data handoffs, not six autonomous LLMs. It validates briefs and produces structured starter drafts without a paid API, live web research, YouTube Analytics connection, or publishing credentials. Real model-backed reasoning and source retrieval can be integrated later behind the same agent interfaces. Human approval remains mandatory.


## Mandatory video QC

Every video workflow must follow the shared [Elite Studio Video Quality Policy](https://github.com/meybazi35/nooktebin-dev-assistant/blob/feature/elite-studio-qc-v2/docs/ELITE_STUDIO_QC_POLICY.md). QC is an independent release authority. A render is not a deliverable until the exact export meets the 95/100 threshold, all category floors, and zero-critical/zero-unresolved-major requirements. Missing visual/audio evidence is REVIEW_PENDING, never approval. Maximum three full correction cycles; never weaken the threshold or alter an approved scenario without user approval.
