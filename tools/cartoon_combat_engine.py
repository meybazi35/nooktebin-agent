"""Safe, stylized cartoon combat scene planner.

This module plans animation beats; it does not render video or encode real-world
fighting instructions. All interactions are fictional, non-graphic and reversible.
"""
from copy import deepcopy

SCHEMA_VERSION = "1.0"

ARCHETYPES = {
    "fire": {
        "display_name": "Fire Ninja",
        "palette": ["ember red", "warm orange", "gold"],
        "motion_personality": "bold, energetic, broad readable arcs",
        "signature_fx": ["glowing flame ribbon", "warm light burst", "soft smoke puff"],
        "finisher": "phoenix_light_reveal",
    },
    "ice": {
        "display_name": "Ice Ninja",
        "palette": ["ice blue", "silver", "white"],
        "motion_personality": "calm, precise, smooth gliding poses",
        "signature_fx": ["crystal shimmer", "frost ring", "sparkling ice shell"],
        "finisher": "crystal_confetti_release",
    },
    "shadow": {
        "display_name": "Shadow Ninja",
        "palette": ["deep purple", "violet", "magenta"],
        "motion_personality": "quick, elusive, playful silhouette changes",
        "signature_fx": ["violet smoke puff", "afterimage trail", "shadow ripple"],
        "finisher": "vanish_and_reappear_gag",
    },
    "lightning": {
        "display_name": "Lightning Ninja",
        "palette": ["electric green", "lime", "teal"],
        "motion_personality": "springy, rhythmic, snappy pose accents",
        "signature_fx": ["cartoon sparkles", "electric halo", "glowing zigzag"],
        "finisher": "glowing_silhouette_reset",
    },
}

SAFE_BEATS = {
    "entrance", "ready_pose", "dash_flourish", "feint", "evade",
    "spin_flourish", "energy_wave", "blocked_energy_wave",
    "stagger_comedic", "bounce_back", "recovery_pose", "victory_pose",
    "finisher_reveal",
}
SAFE_FINISHERS = {
    "phoenix_light_reveal", "crystal_confetti_release",
    "vanish_and_reappear_gag", "glowing_silhouette_reset",
}
CAMERA_SHOTS = {"wide", "medium", "close_up", "low_angle", "high_angle", "orbit", "tracking"}

def get_archetypes():
    return deepcopy(ARCHETYPES)

def build_scene(characters, beats=None, duration_seconds=20, camera_plan=None):
    """Build a safe, reversible cartoon scene plan from character archetypes.

    characters: two or more archetype keys. beats: optional SAFE_BEATS sequence.
    """
    if not isinstance(characters, list) or len(characters) < 2:
        raise ValueError("characters must contain at least two archetype keys")
    unknown = [c for c in characters if c not in ARCHETYPES]
    if unknown:
        raise ValueError("unknown character archetype: " + ", ".join(unknown))
    if not isinstance(duration_seconds, (int, float)) or duration_seconds <= 0 or duration_seconds > 120:
        raise ValueError("duration_seconds must be between 0 and 120")
    selected = list(beats or [
        "entrance", "ready_pose", "feint", "evade", "energy_wave",
        "blocked_energy_wave", "stagger_comedic", "recovery_pose", "finisher_reveal", "victory_pose"
    ])
    invalid = [beat for beat in selected if beat not in SAFE_BEATS]
    if invalid:
        raise ValueError("unsupported or unsafe beat: " + ", ".join(invalid))
    cameras = list(camera_plan or ["wide", "medium", "tracking", "close_up", "wide"])
    invalid_cameras = [shot for shot in cameras if shot not in CAMERA_SHOTS]
    if invalid_cameras:
        raise ValueError("unsupported camera shot: " + ", ".join(invalid_cameras))
    # Evenly distribute beats over the requested runtime; the renderer may retime later.
    beat_duration = round(float(duration_seconds) / len(selected), 3)
    timeline = []
    cursor = 0.0
    for index, beat in enumerate(selected):
        entry = {
            "index": index + 1,
            "beat": beat,
            "start_seconds": round(cursor, 3),
            "duration_seconds": beat_duration,
            "camera": cameras[min(index, len(cameras) - 1)],
            "notes": "Keep poses readable, spacing clear, reactions reversible, and impacts non-graphic.",
        }
        if beat == "finisher_reveal":
            entry["finisher_options"] = [
                {"character": key, "effect": ARCHETYPES[key]["finisher"]}
                for key in characters
            ]
        timeline.append(entry)
        cursor += beat_duration
    return {
        "schema_version": SCHEMA_VERSION,
        "planner": "cartoon_combat_animation_engine",
        "rendering_status": "plan_only",
        "duration_seconds": float(duration_seconds),
        "characters": [
            {"archetype": key, **deepcopy(ARCHETYPES[key])} for key in characters
        ],
        "timeline": timeline,
        "global_constraints": [
            "fictional cartoon action only",
            "no blood, gore, injury detail, fatalities, or realistic fighting instruction",
            "finishers are visual reveals or reversible comedy effects, never executions",
            "preserve character identity, costume, palette, screen direction, and spatial continuity",
            "use anticipation, clear silhouettes, follow-through, and readable recovery poses",
            "sound design is synchronized stylized whooshes, chimes, pops, and energy textures",
        ],
    }
