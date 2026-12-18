"""Deterministic structural audit for compiled cartoon-combat shot plans."""

SAFE_FINISHERS = {
    "phoenix_light_reveal",
    "crystal_confetti_release",
    "vanish_and_reappear_gag",
    "glowing_silhouette_reset",
}


def audit_shot_plan(plan):
    """Return machine-readable errors/warnings; never claim semantic video QC."""
    errors, warnings = [], []
    if not isinstance(plan, dict) or plan.get("rendering_status") != "prompt_plan_only":
        return {"status": "blocked", "errors": ["input is not a compiled prompt plan"],
                "warnings": [], "shot_count": 0, "scope": "structural_only"}

    shots = plan.get("shots")
    if not isinstance(shots, list) or not shots:
        return {"status": "blocked", "errors": ["shots must be a non-empty list"],
                "warnings": [], "shot_count": 0, "scope": "structural_only"}

    seen_indices = set()
    previous = None
    previous_end = None
    for position, shot in enumerate(shots):
        label = f"shot[{position}]"
        if not isinstance(shot, dict):
            errors.append(f"{label} must be an object")
            continue

        index = shot.get("index")
        if not isinstance(index, int) or isinstance(index, bool):
            errors.append(f"{label} index must be an integer")
        elif index in seen_indices:
            errors.append(f"{label} duplicates shot index {index}")
        else:
            seen_indices.add(index)

        expected_previous = previous
        if shot.get("previous_shot_index") != expected_previous:
            errors.append(f"{label} previous_shot_index does not match shot order")
        if position == 0:
            if not isinstance(shot.get("continuity_instruction"), str) or "Establish clear left/right staging" not in shot["continuity_instruction"]:
                warnings.append(f"{label} does not explicitly establish opening staging")
        elif not isinstance(shot.get("continuity_instruction"), str) or "Match the previous shot" not in shot["continuity_instruction"]:
            errors.append(f"{label} is missing inter-shot continuity guidance")

        start, duration = shot.get("start_seconds"), shot.get("duration_seconds")
        numeric = lambda value: isinstance(value, (int, float)) and not isinstance(value, bool)
        if not numeric(start) or start < 0:
            errors.append(f"{label} start_seconds must be a non-negative number")
        if not numeric(duration) or duration <= 0:
            errors.append(f"{label} duration_seconds must be positive")
        if numeric(start) and numeric(duration) and duration > 0:
            if previous_end is not None:
                if start < previous_end:
                    errors.append(f"{label} overlaps the preceding shot")
                elif start > previous_end:
                    warnings.append(f"{label} begins after a timeline gap")
            previous_end = start + duration

        cast = shot.get("characters")
        if not isinstance(cast, list) or not cast:
            errors.append(f"{label} must contain at least one character")
        else:
            archetypes = set()
            for character in cast:
                if not isinstance(character, dict):
                    errors.append(f"{label} contains a malformed character entry")
                    continue
                archetype = character.get("archetype")
                if not isinstance(archetype, str) or not archetype:
                    errors.append(f"{label} contains a character without an archetype")
                elif archetype in archetypes:
                    errors.append(f"{label} repeats character archetype {archetype}")
                archetypes.add(archetype)
                team = character.get("team")
                expected_side = {"team_a": "left", "team_b": "right"}.get(team)
                if expected_side and character.get("screen_side") != expected_side:
                    errors.append(f"{label} has inconsistent screen side for {archetype}")
                if not isinstance(character.get("palette"), list) or not character["palette"]:
                    errors.append(f"{label} has no locked palette for {archetype}")

        finisher = shot.get("finisher")
        if finisher is not None:
            if not isinstance(finisher, dict) or finisher.get("effect") not in SAFE_FINISHERS:
                errors.append(f"{label} contains an unapproved finisher")
            elif not any(c.get("archetype") == finisher.get("character")
                         for c in (cast if isinstance(cast, list) else []) if isinstance(c, dict)):
                errors.append(f"{label} finisher character is absent from the shot")

        prompt = shot.get("prompt")
        if not isinstance(prompt, str) or not prompt.strip():
            errors.append(f"{label} has no production prompt")
        if not shot.get("negative_prompt"):
            warnings.append(f"{label} has no negative prompt")

        previous = index if isinstance(index, int) and not isinstance(index, bool) else None

    status = "blocked" if errors else ("needs_review" if warnings else "structurally_valid")
    return {
        "status": status,
        "errors": errors,
        "warnings": warnings,
        "shot_count": len(shots),
        "scope": "structural_only",
        "human_review_required": True,
        "semantic_visual_quality_checked": False,
        "rendering_performed": False,
    }
