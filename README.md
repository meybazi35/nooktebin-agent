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

## Visual production handoff\n\nThe six-agent editorial core now hands its `yt-script` output to three visual specialist stages: art direction, storyboard panel planning, and visual prompt assembly. The promo workflow runs this handoff and stores `visual-production.json` plus `noktebin-visual-prompt.txt`. Image generation is a separate optional step through Hugging Face ZeroGPU and requires an `HF_TOKEN` repository secret plus an explicit workflow input. The three visual stages are currently deterministic specialist modules, not autonomous LLM agents; the editorial six can use the configured OpenAI-compatible model. Storyboard-image semantic review is optional and requires an explicitly configured vision provider. Full rendered videos have a separate fail-closed QC gate; it decodes the complete media file and requires reviewer evidence before any delivery approval. See [docs/FULL_VIDEO_QC_GATE.md](docs/FULL_VIDEO_QC_GATE.md).\n\n## Run from a phone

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

Without an API key, the six deterministic agents still run and pass their outputs to one another. When an external LLM or search provider is configured but becomes unavailable, the pipeline automatically falls back to its offline deterministic agents and completes the run. This fallback is rule-based, not a local language model, and does not provide equivalent open-ended reasoning. With `NOKTEBIN_LLM_API_KEY` and `NOKTEBIN_LLM_MODEL` configured, agents can use an OpenAI-compatible model to improve drafts; live web research is separately optional via `NOKTEBIN_SEARCH_API_KEY`. Search results are unverified leads. YouTube Analytics and automatic publishing are not included. No content is published automatically. Every output requires human review. See [docs/HYBRID_MODE.md](docs/HYBRID_MODE.md).

## Editorial and safety rules

1. Verify current facts before scripting technology, finance, prices, policy, or breaking news.
2. Distinguish confirmed facts, estimates, opinions, and hypotheses.
3. Never invent statistics, quotations, sources, or analytics.
4. For financial topics, explain uncertainty and avoid personalized investment instructions.
5. A human reviews and approves every script, reply, title, and upload.
6. Never store account passwords, OAuth tokens, or private credentials in this repository.

## Repository isolation

All work stays inside this repository. No cross-repository workflows or permissions are used.


## Mandatory video quality gate

All video production and release reviews must follow the shared [Elite Studio Video Quality Policy](https://github.com/meybazi35/nooktebin-dev-assistant/blob/feature/elite-studio-qc-v2/docs/ELITE_STUDIO_QC_POLICY.md). The policy is the common release contract for MeelliToon, Noktebin, and future projects. A technically successful render is not approved delivery; missing semantic/audio evidence remains pending, and the 95/100 release threshold and correction-cycle limit are mandatory.
