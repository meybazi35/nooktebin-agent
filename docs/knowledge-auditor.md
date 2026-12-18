# Knowledge Auditor

## Purpose
Independently inspect agent outputs against measurable knowledge and contract rules. Governance verifies that required knowledge was supplied and acknowledged; the auditor checks selected properties of the resulting output.

## Audit layers
1. Receipt and required-version validation through the governance engine.
2. Deterministic output checks: required fields, storyboard panel count/layout, unique beats, non-empty prompt, exact user-approved values and explicit project constraints.
3. Semantic review status: explicitly marked not performed unless a separately opted-in vision/audio reviewer is run.
4. Human review for story fidelity, character appearance, camera execution, motion quality, pronunciation and mix.
5. Human-approved correction candidate: creates a reviewable record only. It never silently edits a knowledge pack or changes its version.

## Decisions
- blocked: a critical structural or explicit constraint failed.
- review: an uncertain or warning finding needs inspection.
- deterministic_checks_passed: all checks this auditor can measure passed. This is not semantic or creative-quality approval.

Every finding includes a rule ID, status, severity, evidence, confidence and method. The auditor must not infer that a visual property is correct from text-only JSON.

## Safety and cost
The deterministic auditor is offline and free. It does not call an LLM, upload assets, generate images, or spend provider credits. Optional semantic vision/audio QC remains separate and requires explicit opt-in where it may incur charges.

## Correction loop
A correction candidate can be created only with explicit human approval. The candidate remains pending maintainer review; maintainers then decide whether to update the relevant versioned knowledge source and add a regression test.
