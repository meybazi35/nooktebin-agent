---
name: verification-before-completion
description: Use before claiming any task, fix, build, test, or generated video is complete. Require fresh, direct evidence before reporting success.
---

# Verification Before Completion — Noktebin

## Core rule

**Evidence before claims. No completion claim without fresh verification evidence.**

A code change, agent report, green partial check, or configured output value is not proof that the requested result works.

## Verification gate

Before stating that work is complete, fixed, successful, or ready:

1. **Identify** the exact observable claim and the command or artifact that can prove it.
2. **Run** the complete, relevant verification freshly against the current commit and inputs.
3. **Read** the complete output, exit code, failures, skipped checks, and warnings.
4. **Inspect** the resulting artifact where the claim concerns generated output.
5. **Compare** the evidence against each user requirement.
6. **Report** only what the evidence supports; explicitly label everything else pending or unverified.

If a check cannot be run, say so plainly and do not imply success.

## Evidence standards

| Claim | Required evidence | Not sufficient |
|---|---|---|
| Tests pass | Fresh test output and zero failures | Previous run or agent assertion |
| Build succeeds | Full build command exits successfully | Type-check or lint alone |
| Bug fixed | Reproduction/regression test passes on current code | Code was edited |
| Agent completed task | Diff, required outputs, and independent verification | Agent says "done" |
| Video is 15 seconds | Probe actual MP4 container duration | Composition prop says 15 |
| Video is valid | Actual MP4 stream metadata and decodable media | File exists or upload succeeded |
| Audio is present | Audio stream probe and playback/listening check | Audio-generation step succeeded |
| Scenes are distinct | Inspect representative frames or full video | Five scene labels in JSON |
| Ready to publish | All acceptance criteria checked and human approval | CI green |

## Noktebin media verification

For a 15-second vertical output, verify the actual delivered MP4:
- Container duration is 15 seconds within one frame at 30 fps.
- Video is 1080x1920 at 30 fps and decodes successfully.
- Audio stream exists; listen to confirm intelligibility and no clipping or silence.
- Narration and sound effects align with intended scene beats.
- Five scenes are visually distinct; no unintended repeated stills, frozen sections, blank frames, or abrupt transitions.
- Music does not mask speech.
- Artifact uploaded is the same file that was inspected.

If frame-level or listening inspection is unavailable, mark those criteria **unverified**. Do not infer them from workflow logs.

## Agent and repository verification

- Inspect the current diff and target branch before commit or PR.
- Run relevant tests after the final change, not only before it.
- Confirm the workflow run refers to the intended commit SHA.
- Check every job and step, including skipped and cancelled steps.
- Confirm artifact names and download references before sharing them.
- Never merge a draft PR, publish automatically, or incur paid service costs without explicit user approval.

## Stop conditions

Stop and report a blocker when required evidence is inaccessible, the workflow is still running, credentials or paid services are required, or a verification step could cause destructive changes.

## Required status language

Use precise states:
- **Verified:** fresh evidence directly confirms the criterion.
- **Failed:** fresh evidence shows the criterion was not met.
- **Running:** the relevant process has not finished.
- **Unverified:** evidence is unavailable or incomplete.
- **Blocked:** a concrete dependency prevents verification.

Do not use "done", "fixed", "successful", "ready", or equivalent language for unverified work.

## Relationship to companion skills

- **Systematic Debugging** reproduces defects and proves root causes before changing code.
- **Agent Watchdog** independently audits another agent's work and evidence.
- **Verification Before Completion** enforces the final evidence gate before any completion claim.

Use all three for important production fixes: diagnose, audit, then verify the actual deliverable.
