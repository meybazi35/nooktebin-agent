# Optional LLM connection (OmniRoute free-only)

Noktebin supports an OpenAI-compatible Chat Completions endpoint. The adapter is disabled by default. The production GitHub workflows enable **free-only guardrails**: they will not fall back to OpenAI's paid endpoint and will reject automatic or unqualified model names.

## What OmniRoute does — and does not do

OmniRoute is a free, open-source gateway. It does not grant free model usage itself. You still depend on the selected provider's free tier, its availability, terms, and quotas. A provider can change or end its free tier at any time. The gateway also does not generate MP4 video; it only routes the text-model requests used by Noktebin's editorial agents.

## GitHub configuration (optional)

Add these settings to the repository:

- **Actions secret** `NOKTEBIN_LLM_API_KEY`: the API key/token for your OmniRoute gateway. Never put it in a workflow input or source file.
- **Actions variable** `NOKTEBIN_LLM_BASE_URL`: the OmniRoute OpenAI-compatible API root, ending in `/v1` (for example, your reachable gateway URL plus `/v1`).
- **Actions variable** `NOKTEBIN_LLM_MODEL`: an explicit free-route model ID. The current allowlist accepts IDs beginning with `oc/`, `felo/`, or `pollinations/`.

The gateway URL must be reachable by GitHub Actions over HTTPS. A gateway running only on your phone at `localhost` is not reachable by GitHub's cloud runner. Do not expose a private gateway publicly without appropriate authentication and access controls.

## Free-only protections

The production workflows set `NOKTEBIN_LLM_FREE_ONLY=true`. In this mode:

- the default OpenAI endpoint is disabled; a gateway URL must be configured;
- only explicit model IDs beginning with `oc/`, `felo/`, or `pollinations/` are accepted;
- `auto`, paid-provider IDs, and unqualified model names are rejected;
- if the settings are absent, deterministic drafting continues and no model API call is made;
- provider/network/response errors stop the run; the system does not silently switch to a paid model.

This prefix allowlist is a conservative safety gate, not a guarantee that a provider will remain free. Check the provider's current terms and dashboard before use. No paid API has been enabled by this code change.

## Local setup

Set the same environment variables in a private runtime. Never paste secrets into chat or commit them:

    export NOKTEBIN_LLM_API_KEY="your-OmniRoute-token"
    export NOKTEBIN_LLM_BASE_URL="https://your-gateway.example/v1"
    export NOKTEBIN_LLM_MODEL="oc/your-explicit-free-model"
    export NOKTEBIN_LLM_FREE_ONLY="true"
    python tools/run_pipeline.py examples/brief.example.json output.json

## Existing limitations

This adapter does not provide web search, source verification, YouTube Analytics, or publishing. A language model can still make mistakes; factual claims and financial content require independent source checks and human approval. Model-backed drafting makes six sequential requests per run, so observe provider quotas. Farid TTS, audio effects, music, and MP4 rendering remain separate pipeline stages.
