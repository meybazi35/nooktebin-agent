# Noktebin Skill Catalog — v1

This catalog separates skill availability from skill execution. A skill is not active merely because its file exists.

## Skill profiles

| Task type | Required skills |
|---|---|
| research | skill-orchestrator, research-source-verification, independent-fact-checker |
| editorial | skill-orchestrator, independent-fact-checker, systematic-debugging, agent-watchdog, verification-before-completion |
| motion-design | skill-orchestrator, motion-design-director, independent-video-qa, verification-before-completion |
| Persian-audio | skill-orchestrator, persian-audio-qa, independent-video-qa, verification-before-completion |
| video-render | skill-orchestrator, motion-design-director, persian-audio-qa, independent-video-qa, systematic-debugging, agent-watchdog, verification-before-completion |

## Execution truth
- Editorial profiles can be wired into the current six-agent pipeline.
- Motion-design, Persian-audio and video-render profiles are definitions for the media pipeline; they are not considered active until the renderer/audio workflow explicitly invokes the registry and records their traces.
- Every skill must be versioned, loaded from this repository, and represented in the execution trace.
- Missing mandatory skills fail closed.
- Human review remains mandatory; no skill may approve publication.

## Evidence schema
Each skill trace should record: `skill_id`, `skill_path`, `content_sha256`, `loaded_at`, `steps_completed`, `evidence_refs`, `status`, and `blockers`.
