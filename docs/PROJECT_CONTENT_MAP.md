# Repository Content Map — MeelliToon and Noktebin

This file is the navigation index for ALL agents. Read it before searching, creating, editing, moving, or selecting content. MeelliToon and Noktebin are independent projects. Never mix their scripts, brand elements, editorial content, or publishing data.

## Mandatory project routing
- MeelliToon / children's animation → ONLY `assets/meellitoon/` and `data/meellitoon/`.
- Noktebin / research, news, explainers, editorial work → ONLY `assets/noktebin/` and `data/noktebin/`.
- Shared orchestration code, skills, tests → `tools/`, `skills/`, `tests/`, `.github/`.
- The existing Ninja visual library at `assets/visual-library/ninja/Noktebin_Ninja_Visual_Asset_Library/` is a SOURCE/REFERENCE COLLECTION, not a Noktebin brand asset collection. Ninja stickers or characters intended for MeelliToon must be reviewed, adapted to MeelliToon's art direction, approved by the owner, and then stored/indexed under MeelliToon. Do not silently relocate or overwrite the original library.

## MeelliToon — children's animation
### Reusable media
- `assets/meellitoon/brand/`: official logo, wordmark, brand-safe-area guides.
- `assets/meellitoon/characters/core-cast/`: canonical character references.
- `assets/meellitoon/characters/expressions/`: expression sheets.
- `assets/meellitoon/characters/poses/`: reusable poses and action sheets.
- `assets/meellitoon/backgrounds/`: reusable environments and 3D-looking sets.
- `assets/meellitoon/props/`: recurring objects, ninja props, weapons as fictional cartoon props, and scene objects.
- `assets/meellitoon/storyboards/`: approved storyboard images.
- `assets/meellitoon/thumbnails/`: thumbnail artwork and layouts.
- `assets/meellitoon/generated/`: generated drafts awaiting review.
- Suggested future subfolders: `assets/meellitoon/effects/` for reusable VFX overlays; `assets/meellitoon/ninja/` for owner-approved ninja character/sticker adaptations. Create them only when assets are ready to be added.

### Structured content
- `data/meellitoon/ideas/`: ideas and episode concepts.
- `data/meellitoon/scripts/`: scripts and dialogue.
- `data/meellitoon/storyboards/`: shot-by-shot storyboards and scene breakdowns.
- `data/meellitoon/prompts/`: image/video/design prompts.
- `data/meellitoon/publishing/`: titles, descriptions, captions, hashtags, and release metadata.
- `data/meellitoon/character-bible.md`: character identity and consistency rules.
- `data/meellitoon/asset-manifest.csv`: index of reusable assets and approval state.
- `data/meellitoon/production-standards.md`: output, style, and QC rules.
- `data/meellitoon/visual-asset-generation-queue.md`: ordered asset backlog.

### MeelliToon visual direction — 2D characters in 3D worlds
- Main characters and combatants remain clearly designed 2D/cel-shaded cartoon figures.
- Environments, arenas, backgrounds, props, and spatial staging may have a polished 3D look.
- Aim for a coherent hybrid 2.5D / 2D-on-3D visual language; do not turn the characters into generic full-3D models.
- Use cinematic, readable lighting: character contact shadows, cast shadows, rim light, controlled glow, and directional light.
- Action VFX may include stylized sword trails, edge glow, impact flashes, sparks, dust, energy bursts, and restrained camera shake. Effects must clarify the action and remain readable on mobile.
- Ninja stickers/reference art may inform MeelliToon only after rights/provenance checks and owner approval. Adapt their finish and compositing to the MeelliToon world; preserve the original source collection.
- Default social composition is vertical 9:16. Preserve character identity and the official logo. No Persian text/subtitles in generated artwork unless requested. Video prompts default to dialogue and sound effects only; no generated background music unless requested.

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
- `data/noktebin/scripts/`: narration, editorial scripts, explainers.
- `data/noktebin/storyboards/`: scenes, shot lists, visual plans.
- `data/noktebin/prompts/`: image/video/design prompts.
- `data/noktebin/publishing/`: titles, descriptions, captions, hashtags, platform metadata.
- `data/noktebin/analytics/`: performance, audience, and experiment records.
- `data/noktebin/archive/`: superseded or completed material retained for traceability.
- `data/noktebin/editorial-visual-guidelines.md`: editorial motion-design and visual rules.
- `data/noktebin/research-record-template.md`: standard research record.
- `data/noktebin/asset-manifest.csv`: index of reusable media and rights status.
- `data/noktebin/visual-asset-generation-queue.md`: ordered visual backlog.

### Noktebin visual direction — premium dynamic motion graphics
- Build polished editorial motion design, not static slides with simple transitions.
- Use layered compositions, depth, parallax, purposeful camera moves, kinetic typography, animated diagrams, timelines, maps, and data visualizations.
- Use refined transitions, light/depth accents, particles, and 2.5D/3D elements selectively to improve comprehension.
- Keep a clear information hierarchy, mobile legibility, deliberate rhythm, and restrained visual effects.
- Every factual chart must retain its dataset/source trail. Clearly distinguish verified facts, estimates, interpretation, and uncertainty.
- External media must include attribution and rights status. AI-generated illustrations must never be presented as documentary evidence.
- Do not invent the final logo, palette, or typography before owner approval.

## Where each agent should work
- Research agent: Noktebin `data/noktebin/research/`; MeelliToon idea research → `data/meellitoon/ideas/`.
- Script/story agent: project-specific `scripts/` and `ideas/`; storyboards → project-specific `storyboards/`.
- Prompt agent: project-specific `prompts/`; reference canonical assets by path/asset_id.
- Image/design/VFX agent: project-specific asset folders; drafts under `assets/<project>/generated/`; never overwrite canonical assets.
- Video/motion-design agent: use approved assets in the relevant project root and save plans under matching `data/<project>/`.
- Publishing agent: only `data/<project>/publishing/`.
- Analytics agent: `data/noktebin/analytics/`; MeelliToon analytics under `data/meellitoon/publishing/analytics/` unless a dedicated folder is approved.
- QA agent: check project routing, manifest entry, source/rights, version, visual consistency, factual integrity, and human approval state.

## Asset lifecycle and naming
Use `PLANNED → ACQUIRED_OR_CREATED_DRAFT → QC_REVIEW → APPROVED → CANONICAL`. Only the owner/human reviewer can approve. Agents must not self-approve.
Use stable IDs and versioned filenames, e.g. `MT_CHAR_FOX_FRONT_9x16_v001.png`, `MT_VFX_SWORD_TRAIL_v001.png`, and `NK_MG_EDITORIAL_OPENER_9x16_v001.mp4`.
Record every reusable asset in its project's `asset-manifest.csv`: asset_id, path, source/method, creator, license/rights, version, dimensions/duration, file size, checksum when available, and review status.

## Before every task
1. Read root `AGENTS.md` and this map.
2. Identify the project; if ambiguous, ask.
3. Search the relevant manifest and approved library before acquiring or creating assets.
4. Reuse approved assets first. Acquire/create only missing items.
5. Check license, attribution, provenance, and permitted use for external media.
6. Never mix project folders or silently overwrite an asset.
7. Keep drafts separate from approved/canonical assets.
8. Report exact paths, sources, rights status, and missing inputs.
