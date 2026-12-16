# Six executable editorial agents

The six selected roles are implemented as separate Python modules under `tools/agents/`:

1. `yt-viral`: turns a topic and supplied sources into a research brief. It does not claim to measure live virality.
2. `yt-script`: creates a Persian script structure, hook, timing beats, and fact-check queue.
3. `yt-package`: drafts title and thumbnail directions.
4. `yt-plan`: proposes a publishing cadence and production order.
5. `yt-audit`: organizes supplied analytics and proposes review questions; it never invents metrics.
6. `yt-seo`: drafts descriptions, keywords, and hashtags.

## Run locally

Requires Python 3.11+ and no third-party packages.

```bash
python tools/run_pipeline.py examples/brief.example.json output.json
python -m unittest discover -s tests -v
```

Run from the repository root. Each output is a draft and has `requires_human_review: true`. The pipeline always returns `publication_approved: false`.

## Important capability boundary

This first executable release is a deterministic workflow engine, not six autonomous LLMs. It validates briefs and produces structured starter drafts without a paid API, live web research, YouTube Analytics connection, or publishing credentials. Real model-backed reasoning and source retrieval can be integrated later behind the same agent interfaces. Human approval remains mandatory.
