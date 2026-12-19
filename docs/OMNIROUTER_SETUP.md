# OmniRouter connection

This repository can send the six specialist-agent stages through an OpenAI-compatible gateway such as OmniRouter. The stages are orchestrated by `tools/pipeline.py`: viral research, script, package, plan, audit, and SEO run in sequence, and each later stage receives the earlier outputs. The gateway supplies model inference; it does not itself coordinate agents.

## GitHub configuration

In the repository's **Settings → Secrets and variables → Actions**, configure:

- Secret `NOKTEBIN_LLM_API_KEY`: the API key accepted by your OmniRouter gateway.
- Variable `NOKTEBIN_LLM_MODEL`: the exact model identifier exposed by the gateway.
- Variable `NOKTEBIN_LLM_BASE_URL`: the HTTPS OpenAI-compatible API root. It must be the root before `/chat/completions`, not the full completion URL.

Do not put credentials in workflow inputs, source files, commits, or chat messages. The repository code never prints the key.

## Verify the connection

1. This workflow is currently on the draft feature branch. It will appear under **Actions → OmniRouter Connection Smoke Test** only after the PR is approved and merged into the default branch.
2. After it becomes available, select **Run workflow**.
3. The test makes exactly one small Chat Completions request. It does not run the six-agent pipeline or create a video.
4. A successful run confirms that GitHub Actions can reach the configured endpoint and that it accepts the OpenAI Chat Completions request format.

This is a live model request and may consume provider quota or incur charges. Run it only after confirming the selected model and provider's pricing. The test is manual-only and is not triggered by pushes or pull requests. The draft PR has not been merged, so no connectivity result exists yet.

## Run the six-agent pipeline

The existing **Noktebin Research Run** workflow already passes the same three settings to `tools/run_pipeline.py`. Its run summary reports whether the model was actually enabled. If the gateway request fails, the pipeline records a sanitized fallback reason and continues with deterministic agents; it does not claim that external-model inference succeeded.

## Important boundaries

- OmniRouter is a model/provider gateway, not an agent orchestrator.
- Agent handoffs remain sequential and are implemented in `tools/pipeline.py`.
- The current video-render workflow in `nooktebin-studio` does not call OmniRouter.
- A successful smoke test proves connectivity and API compatibility, not the quality of agent outputs.
- No credentials or repository settings are created or changed by this documentation/workflow change.
