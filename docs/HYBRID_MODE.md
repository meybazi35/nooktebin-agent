# Automatic Hybrid Intelligence

The pipeline now uses a failover policy instead of stopping when an external
provider is unavailable.

## Runtime policy

1. If an LLM API key and model are configured, each specialist agent may ask
   that external model to improve its draft.
2. If the provider rejects a request, becomes unreachable, or has invalid
   configuration, the pipeline records a sanitized fallback event and stops
   making further LLM calls for that run.
3. The current six deterministic agents continue in their normal sequence and
   consume one another's outputs.
4. Live search is independent. If search is configured but unavailable, the
   pipeline continues without live search.
5. The final JSON reports `execution_mode`, provider configuration, search
   status, and fallback events. Credentials and raw provider responses are
   never included.
6. Human review remains mandatory; publication is never approved automatically.

## Important limitation

The offline path currently uses the repository's deterministic, rule-based
agent implementations. It does **not** load or run a local language model and
does not provide the same open-ended reasoning as a hosted LLM. It can complete
the workflow and produce structured drafts without a token, but current facts,
trends, and unsupported claims must remain marked for verification.

A true local-model fallback requires installing and operating a local inference
runtime/model on a device or server with enough memory and compute. That is a
separate capability and is not silently assumed by this change.

## Output modes

- `hybrid_external_model`: external model calls remained available.
- `offline_fallback`: an external service was configured but failed; internal
  deterministic agents completed the run.
- `offline_native`: no external model was configured; internal deterministic
  agents completed the run.
