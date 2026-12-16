---
name: skill-orchestrator
description: Load and record required production skills before a media task.
---
# Skill Orchestrator

1. Classify the task and resolve its version-controlled profile.
2. Load every required skill in full and calculate a SHA-256 digest.
3. Stop as BLOCKED if a required skill is missing, empty, or malformed.
4. Record skill IDs, paths, digests, and load status in the run report.
5. Re-run selection when work moves between research, design, voice, rendering, and QA.
6. Never claim a skill was executed solely because its file exists.

Missing mandatory skills block production promotion. Human approval remains mandatory.
