---
name: frontend-design
description: Design and implement polished, distinctive, responsive frontend interfaces for Noktebin dashboards and internal production tools. Use when building or improving UI, not for rendering the videos themselves.
---

# Frontend Design — Noktebin

Create production-quality interfaces with a clear visual concept, strong hierarchy, and careful responsive behavior. Avoid generic AI-generated dashboard aesthetics.

## First establish the interface brief

Before implementation, identify:
- The user and primary task the screen must support.
- The most important action and information hierarchy.
- Target devices; Noktebin operators primarily use Android/mobile, so mobile is a first-class target.
- Existing brand assets, typography, colors, and component conventions. Reuse existing project conventions where appropriate; do not invent a new brand identity without approval.
- Accessibility, loading, empty, error, success, and disabled states.

If a critical product decision is missing, choose a conservative reversible default and document it. Do not silently add product features.

## Visual direction

- Choose a coherent visual direction appropriate to Noktebin: editorial technology, precise production tooling, calm and trustworthy.
- Use intentional typography, spacing, alignment, contrast, and restrained color.
- Establish a small design-token system for colors, spacing, radii, type scale, and elevation.
- Use a consistent icon family and meaningful icon labels; do not use emoji as interface icons.
- Avoid excessive gradients, glass effects, oversized empty hero areas, random card grids, and decorative elements that compete with operational data.
- Prefer clear tables/lists, timelines, status indicators, and focused detail panels for production workflows.
- Use real product data where available; never fabricate metrics, agent status, or success indicators.

## Interaction and responsive behavior

- Design mobile-first for Android widths, then scale to tablet and desktop.
- Ensure touch targets are comfortably sized and controls have clear labels.
- Support keyboard navigation, visible focus, semantic HTML, sufficient contrast, and accessible names.
- Provide useful loading, empty, error, retry, and confirmation states.
- Avoid destructive actions without confirmation. Make human approval explicit for publishing, merging, and production promotion.
- Do not add automatic publishing or hidden background actions.

## Noktebin dashboard priorities

When asked to design a Noktebin control panel, prioritize:
1. Production run status and progress.
2. Agent roles, current task, and last verified result.
3. Debugging findings and watchdog audit status.
4. Actual video preview and verified media metadata.
5. Human review/approval controls.
6. Run history, logs, and artifact links.

Clearly distinguish **verified**, **running**, **failed**, **unverified**, and **blocked**. Never show a green success state based only on an agent's self-report.

## Implementation quality

- Inspect the existing frontend stack and reuse its framework, routing, styling system, and components.
- Keep components focused and maintainable; avoid unnecessary dependencies.
- Do not rewrite backend, rendering, TTS, or workflow code as part of a frontend task.
- Keep secrets out of client code. Use existing authenticated APIs and permission boundaries.
- Validate responsive layouts and important states at representative viewport sizes.
- Run the project's relevant lint, type-check, tests, and build after changes; report exact evidence.
- Do not claim visual verification if no browser/screenshot inspection was performed.

## Scope and safeguards

- This skill is for dashboards and user interfaces; it does not generate MP4s or replace Remotion.
- Do not replace Remotion with OpenCut or alter the production pipeline.
- Do not introduce paid services, paid assets, or paid APIs without explicit approval.
- Do not merge draft PRs, publish, or deploy without explicit human approval.
- Prefer isolated branches and reviewable pull requests.

## Delivery report

Summarize the implemented screens, responsive behavior, accessibility considerations, changed files, validation results, and any unverified states. Include screenshots or preview links only when they were actually generated and inspected.
