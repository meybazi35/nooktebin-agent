---
name: systematic-debugging
description: Investigate bugs, failing tests, incorrect media output, and unexpected behavior by proving the root cause before making a fix.
---

# Systematic Debugging — Noktebin

Use this workflow whenever a bug, failed test, incorrect duration, broken render, audio/video mismatch, or unexpected agent result is reported. The goal is to replace guesswork with reproducible evidence.

## Non-negotiable rule

Do not change code until the problem has been reproduced (or the inability to reproduce it is documented), evidence has been gathered, and a root-cause hypothesis has been tested.

## Phase 1 — Define and reproduce

1. Record the expected behavior and the observed behavior separately.
2. Capture the complete error, relevant logs, run ID, commit SHA, environment, and input parameters.
3. Reproduce the issue at least once; try a second run for intermittent failures.
4. Identify when it began and inspect recent commits, diffs, dependency changes, and workflow configuration.
5. If it cannot be reproduced, do not invent a fix. State what evidence is missing and collect a bounded diagnostic sample.

For multi-stage pipelines, inspect each boundary: workflow input → environment variables → agent output → props/JSON → renderer arguments → encoded MP4 → uploaded artifact. Record what enters and leaves each stage. Do not expose secret values; only report whether required secrets are present.

## Phase 2 — Compare working and failing cases

1. Find the closest known-good run, file, or code path.
2. Compare inputs, props, frame counts, duration, frame rate, dependencies, environment, and timing.
3. List the meaningful differences before choosing a cause.
4. Trace incorrect values backward to the first point where they diverge.

## Phase 3 — Test one hypothesis

1. State one falsifiable hypothesis: "The output is 45 seconds because the composition metadata is overriding the requested duration."
2. List at least one plausible alternative.
3. Predict what evidence each hypothesis would produce.
4. Run the smallest read-only probe or isolated test that distinguishes them.
5. Change only one variable per hypothesis test. If evidence contradicts the hypothesis, discard it.

## Phase 4 — Fix and verify

1. Add a regression test that fails on the original defect.
2. Apply one minimal root-cause fix; avoid unrelated refactors.
3. Re-run the reproduction and regression test.
4. Run the relevant broader test suite and compare against the known-good case.
5. Inspect the resulting artifact, not just the command exit code or CI badge.
6. Remove temporary diagnostic instrumentation unless it is intentionally retained and documented.

For media defects, verify the actual MP4 duration, dimensions, frame rate, audio stream, and—where tools permit—representative frames and audio/video synchronization. For a 15-second Noktebin video at 30 fps, the target is 450 frames and a measured duration within one frame of 15 seconds. Do not infer success from a configured duration alone.

## Stop conditions

- After three unsuccessful root-cause fix attempts, stop and request an architecture review instead of trying a fourth speculative patch.
- Stop before changes that require paid APIs, new credentials, destructive operations, publishing, or merging a protected/draft branch without approval.
- Never alter Remotion/OpenCut roles as part of debugging unless the user explicitly approves an architecture change.
- Never claim the bug is fixed until the regression test and relevant artifact checks pass.

## Required report

Return:
- Expected vs observed behavior.
- Reproduction status and evidence references.
- Root-cause hypothesis and what confirmed or disproved it.
- Minimal change made (or why no change was made).
- Tests and artifact checks with actual results.
- Remaining unknowns and next action.

## Relationship to Agent Watchdog

Systematic Debugging finds and verifies the cause of a defect. Agent Watchdog independently audits whether the agent's work and its completion claims are supported by evidence. Use both for important production failures: debug first, then watchdog audits the fix and final artifact.
