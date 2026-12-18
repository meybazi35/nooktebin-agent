# Provider-neutral Cartoon Combat Shot Package

`tools/cartoon_combat_shot_exporter.py` converts an audited prompt plan into a portable JSON-ready package. It does not call a video provider, upload media, spend credits, or render.

## Package contents
- Project style profile and delivery defaults (aspect ratio, optional frame rate/resolution, audio policy).
- Ordered shot IDs, start/duration/end timing, camera, beat, positive and negative prompts.
- Character display names, design locks, palettes, team labels and screen-side staging.
- Previous-shot references and global continuity lock.
- Selected harmless finale or unselected options, with an explicit unharmed guarantee.
- Structural audit result and human-review requirement.

## Safety and limitations
- Structurally blocked plans are rejected.
- A plan with warnings can be exported only with the audit status and review requirement preserved.
- This is provider-neutral interchange data, not a provider-specific API request.
- No image references are fabricated; image/reference assets must be attached by a later approved production step.
- Export does not mean rendered, visually inspected, or approved for publication.
