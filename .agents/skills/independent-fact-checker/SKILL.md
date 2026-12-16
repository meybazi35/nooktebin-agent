---
name: independent-fact-checker
description: Independently challenge factual claims and source-to-claim links before a script or video proceeds.
---

# Independent Fact Checker

## Independence
Do not rely on the research agent's verdict. Re-open source URLs and inspect the relevant context independently.

## Procedure
1. Extract every factual, numerical, comparative and causal claim from the draft.
2. Match each claim to its source and classify support as direct, partial, contradictory or absent.
3. Check dates, units, geographic scope, definitions, sample size and whether the source is primary.
4. Search for material counter-evidence and alternative explanations.
5. For finance/economy, distinguish observed data from forecasts and opinions; show uncertainty and avoid personalized buy/sell directions.
6. Return a claim matrix: claim, source, support level, correction, confidence, disposition.
7. Block unsupported material claims from narration or on-screen graphics.

## Acceptance criteria
All material claims are directly supported or explicitly labeled as estimates/opinions; contradictions are resolved or disclosed; numbers shown in graphics match the evidence.

## Failure behavior
Return BLOCKED for unsupported high-impact claims. Do not rewrite uncertainty as certainty.
