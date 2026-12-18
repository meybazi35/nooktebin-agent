"""Provider-neutral export adapter for audited cartoon-combat shot plans."""

from copy import deepcopy

from tools.cartoon_combat_plan_auditor import audit_shot_plan

EXPORT_SCHEMA_VERSION = "1.0"


def export_shot_package(prompt_plan, project_overrides=None):
    """Build a portable per-shot delivery package; never invokes a renderer."""
    audit = audit_shot_plan(prompt_plan)
    if audit["status"] == "blocked":
        raise ValueError("shot plan is structurally blocked: " + "; ".join(audit["errors"]))

    if not isinstance(project_overrides, dict) and project_overrides is not None:
        raise ValueError("project_overrides must be an object")

    project = prompt_plan.get("project")
    profile = prompt_plan.get("style_profile", {})
    overrides = deepcopy(project_overrides or {})
    aspect_ratio = overrides.get("aspect_ratio", "16:9")
    if not isinstance(aspect_ratio, str) or not aspect_ratio.strip():
        raise ValueError("aspect_ratio must be a non-empty string")

    shots = []
    for shot in prompt_plan["shots"]:
        characters = []
        for character in shot["characters"]:
            characters.append({
                "archetype": character["archetype"],
                "display_name": character.get("display_name"),
                "design_lock": character.get("design_lock", ""),
                "palette": deepcopy(character.get("palette", [])),
                "color_palette": deepcopy(character.get("color_palette", [])),
                "silhouette": character.get("silhouette", ""),
                "face": character.get("face", ""),
                "costume": character.get("costume", ""),
                "continuity_locks": deepcopy(character.get("continuity_locks", [])),
                "motion_personality": character.get("motion_personality", ""),
                "signature_fx": deepcopy(character.get("signature_fx", [])),
                "signature_prop": deepcopy(character.get("signature_prop")),
                "team": character.get("team"),
                "screen_side": character.get("screen_side"),
            })
        shots.append({
            "shot_id": f"shot-{shot['index']:03d}",
            "sequence_index": shot["index"],
            "timeline": {
                "start_seconds": shot["start_seconds"],
                "duration_seconds": shot["duration_seconds"],
                "end_seconds": shot["start_seconds"] + shot["duration_seconds"],
            },
            "visual": {
                "camera": shot["camera"],
                "beat": shot["beat"],
                "prompt": shot["prompt"],
                "negative_prompt": deepcopy(shot["negative_prompt"]),
                "aspect_ratio": aspect_ratio,
            },
            "cast": characters,
            "continuity": {
                "previous_shot_id": (
                    f"shot-{shot['previous_shot_index']:03d}"
                    if shot["previous_shot_index"] is not None else None
                ),
                "instruction": shot["continuity_instruction"],
                "global_lock": prompt_plan.get("global_continuity_lock", ""),
            },
            "finale": {
                "selected_finisher": deepcopy(shot.get("finisher")),
                "available_options": deepcopy(shot.get("finisher_options", [])),
                "all_characters_unharmed": True,
            },
            "review": {
                "human_review_required": True,
                "structural_audit_status": audit["status"],
            },
        })

    total_duration = max(
        item["timeline"]["end_seconds"] for item in shots
    )
    return {
        "export_schema_version": EXPORT_SCHEMA_VERSION,
        "package_type": "provider_neutral_animation_shot_package",
        "rendering_status": "not_rendered",
        "project": project,
        "style_profile": deepcopy(profile),
        "delivery_defaults": {
            "aspect_ratio": aspect_ratio,
            "frame_rate": overrides.get("frame_rate"),
            "resolution": overrides.get("resolution"),
            "audio_policy": overrides.get("audio_policy", "not_specified"),
        },
        "timeline": {
            "shot_count": len(shots),
            "total_duration_seconds": total_duration,
        },
        "structural_audit": audit,
        "human_review_required": True,
        "shots": shots,
    }
