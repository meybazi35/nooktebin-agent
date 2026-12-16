---
name: read-the-damn-docs
description: Consult authoritative, version-matched documentation before using unfamiliar libraries, APIs, frameworks, SDKs, or tools. Use before implementation when correctness depends on external technical behavior.
---

# Read the Damn Docs — Noktebin

## Core rule

**Do not guess an API when authoritative documentation can be checked.** Before implementing or changing code that depends on a library, framework, SDK, API, CLI, or external service, find and read the relevant documentation for the version actually used by the project.

## Required workflow

1. **Identify the dependency**
   - Read the repository's package manifests, lockfiles, runtime versions, and existing usage.
   - Determine the exact library/tool and version. Do not assume the latest version is installed.

2. **Find authoritative sources**
   - Prefer official documentation, official API references, release notes, migration guides, and source repositories maintained by the project.
   - Use examples from the same major/minor version where possible.
   - Treat blog posts, forum answers, generated summaries, and model memory as secondary evidence only.

3. **Read the relevant sections**
   - Check the exact method, arguments, return values, defaults, error behavior, authentication, rate limits, and compatibility requirements involved.
   - For breaking changes, inspect migration notes and changelogs.
   - For uncertain behavior, inspect the implementation or official examples rather than extrapolating.

4. **Map docs to the proposed change**
   - Record the relevant documented behavior and its source.
   - Compare it with the current code and identify the precise mismatch.
   - If the documentation is ambiguous or unavailable, state the uncertainty and run a minimal isolated probe. Do not fabricate certainty.

5. **Implement and verify**
   - Make the smallest change consistent with the documented API.
   - Add or update a focused test that exercises the documented behavior.
   - Run relevant tests, type checks, and builds.
   - Verify runtime behavior and inspect generated artifacts where applicable.

## Noktebin-specific rules

- For Remotion, React, Three.js, React Three Fiber, Edge TTS, Python packages, GitHub Actions, and OpenCut, verify the installed version before using documentation.
- Do not replace Remotion with OpenCut or alter the production architecture as a side effect of documentation research.
- Firecrawl remains optional; absence of credentials must not break the free production path.
- Do not introduce paid APIs, paid plans, or metered services without explicit user approval.
- Never expose secrets while inspecting configuration or logs.
- Do not merge draft PRs, publish, or deploy without explicit human approval.

## Evidence and reporting

For each material documentation-dependent change, report:
- Dependency/tool and exact version checked.
- Official documentation or source consulted.
- Relevant behavior confirmed.
- Code/tests changed and verification results.
- Remaining uncertainty or version mismatch.

A documentation link alone is not proof that the implementation is correct. Pair documentation with tests and runtime evidence.

## Relationship to other Noktebin skills

- **Read the Damn Docs:** establish the correct documented behavior.
- **Systematic Debugging:** reproduce and isolate the root cause.
- **Agent Watchdog:** independently audit implementation and agent claims.
- **Verification Before Completion:** require fresh evidence before declaring completion.

Use this skill before implementation, then apply debugging, watchdog review, and final verification when the change is important.
