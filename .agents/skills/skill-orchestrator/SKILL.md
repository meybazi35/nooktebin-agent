---
name: skill-orchestrator
description: Select, load, verify and record required skills before an agent performs a task. Use at every task boundary and whenever the task type changes.
---

# Skill Orchestrator

## Required procedure
1. Classify the task using the explicit task type; never infer that a skill ran merely because its file exists.
2. Resolve the required skill IDs from the version-controlled skill profile registry.
3. Load each required SKILL.md in full. If any required file is missing, malformed, or unreadable, stop the task as BLOCKED.
4. Record each loaded skill ID, version/revision, path, and SHA-256 digest in the execution trace.
5. Check each skill's prerequisites and required tools. Do not claim a capability when its tool is unavailable.
6. Re-run selection when the task changes (for example, research -> scripting -> rendering -> audio QA).
7. Before handoff, verify that all required skills were loaded and their evidence requirements were met.

## Evidence contract
A skill is considered executed only when the trace contains: skill ID, load result, procedure steps completed, evidence references, outcome, and any skipped step with reason.

## Failure behavior
Missing required skill, failed load, or missing evidence means BLOCKED. Never silently downgrade a mandatory skill to optional.
