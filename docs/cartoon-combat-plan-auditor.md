# Cartoon Combat Shot-Plan Auditor

`tools/cartoon_combat_plan_auditor.py` checks the structure of a compiled shot prompt plan before it is handed to a downstream renderer.

## Checks
- Shot ordering and previous-shot continuity references.
- Opening staging guidance and inter-shot continuity instructions.
- Positive durations, non-negative start times, overlaps and timeline gaps.
- Character cast structure, unique archetypes per shot, locked palettes and team screen sides.
- Finisher allowlist and presence of the finisher character in the relevant shot.
- Presence of production prompts and negative prompts.

## Status meanings
- `structurally_valid`: no structural errors or warnings were found.
- `needs_review`: no blocking errors, but warnings need human attention.
- `blocked`: one or more structural errors were found.

This is deterministic structural validation only. It does not inspect rendered images/video, judge choreography, verify semantic continuity, or measure animation quality. It never renders or publishes media. Human review remains required.
