"""Shot-level prompt compiler for the safe cartoon combat planner.

Produces structured prompts only; it does not call a model or render media.
"""
from copy import deepcopy

from tools.cartoon_combat_engine import ARCHETYPES
from tools.cartoon_combat_match_planner import build_match
from tools.cartoon_character_bible import CHARACTERS, MAGIC_PROPS
from tools.visual_intelligence import get_style_profile

SCHEMA_VERSION = "1.0"
SAFE_NEGATIVE = [
    "no blood, gore, injury detail, fatalities or execution imagery",
    "no realistic fighting instruction or real-world weapon choreography",
    "no copied characters, costumes, logos, signature moves or assets from existing games",
    "no identity drift, costume changes, palette drift, duplicate characters or extra limbs",
    "no unreadable text, watermark or unrequested branding",
]


def build_shot_prompts(scene_plan, project="generic", character_bible=None):
    """Compile each planned beat into a continuity-aware production prompt."""
    if not isinstance(scene_plan, dict) or scene_plan.get("rendering_status") != "plan_only":
        raise ValueError("scene_plan must be a cartoon combat plan")
    timeline = scene_plan.get("timeline")
    characters = scene_plan.get("characters")
    teams = scene_plan.get("teams")
    team_labels = {}
    if isinstance(teams, dict):
        characters = []
        for label in ("team_a", "team_b"):
            members = teams.get(label)
            if not isinstance(members, list) or not members:
                raise ValueError("match plan must contain two non-empty teams")
            for member in members:
                if not isinstance(member, dict):
                    raise ValueError("team members must be objects")
                entry = dict(member)
                entry["team"] = label
                characters.append(entry)
                team_labels[entry.get("archetype")] = label
    if not isinstance(timeline, list) or not timeline:
        raise ValueError("scene_plan must contain a non-empty timeline")
    if not isinstance(characters, list) or len(characters) < 2:
        raise ValueError("scene_plan must contain at least two characters")
    keys = [item.get("archetype") for item in characters if isinstance(item, dict)]
    if len(keys) != len(characters) or any(key not in ARCHETYPES for key in keys):
        raise ValueError("scene_plan contains an unknown character")
    bible = deepcopy(character_bible or {})
    if not isinstance(bible, dict):
        raise ValueError("character_bible must be an object")
    profile = get_style_profile(project)
    identity_lock = (
        "Preserve exact character identity, silhouette, face, costume, proportions, "
        "palette and accessories across every shot. Preserve screen direction and "
        "relative spacing unless the beat explicitly calls for a harmless reposition."
    )
    style = (
        f"Project identity: {profile['identity']}. Visual language: "
        f"{profile['visual_language']}. Palette: {', '.join(profile['palette'])}. "
        f"Typography: {profile['typography']}."
    )
    shots = []
    previous_shot_index = None
    for beat in timeline:
        if not isinstance(beat, dict) or not isinstance(beat.get("beat"), str):
            raise ValueError("each timeline entry must contain a beat")
        cast = []
        for key in keys:
            spec = ARCHETYPES[key]
            custom = bible.get(key, {})
            if custom and not isinstance(custom, dict):
                raise ValueError(f"character bible entry for {key} must be an object")
            canonical = CHARACTERS[key]
            prop = MAGIC_PROPS[canonical["signature_prop"]]
            cast.append({
                "archetype": key,
                "team": team_labels.get(key),
                "screen_side": {"team_a": "left", "team_b": "right"}.get(team_labels.get(key)),
                "display_name": custom.get("display_name", canonical["name"]),
                "design_lock": custom.get("design_lock", ""),
                "silhouette": canonical["silhouette"],
                "face": canonical["face"],
                "costume": canonical["costume"],
                "continuity_locks": deepcopy(canonical["continuity_locks"]),
                "palette": deepcopy(spec["palette"]),
                "color_palette": deepcopy(canonical["palette"]),
                "motion_personality": canonical["performance"],
                "signature_fx": deepcopy(spec["signature_fx"]),
                "signature_prop": {
                    "id": canonical["signature_prop"],
                    "name": prop["name"],
                    "form": prop["form"],
                    "animation": prop["animation"],
                    "safety": prop["safety"],
                },
            })
        active = beat.get("participants")
        if isinstance(active, list) and active:
            active_keys = set(active)
            shot_cast = [item for item in cast if item["archetype"] in active_keys]
        else:
            shot_cast = cast
        finisher = beat.get("finisher")
        finisher_options = beat.get("finisher_options", [])
        direction = beat.get("direction", beat.get("notes", ""))
        if finisher:
            direction += (
                f" Explicit harmless finale for {finisher['character']}: "
                f"{finisher['effect']}; finish with every participant visible and unharmed."
            )
        elif finisher_options:
            direction += (
                " This beat may show only a harmless visual reveal option; do not imply "
                "a winner or select an option unless the plan explicitly names one. "
                f"Available options: {finisher_options}."
            )
        continuity = (
            "Match the previous shot's character designs, screen direction, scale, "
            "lighting and spatial relationships. "
            if previous_shot_index is not None else
            "Establish clear left/right staging and readable spacing in the opening shot. "
        )
        prompt = (
            f"{style} Create one coherent animated shot for beat '{beat['beat']}'. "
            f"Camera: {beat.get('camera', 'wide')}. Cast: {shot_cast}. "
            f"Continuity: {continuity} "
            f"Animation direction: readable anticipation, clear silhouette, "
            f"controlled stylized motion, expressive reaction and reversible recovery. "
            f"Planner direction: {direction}. "
            f"{identity_lock} Keep the action fictional, non-graphic and playful."
        )
        shots.append({
            "index": beat.get("index", len(shots) + 1),
            "start_seconds": beat.get("start_seconds"),
            "duration_seconds": beat.get("duration_seconds"),
            "beat": beat["beat"],
            "camera": beat.get("camera", "wide"),
            "characters": shot_cast,
            "previous_shot_index": previous_shot_index,
            "continuity_instruction": continuity,
            "planner_direction": direction,
            "finisher": deepcopy(finisher) if finisher else None,
            "finisher_options": deepcopy(finisher_options),
            "prompt": prompt,
            "negative_prompt": list(SAFE_NEGATIVE),
        })
        previous_shot_index = beat.get("index", len(shots))
    return {
        "schema_version": SCHEMA_VERSION,
        "planner": "cartoon_combat_shot_prompt_builder",
        "rendering_status": "prompt_plan_only",
        "project": profile["project"],
        "style_profile": profile,
        "shots": shots,
        "global_continuity_lock": identity_lock,
        "human_review_required": True,
    }


def build_match_prompt_plan(
    team_a, team_b, duration_seconds=30, winner=None,
    project="generic", character_bible=None,
):
    """Build a team-match plan and compile it directly into shot prompts."""
    match_plan = build_match(
        team_a, team_b, duration_seconds=duration_seconds, winner=winner
    )
    prompt_plan = build_shot_prompts(
        match_plan, project=project, character_bible=character_bible
    )
    prompt_plan["match_plan"] = match_plan
    return prompt_plan
