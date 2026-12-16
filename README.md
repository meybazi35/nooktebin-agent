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

The agents run through `tools/pipeline.py`. The `yt-viral` agent validates supplied source metadata, links claims to source IDs, and can optionally collect live search results through Brave Search; see [docs/RESEARCH_EVIDENCE.md](docs/RESEARCH_EVIDENCE.md) and [docs/SEARCH_SETUP.md](docs/SEARCH_SETUP.md). Optional model-backed drafting is available through an OpenAI-compatible endpoint; see [docs/LLM_SETUP.md](docs/LLM_SETUP.md) and [docs/AGENTS.md](docs/AGENTS.md).

## Run from a phone

A manual GitHub Actions workflow is available for running the six-agent pipeline without a local computer. Follow [docs/PHONE_RUN.md](docs/PHONE_RUN.md) to configure optional secrets and start a run from the Actions tab.

## Security and encrypted outputs

API keys are supplied through GitHub Actions Secrets and are never committed to source files. The phone workflow encrypts `output.json` and `brief.json` before upload and publishes only encrypted artifacts. Configure `NOKTEBIN_ARTIFACT_ENCRYPTION_KEY` once as a repository secret; see [docs/ENCRYPTED_ARTIFACTS.md](docs/ENCRYPTED_ARTIFACTS.md). Local plaintext outputs and common key files are excluded by `.gitignore`.

## Quick start

Requires Python 3.11+; no third-party packages:

```bash
python tools/run_pipeline.py examples/brief.example.json output.json
python -m unittest discover -s tests -v
```

## Important limits

Without an API key, this is an executable deterministic workflow engine. With `NOKTEBIN_LLM_API_KEY` and `NOKTEBIN_LLM_MODEL` configured, each agent can use an OpenAI-compatible model to improve its draft. Live web research is optional and requires a separate `NOKTEBIN_SEARCH_API_KEY`. Search results are unverified leads: the pipeline does not open pages, establish claim support, or assess source credibility. YouTube Analytics and automatic publishing are not included. No content is published automatically. Every output requires human review.

## Editorial and safety rules

1. Verify current facts before scripting technology, finance, prices, policy, or breaking news.
2. Distinguish confirmed facts, estimates, opinions, and hypotheses.
3. Never invent statistics, quotations, sources, or analytics.
4. For financial topics, explain uncertainty and avoid personalized investment instructions.
5. A human reviews and approves every script, reply, title, and upload.
6. Never store account passwords, OAuth tokens, or private credentials in this repository.

## Repository isolation

All work stays inside this repository. No cross-repository workflows or permissions are used.


## Shared agent governance (draft)

The `AGENTS.md` contract and `tools/governance.py` apply shared rules and mandatory QA skill gates to the six editorial agents. Each stage records loaded skills, validates its output envelope, and retains human approval as a hard gate. See draft PR #5 for implementation and verification status.
