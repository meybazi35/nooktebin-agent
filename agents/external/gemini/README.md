# Gemini External Agent Bridge (Manual, Free-First)

## Status
- Integration mode: manual handoff through the Gemini mobile app and GitHub.
- Cost target: no new paid service or API.
- Automation status: not connected to Gemini; no Gemini API calls are made by this repository.
- Human checkpoint: the user starts Gemini, reviews its outputs, and uploads approved files.
- Safety: use the Google account and Gemini features available under their actual age and region settings. Do not falsify age, region, identity, or account details, and do not bypass restrictions.

## Role
Gemini is an external visual-research and image-generation assistant. It may:
1. Explore visual directions from the supplied character bible.
2. Generate original character reference images when image generation is available in the user's Gemini app.
3. Produce a structured handoff manifest describing each output.
4. Suggest revisions without silently changing locked character identity.

Gemini does not approve its own work, modify canonical character specifications, or merge code into the repository.

## Current four-character canon
- **Ember:** ember-red hood/tunic, orange scarf, gold trim; harmless floating Sunflare Orb.
- **Glacier:** ice-blue hood, white collar, silver-blue trim; rounded floating Frost Prism.
- **Violet:** deep-violet hood/tunic, magenta sash; decorative Echo Ribbon afterimage.
- **Spark:** teal/lime hood/tunic, soft zigzag crest; decorative glowing halo.

All effects are decorative and non-contact. No weapons, realistic combat, injuries, or functional harmful effects.

## Mobile workflow
1. Open the Gemini app and start a fresh chat for the current batch.
2. Paste the task prompt from [TASK_PROMPT.md](TASK_PROMPT.md).
3. Generate one character at a time first. This reduces identity mixing and makes revisions easier.
4. Save the original, full-resolution image to the phone. Prefer PNG and transparent background when supported.
5. Upload approved files to `assets/characters/elemental_team/inbox/` on a dedicated branch, not directly to `main`.
6. Add a completed copy of [handoff-manifest.json](handoff-manifest.json), changing filenames and notes to match the actual uploads.
7. Open a pull request. The project reviewer checks visual consistency, file integrity, licensing/originality, and animation readiness before promoting assets into the canonical library.

GitHub's web upload currently documents a 25 MiB per-file limit and supports uploading multiple files in one operation. If a file exceeds the limit, do not compress it destructively; ask for an alternate export or use an approved large-file workflow.

## Agent contract
- Treat the character bible and locked attributes as authoritative.
- Mark unknowns as `unknown`; never invent a confirmed property.
- Separate observations, suggestions, and changes requested.
- Do not claim that a reference sheet, animation, or QC test exists unless the corresponding artifact is actually attached.
- Preserve source filenames and record provenance.
- Never include API keys, passwords, private tokens, or personal account data in prompts, manifests, commits, or images.

## Quality gate
A reviewer must check:
- Correct character identity and assigned palette.
- Costume, signature effect, silhouette, and face consistency across views.
- Full-body visibility and clean separation of limbs/accessories.
- Front/side/back/three-quarter views are genuinely consistent.
- Transparent background is real transparency if claimed.
- No unwanted text, watermark, extra character, or accidental costume change.
- File opens and has sensible dimensions.
- Asset is original or appropriately licensed.

A failed check returns the asset to `inbox` with a specific correction note. Only reviewed assets may be moved into the canonical character folder.

## Privacy and account safety
Do not make the repository public to simplify uploads. Do not post public Gemini share links for private work. Upload the downloaded file itself to the private repository. Do not share credentials with Gemini or ChatGPT.
