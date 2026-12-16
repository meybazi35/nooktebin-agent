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


## Systematic Debugging

A companion skill is available at
`.agents/skills/systematic-debugging/SKILL.md`. Use it first when a defect
appears: reproduce, gather evidence across pipeline boundaries, compare with a
known-good case, test one root-cause hypothesis at a time, then add a regression
test and verify the actual artifact. Agent Watchdog can then independently audit
the fix and its completion evidence.

Example invocation:
- "Use systematic-debugging to investigate why the requested 15-second render is longer."
- "After the fix, use agent-watchdog to audit the PR and MP4 evidence."

Both are on-demand skills in a compatible agent environment, not always-on
background services. Neither changes the production pipeline merely by being
present in the repository.


## Verification Before Completion

A third companion skill is available at
`.agents/skills/verification-before-completion/SKILL.md`. It requires fresh
verification evidence before any completion or success claim. For video work it
checks the actual MP4 rather than trusting configured duration, workflow inputs,
agent messages, or upload success. It also distinguishes verified, failed,
running, unverified, and blocked states.

Recommended sequence for important production work:
1. Systematic Debugging: reproduce and identify the root cause.
2. Agent Watchdog: independently audit the agent's changes and evidence.
3. Verification Before Completion: check every acceptance criterion against
   fresh tests and the actual deliverable before reporting completion.

All three are on-demand skills in a compatible agent environment; they do not
run continuously or alter the production pipeline merely by being present.


## Frontend Design

A frontend-design skill is available at
`.agents/skills/frontend-design/SKILL.md`. Use it for Noktebin's future
operator dashboard and internal control panels: mobile-first responsive UI,
clear production status, agent/task visibility, verified media preview,
human approval controls, accessibility, and consistent visual design.

This skill does not change video rendering or the production pipeline. It is
invoked on demand in a compatible agent environment and does not create a
dashboard automatically.


## Read the Damn Docs

A documentation-first skill is available at
`.agents/skills/read-the-damn-docs/SKILL.md`. It requires agents to identify
the exact dependency version, consult authoritative version-matched docs, map
documented behavior to the code, and verify changes with focused tests.

Use it before implementing unfamiliar APIs or changing dependency-specific
behavior. It does not add a dependency or change the production pipeline.
