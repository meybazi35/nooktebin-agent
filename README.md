# Nooktebin Agent

A standalone, Persian-first content workflow toolkit for **Noktebin**.

This repository is intentionally independent. It does not import, modify, or trigger workflows in `nooktebin-studio`, `nooktebin-voice`, or `openmotion`.

## Six executable agents

- `yt-viral` — research brief builder
- `yt-script` — Persian script structure and hook
- `yt-package` — title and thumbnail concepts
- `yt-plan` — publishing plan
- `yt-audit` — analytics review framework
- `yt-seo` — description, keywords, and hashtags

The agents run through `tools/pipeline.py`. See [docs/AGENTS.md](docs/AGENTS.md) for capabilities and setup.

## Quick start

Requires Python 3.11+; no third-party packages:

```bash
python tools/run_pipeline.py examples/brief.example.json output.json
python -m unittest discover -s tests -v
```

## Important limits

This release is an executable, deterministic workflow engine that validates a brief and generates structured starter drafts. It is not yet connected to an LLM, live web research, YouTube Analytics, or automatic publishing. No content is published automatically. Every output requires human review.

## Editorial and safety rules

1. Verify current facts before scripting technology, finance, prices, policy, or breaking news.
2. Distinguish confirmed facts, estimates, opinions, and hypotheses.
3. Never invent statistics, quotations, sources, or analytics.
4. For financial topics, explain uncertainty and avoid personalized investment instructions.
5. A human reviews and approves every script, reply, title, and upload.
6. Never store account passwords, OAuth tokens, or private credentials in this repository.

## Repository isolation

All work stays inside this repository. No cross-repository workflows or permissions are used.
