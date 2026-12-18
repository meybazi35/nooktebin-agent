# Cartoon character bible and magical performance props

Four original, reusable sticker-cartoon characters are canonically defined:
Ember (fire), Glacier (ice), Violet (shadow), and Spark (lightning).

Each character has a locked silhouette, face, costume, palette, performance
personality, continuity constraints, and one signature magical prop.

## Signature props
- Ember: Sunflare Orb — a floating warm-light ornament.
- Glacier: Frost Prism — a soft-edged floating crystal ornament that releases sparkles.
- Violet: Echo Ribbon — a non-contact afterimage ribbon.
- Spark: Glow Loop — a light-only decorative halo.

These are visual effects and performance props, not functional weapons. They
cannot strike, cut, shock, burn, launch, bind, restrain, or otherwise physically
affect a character. The design system explicitly excludes real weapons and
weapon-handling instructions.

## Character sheet generation
Use build_character_sheet_prompts(project) from
tools/cartoon_character_bible.py to obtain four consistent image prompts.
The prompts request front, three-quarter, profile and back views plus facial
expressions, and preserve the canonical costume, face, palette and prop.

Prompts are ready for a selected image provider but do not themselves generate
images. Each sheet requires human visual review before being treated as an
approved reference asset.

## Integration
The bible is provider-neutral and can be consumed by storyboard and prompt
agents. It is intentionally separate from project brand profiles: a project
may style the render, but cannot silently rewrite character identity locks.
