# Cartoon Combat Shot Prompt Builder

`tools/cartoon_combat_prompt_builder.py` compiles the deterministic combat timeline into one structured production prompt per shot.

## Integration
- Reads the scene plan from `cartoon_combat_animation_engine`.
- Loads the shared project profile from `visual_intelligence` (Noktebin, MeelliToon or generic).
- Accepts optional per-archetype character-bible locks such as a display name and design description.
- Carries palette, motion personality, camera, timing, style profile and a safety-focused negative prompt into every shot.
- Preserves character identity and requires human review.

## Limits
This is a deterministic prompt compiler, not a generative model, renderer, animation system or semantic QC tool. It does not create images, video or audio. A downstream provider or animator must execute the prompts, followed by visual review.

## One-call team workflow

Use `build_match_prompt_plan(team_a, team_b, duration_seconds=30, winner=None, project="generic", character_bible=None)` to create the match plan and compile it into shot prompts in one call. The result contains both `match_plan` and the compiled `shots`. A winner is never inferred; omit it when the story has no declared winner.
