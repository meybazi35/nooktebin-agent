# Repository Content Map — MeelliToon and Noktebin

This file is the navigation index for ALL agents. Read it before searching, creating, editing, moving, or selecting any content. The two projects are independent: never mix their assets, scripts, research, prompts, brand elements, or publishing data.

## Project routing (mandatory)
- If the task names MeelliToon, a children's cartoon, its recurring cast, or its episodes: use ONLY `assets/meellitoon/` and `data/meellitoon/`.
- If the task names Noktebin, research, news, explainers, editorial work, or analysis: use ONLY `assets/noktebin/` and `data/noktebin/`.
- The Ninja visual library is a separate Noktebin asset collection at `assets/visual-library/ninja/Noktebin_Ninja_Visual_Asset_Library/`. Do not treat it as MeelliToon content.
- Shared agent code, skills, tests, and orchestration belong in `tools/`, `skills/`, `tests/`, and `.github/`; do not store project media or editorial content there.

## MeelliToon — children's animation
### Reusable media
- `assets/meellitoon/brand/`: official logo, wordmark, brand-safe-area guides.
- `assets/meellitoon/characters/core-cast/`: canonical character references.
- `assets/meellitoon/characters/expressions/`: expression sheets.
- `assets/meellitoon/characters/poses/`: reusable poses and action sheets.
- `assets/meellitoon/backgrounds/`: reusable story locations.
- `assets/meellitoon/props/`: recurring objects and props.
- `assets/meellitoon/storyboards/`: approved storyboard images.
- `assets/meellitoon/thumbnails/`: thumbnail artwork and layouts.
- `assets/meellitoon/generated/`: generated drafts awaiting review, if present.

### Structured content
- `data/meellitoon/ideas/`: ideas and episode concepts.
- `data/meellitoon/scripts/`: scripts and dialogue.
- `data/meellitoon/storyboards/`: shot-by-shot storyboards and scene breakdowns.
- `data/meellitoon/prompts/`: image/video generation prompts.
- `data/meellitoon/publishing/`: titles, descriptions, captions, hashtags, and release metadata.
- `data/meellitoon/character-bible.md`: character identity and consistency rules.
- `data/meellitoon/asset-manifest.csv`: index of reusable assets and their approval state.
- `data/meellitoon/production-standards.md`: output and QC rules.
- `data/meellitoon/visual-asset-generation-queue.md`: ordered asset backlog.

### MeelliToon content rules
Children ages 3–9; polished bright 2D cartoon style; keep approved character identity stable. Use supplied official logo rather than recreating it. Default social composition is vertical 9:16. Do not put Persian text/subtitles in generated artwork unless requested. For video prompts, default to dialogue and sound effects only; no generated background music unless requested.

## Noktebin — research and editorial media
### Reusable media
- `assets/noktebin/brand/`: approved logo and brand assets.
- `assets/noktebin/templates/`: openers, lower thirds, quote cards, source cards, end cards.
- `assets/noktebin/backgrounds/`: reusable editorial backgrounds.
- `assets/noktebin/icons/`: editorial icon family.
- `assets/noktebin/infographics/`: explanatory diagrams and timelines.
- `assets/noktebin/charts/`: chart templates and rendered charts.
- `assets/noktebin/thumbnails/`: YouTube/Instagram thumbnail assets.
- `assets/noktebin/generated/`: generated illustrative drafts awaiting review.

### Structured content
- `data/noktebin/research/`: research briefs, evidence, sources, fact checks, reports.
- `data/noktebin/scripts/`: narration, editorial scripts, and explainers.
- `data/noktebin/storyboards/`: scenes, shot lists, and visual plans.
- `data/noktebin/prompts/`: image/video/design prompts.
- `data/noktebin/publishing/`: titles, descriptions, captions, hashtags, and platform metadata.
- `data/noktebin/analytics/`: performance, audience, and experiment records.
- `data/noktebin/archive/`: superseded or completed material retained for traceability.
- `data/noktebin/editorial-visual-guidelines.md`: editorial visual rules.
- `data/noktebin/research-record-template.md`: standard research record.
- `data/noktebin/asset-manifest.csv`: index of reusable media and rights status.
- `data/noktebin/visual-asset-generation-queue.md`: ordered visual backlog.

### Noktebin content rules
Evidence-first editorial style. Distinguish verified facts, estimates, analysis, and opinion. Every factual chart must retain its dataset/source trail. External media must include attribution and rights status. AI-generated illustrative images must not be presented as documentary evidence. Do not invent the final logo, palette, or typography before owner approval.

## Where each agent should work
- Research agent: Noktebin `data/noktebin/research/`; MeelliToon idea research goes to `data/meellitoon/ideas/`.
- Script/story agent: project-specific `scripts/` and `ideas/`; storyboards go to project-specific `storyboards/`.
- Prompt agent: project-specific `prompts/`; always reference canonical assets by path/asset_id.
- Image/design agent: save draft media under the matching project's `assets/.../generated/` or appropriate draft subfolder; never overwrite canonical assets.
- Video/production agent: read approved assets from `assets/<project>/`; save production plans and shot lists under matching `data/<project>/`.
- Publishing agent: only `data/<project>/publishing/`.
- Analytics agent: Noktebin `data/noktebin/analytics/`; MeelliToon analytics should be kept in `data/meellitoon/publishing/analytics/` unless a dedicated analytics folder is created.
- QA agent: check correct project path, manifest entry, source/rights, version, visual consistency, and human approval state.

## Asset lifecycle and naming
Use `PLANNED → GENERATED_DRAFT → QC_REVIEW → APPROVED → CANONICAL`. Only the owner/human reviewer can approve. Agents must not mark their own output APPROVED or CANONICAL.
Use stable IDs and versioned filenames, e.g. `MT_CHAR_FOX_FRONT_9x16_v001.png` and `NK_TPL_EDITORIAL_OPENER_9x16_v001.png`. Record every reusable asset in the project's `asset-manifest.csv`, including path, source/method, rights, version, and status.

## Before every task
1. Read root `AGENTS.md` and this map.
2. Identify the project from the task; if ambiguous, ask instead of guessing.
3. Search the manifest and existing approved library before creating anything.
4. Reuse approved assets first. Generate only missing assets.
5. Never mix project folders or silently overwrite an existing asset.
6. Keep draft outputs separate from approved/canonical assets.
7. Report exact file paths used or created and any missing inputs.
