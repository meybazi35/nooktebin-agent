# Implementation status

## Foundation
- [x] Confirmed private repository and `main` branch.
- [x] Added project overview and repository isolation policy.
- [x] Added Persian-first editorial workflow and skill guide entry points.
- [x] Added six executable research/editorial pipeline agents: viral, script, package, plan, audit, SEO.
- [x] Added a 13-role shared-discussion studio with persistent messages and peer context.
- [x] Added optional LangGraph runtime and a human-review gate.
- [x] Added optional provider-neutral OpenAI-compatible LLM adapter.
- [x] Added a keyless GDELT DOC 2.0 news-coverage adapter; it supplies unverified article metadata, not social-platform trends.
- [x] Kept Brave Search as an optional adapter behind an explicit opt-in flag.
- [x] Added provenance-aware resource storage and approval states.
- [x] Added strict multi-project routing for Noktebin and MeelliToon, with separate asset/data roots and fail-closed routing for unfinished pipelines.
- [x] Added fail-closed production-room coordinator: research handoff -> independent idea agent (3 candidates) -> 26 specialist turns across two rounds -> one editor-in-chief synthesis -> human approval draft.
- [x] Added tests for explicit external-usage opt-in, live-search gate, independent idea generation plus 13-role, two-round discussion, final synthesis validation, and no automatic publication.
- [x] Verify the production-room coordinator and two-round studio integration in CI.
- [x] Add an explicit evidence handoff summary separating structural checks from factual verification.
- [x] Add a separate idea-agent stage; final synthesis is restricted to selecting one of its three candidates.
- [x] Added a free, keyless GDELT news-coverage discovery route with a no-topic entry path.
- [ ] Confirm the Gemini model route is eligible for the user's unbilled Free Tier before any live model run.
- [x] Add automatic topic discovery from broad GDELT news-coverage results when no topic is supplied.
- [ ] Add social-platform trend data; GDELT only measures news coverage and does not establish TikTok/Instagram/YouTube popularity.
- [ ] Run one controlled end-to-end live research + studio test after cost and quota confirmation.
- [ ] Complete MeelliToon's downstream workflow with its own roles, creative rules, assets, and production pipeline.
- [ ] Connect motion/video rendering, audio, QC, and deliverable storage.
- [ ] Add Telegram notifications and approval callbacks.
- [ ] Add source credibility and claim-support review beyond structural validation.
- [ ] Add real platform analytics integration only with explicit permissions.

## Capability boundary
The production-room coordinator is code, not proof of a completed live production run. It is scoped to Noktebin in this first iteration. It requires explicit `NOKTEBIN_ALLOW_EXTERNAL_USAGE=true`, at least one source set (GDELT or reviewed user sources), and a configured model provider. Brave calls additionally require `NOKTEBIN_SEARCH_USE_BRAVE=true`. A full run may make up to 34 model calls with a supplied topic, or 35 without one (one additional topic-selection call), plus one keyless GDELT news search; costs and quotas depend on the configured services. No live run has been started by this change. The 13-role room does not by itself prove a factual claim or that a topic is trending. The handoff reports source and claim review counts, but search snippets and sources still need substantive review. The coordinator produces a draft for human approval only; it cannot approve publication, upload, or publish a video. MeelliToon is registered with isolated project paths, but its downstream production workflow and video-rendering studio remain incomplete.
