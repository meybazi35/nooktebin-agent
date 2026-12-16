# Agent Watchdog for Noktebin

The repository includes an Agent Watchdog skill at
`.agents/skills/agent-watchdog/SKILL.md`.

It provides an independent audit procedure for agent work, GitHub Actions,
production changes, and rendered MP4 artifacts. It is intended for invocation
from a compatible agent environment (such as Codex); it is not a continuously
running service and does not create a new background agent by itself.

## How to use

Invoke the skill when asking for an independent review, for example:

- "Use agent-watchdog to audit the latest 15-second production run."
- "Watch this PR and report when it is complete."
- "Compare the renderer agent's changes with the actual MP4 output."

The skill enforces Noktebin's production safeguards: no paid API without
permission, no automatic publishing, Remotion remains the primary renderer,
OpenCut stays supplementary, Firecrawl remains optional/fail-open, and draft
changes are not merged without human approval.

For a 15-second deliverable, the watchdog checks the actual MP4 duration,
1080x1920 dimensions, 30 fps, audio presence, scene distinction, repetition,
and audio/video alignment. Any unavailable check must be reported as
unverified rather than assumed successful.
