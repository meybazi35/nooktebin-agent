# Knowledge Correction & Learning Loop

## Flow
1. The Knowledge Auditor emits a finding with a stable rule ID, severity and evidence.
2. \`propose_correction\` accepts only a rule that exists in that audit report and has status \`fail\`.
3. The candidate waits for a named human reviewer. No model or agent can self-approve.
4. \`review_correction\` records an explicit approve/reject decision. Approval creates a semantic-version patch proposal and a required regression-test description.
5. \`build_learning_record\` emits a review event suitable for a separate append-only audit log.

## Safety invariants
- No automatic edits to knowledge packs, source files, or repository branches.
- No automatic commits, merges, or version bumps in the canonical knowledge registry.
- A rejected candidate cannot produce a change proposal.
- Only a reviewed candidate can become a learning record.
- Approved proposals still require a maintainer to review the exact diff and run tests.
- A candidate cannot be reviewed twice.
- Version strings must be MAJOR.MINOR.PATCH.

## Why this is a learning loop
The system captures repeated failure patterns, turns them into reviewed candidate corrections, and requires a regression test for the approved rule. Once a maintainer implements and merges the corresponding knowledge update, future audits can detect regressions against the new rule/version. This version prepares and governs that process; it does not yet write or merge the canonical knowledge update.

## Cost
Entirely deterministic and offline. No LLM, vision, audio, image generation, network call, or paid provider is invoked by this module.
