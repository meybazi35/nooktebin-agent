# Nooktebin Agent

A standalone, Persian-first content-planning and YouTube workflow toolkit for **Noktebin**.

This repository is intentionally independent. It does not import, modify, or trigger workflows in `nooktebin-studio`, `nooktebin-voice`, or `openmotion`.

## Scope

This project starts with 11 focused skill guides:
- `yt-script` — script and hook development
- `yt-package` — title and thumbnail pairing
- `yt-edit` — transcript-based edit notes
- `yt-comment` — comment triage and reply drafts
- `yt-plan` — realistic publishing calendar
- `yt-viral` — public niche research and outlier comparison
- `yt-retention` — audience-retention analysis
- `yt-shorts` — short-form segment selection
- `yt-seo` — descriptions and search phrasing
- `yt-chapters` — timestamped chapters
- `yt-audit` — channel review and prioritized next action

The guides are adapted for Persian-language technology, consumer education, and economic explainers. They are workflow instructions, not autonomous agents. No content is published automatically.

## Safety and editorial rules

1. Verify current facts before scripting technology, finance, prices, policy, or breaking news.
2. Distinguish confirmed facts, estimates, opinions, and hypotheses.
3. Never invent statistics, quotations, sources, or analytics.
4. For financial topics, explain uncertainty and avoid personalized investment instructions.
5. Draft only. A human reviews and approves every script, reply, title, and upload.
6. Do not request or store account passwords, OAuth tokens, or private credentials in this repository.

## Repository isolation

- No submodules or dependencies on the other Nooktebin repositories.
- No cross-repository GitHub Actions permissions.
- No secrets are required for the initial local toolkit.
- All work stays inside this repository.

## Quick start

Read `docs/WORKFLOW.md`, then choose a guide under `skills/`.
The initial Python utilities use only the Python standard library.

## Status

Scaffold created. The skill guides and starter utilities are being developed incrementally; check `docs/STATUS.md` for what is implemented and tested.
