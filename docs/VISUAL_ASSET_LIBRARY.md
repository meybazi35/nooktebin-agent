# Shared Visual Asset Library

This is the operating contract for Noktebin's reusable visual system.

## Architecture
- `assets/visual-library/STYLE_BIBLE.md`: global visual direction and continuity rules.
- `assets/visual-library/asset-catalog.schema.json`: portable asset metadata contract.
- SQLite Shared Resource Hub: searchable project-scoped and global resource records.
- Agent visual planner: checks approved hub resources across characters, environments, VFX, typography and audio before assets are requested.

## Workflow
1. Parse the script into required characters, locations, visual effects, typography and audio.
2. Search the shared hub for each category. Project assets and global assets are both visible.
3. Reuse only approved matches. Check style compatibility and license metadata.
4. Consolidate missing items into a single asset request package. Include an exact generation brief, dimensions/aspect ratio, format, transparent-background requirement where applicable, character continuity constraints and suggested filename.
5. User supplies or generates missing assets. Register them as `pending_review`.
6. Human reviewer checks source, license, quality and continuity, then approves or rejects.
7. Resume the project. Agents can now use approved resources; never silently promote pending assets.

## Character identity
Recurring characters have stable IDs and versioned master sheets. A change to silhouette, proportions, palette, costume or signature prop requires a new version and human approval. Shot prompts must refer to the same character ID/version.

## Scene-specific environments
Environments are reusable where appropriate, but selection is script-driven. Each shot can use a different camera composition or environment plate while retaining the overall brand language.

## Permissions and safety
Agents may search resources and request assets only. They cannot approve, delete, alter licensing, fetch arbitrary URLs or execute uploaded files. Resource URLs and license statements are recorded metadata, not independent verification. Do not publish or deliver unreviewed assets as cleared.

## Current limitations
This commit adds the visual planning contract and agent context. It does not create finished character PNGs, environment plates, audio files, an upload UI or a human review dashboard. Those are separate production tasks.
