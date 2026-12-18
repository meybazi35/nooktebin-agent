# Implementation status

## Foundation
- [x] Confirmed private repository and `main` branch.
- [x] Added project overview and repository isolation policy.
- [x] Added Persian-first editorial workflow and 11 skill guide entry points.
- [x] Added six separate executable agent modules: viral, script, package, plan, audit, SEO.
- [x] Added shared validation/output contract and six-agent orchestration pipeline.
- [x] Added command-line runner and example JSON brief.
- [x] Added standard-library tests for each agent, pipeline ordering, validation, and CLI.
- [x] Added optional provider-neutral OpenAI-compatible LLM adapter.
- [x] Added source metadata normalization and claim-to-source traceability for `yt-viral`.
- [x] Added explicit fact/analysis/hypothesis labels and human-review statuses.
- [x] Added optional Brave Search adapter, disabled unless a separate search API key is configured.
- [x] Connected search results to the `yt-viral` brief and downstream script handoff.
- [x] Added tests for search parsing, configuration validation, error handling, and pipeline integration.
- [x] Added manual GitHub Actions workflow for phone-friendly research runs and artifact output.
- [ ] Configure a real search provider key and run a live controlled search test.
- [ ] Configure a real LLM provider and run a controlled end-to-end model test.
- [ ] Verify the latest CI run for the search integration commits.
- [ ] Add source credibility and claim-support review beyond structural validation.
- [ ] Add real YouTube Analytics integration (requires explicit setup and permissions).\n- [x] Add a visual production sub-pipeline connected to the six-agent editorial output.\n- [x] Add art-direction, four-panel storyboard, and visual-prompt specialist modules with sequential handoffs.\n- [x] Add optional Hugging Face ZeroGPU generation step to the promo workflow; requires `HF_TOKEN` and explicit manual approval.\n- [ ] Add model-backed autonomous reasoning to the three visual specialists.\n- [ ] Add semantic image QC using a vision model and human review.

## Capability boundary
The optional Brave adapter performs a live search request and stores returned result metadata/snippets. It does not open pages, verify publisher identity, assess source credibility, or prove that a result supports a claim. The manual workflow can run from GitHub Actions but requires the user to configure secrets for live search or model drafting. Human review remains mandatory, and publishing is not automated.
