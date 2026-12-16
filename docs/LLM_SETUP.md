# Optional LLM connection

The workflow supports any provider exposing an OpenAI-compatible Chat Completions endpoint. The adapter uses only Python's standard library and is disabled by default.

## Environment variables

Set these in the runtime environment or your private deployment secrets. Never commit API keys, .env files, or tokens.

- NOKTEBIN_LLM_API_KEY — provider API key. Its presence enables model-backed drafting.
- NOKTEBIN_LLM_MODEL — exact model identifier required by the provider.
- NOKTEBIN_LLM_BASE_URL — optional API root; defaults to https://api.openai.com/v1.

The endpoint must use HTTPS. HTTP is accepted only for localhost development.

## Behavior

When no API key is configured, the six deterministic draft agents run as before. When configured, each stage makes one model request and passes its own input plus all upstream outputs to the model. The model must return a JSON object containing the revised payload only. The pipeline preserves the outer agent envelope and forces status=draft and requires_human_review=true.

Provider/network/response errors stop the run with a clear error; the system does not silently label deterministic output as AI-generated. No provider has been selected or configured in the repository. Costs depend on the chosen model and the six sequential requests.

## Local setup

Example for a compatible provider (replace placeholders locally; do not paste secrets into chat or source control):

    export NOKTEBIN_LLM_API_KEY="your-secret"
    export NOKTEBIN_LLM_MODEL="your-model-id"
    export NOKTEBIN_LLM_BASE_URL="https://provider.example/v1"
    python tools/run_pipeline.py examples/brief.example.json output.json

On Windows, use the platform's environment-variable settings instead of export.

## Limitations

This adapter does not provide web search, source verification, YouTube Analytics, or publishing. A language model can still make mistakes; factual claims and financial content require independent source checks and human approval.
