"""Shared action-animation motion library for stylized, non-graphic choreography.

This is a deterministic production reference, not a physical combat manual.
It describes visual timing, posing, spacing and effects for fictional animation.
"""
SCHEMA_VERSION = "1.0"

MOTION_PRINCIPLES = {
    "anticipation": "Show a readable preparation pose before a major action; keep it brief but clear.",
    "action": "Use a clean silhouette and one dominant readable action per beat.",
    "follow_through": "Secondary parts and costume elements settle after the main body stops.",
    "overlap": "Head, torso, limbs, cloth and effects should not all start and stop together.",
    "arcs": "Prefer curved, intentional motion paths over mechanical straight-line movement.",
    "ease": "Use acceleration and deceleration; avoid constant-speed robotic movement.",
    "weight": "Show compression on landing and a brief recovery of balance.",
    "staging": "Separate characters in screen space and depth so every action remains readable.",
    "reaction": "Give the receiving character a clear, stylized reaction pose; avoid graphic impact.",
    "silhouette": "The pose should remain identifiable when filled as a solid shape.",
}

ACTION_FAMILIES = {
    "locomotion": {
        "moves": ["run_start", "sprint", "jump", "landing", "slide_stop", "direction_change"],
        "guidance": "Use clear foot contact, body lean, anticipation, airborne spacing and landing compression.",
    },
    "evasion": {
        "moves": ["side_dodge", "duck", "back_step", "spin_away", "leap_away"],
        "guidance": "Make the incoming path and safe empty space readable; keep the move controlled and non-contact.",
    },
    "defensive_staging": {
        "moves": ["guard_pose", "stylized_block", "parry_pose", "brace", "recover"],
        "guidance": "Treat contact as a brief graphic pose or light flash; no anatomical or injury detail.",
    },
    "fantasy_weapon_performance": {
        "moves": ["draw_reveal", "sweeping_arc", "spin flourish", "spear flourish", "energy_release", "weapon_recovery"],
        "guidance": "Fictional prop choreography only: emphasize clear arcs, hand/prop alignment, trails and follow-through; never depict instructional real-world technique.",
    },
    "team_choreography": {
        "moves": ["staggered_entry", "crossing_paths", "covering_pose", "synchronized_pose", "combined_energy_effect"],
        "guidance": "Assign each character a distinct lane, depth plane and beat; avoid visual collisions and preserve screen direction.",
    },
}

TIMING_BEATS = [
    {"name": "anticipation", "share": 0.20, "purpose": "Prepare and focus the viewer."},
    {"name": "action", "share": 0.35, "purpose": "Deliver the main readable movement."},
    {"name": "accent", "share": 0.15, "purpose": "Emphasize the peak with a pose, light or impact graphic."},
    {"name": "follow_through", "share": 0.20, "purpose": "Let body, costume and effects continue naturally."},
    {"name": "settle", "share": 0.10, "purpose": "Restore balance and prepare the next beat."},
]

CAMERA_ACTION_MATCHES = {
    "establish": "wide or medium-wide, eye-level; show geography before complex action",
    "single_move": "medium-wide or medium; preserve the full readable silhouette",
    "detail_reveal": "close-up or insert; show face, hand-prop relation or effect detail",
    "evasion": "wide or medium-wide tracking; keep incoming path and escape space visible",
    "team_combo": "wide two/three-shot with layered depth; keep all character lanes readable",
    "final_pose": "low-angle or centered hero frame; hold long enough to read silhouettes",
}

SAFETY_AND_CLARITY_RULES = [
    "This library is for fictional, stylized, non-graphic animation, not real-world fighting instruction.",
    "Do not show injury, blood, gore, anatomical damage or realistic weapon-use instruction.",
    "Prefer evasions, theatrical blocks, light flashes, energy trails and clear reaction poses.",
    "One dominant action per character per beat; avoid tangled limbs and overlapping silhouettes.",
    "Preserve character identity, costume, prop ownership, screen direction and spatial geography.",
    "Show anticipation, action, accent, follow-through and settle for major movements.",
    "Use distinct timing and movement signatures for each character.",
    "Keep camera motion motivated; do not hide the action with excessive shake, blur or cuts.",
    "Keep effects attached to the correct prop and let trails lag behind the motion.",
    "Label 2.5D as layered 2D animation with depth/parallax, never as full 3D.",
]

KEYWORD_MAP = {
    "jump": "locomotion", "پرش": "locomotion", "فرود": "locomotion", "landing": "locomotion",
    "dodge": "evasion", "جاخالی": "evasion", "slide": "evasion",
    "block": "defensive_staging", "دفاع": "defensive_staging", "guard": "defensive_staging",
    "sword": "fantasy_weapon_performance", "شمشیر": "fantasy_weapon_performance",
    "spear": "fantasy_weapon_performance", "نیزه": "fantasy_weapon_performance",
    "weapon": "fantasy_weapon_performance", "سلاح": "fantasy_weapon_performance",
    "team": "team_choreography", "گروهی": "team_choreography", "هماهنگ": "team_choreography",
}

def get_action_knowledge():
    return {
        "schema_version": SCHEMA_VERSION,
        "principles": dict(MOTION_PRINCIPLES),
        "action_families": {k: {"moves": list(v["moves"]), "guidance": v["guidance"]} for k, v in ACTION_FAMILIES.items()},
        "timing_beats": [dict(x) for x in TIMING_BEATS],
        "camera_action_matches": dict(CAMERA_ACTION_MATCHES),
        "safety_and_clarity_rules": list(SAFETY_AND_CLARITY_RULES),
    }

def describe_action(value):
    """Return conservative animation guidance based on a shot/action description."""
    raw = str(value or "").strip()
    lowered = raw.lower()
    families = []
    for keyword, family in KEYWORD_MAP.items():
        if keyword in lowered and family not in families:
            families.append(family)
    if not families:
        families = ["locomotion"]
    return {
        "source_description": raw,
        "families": families,
        "guidance": [ACTION_FAMILIES[x]["guidance"] for x in families],
        "principles": ["anticipation", "action", "follow_through", "weight", "silhouette"],
        "timing_beats": [dict(x) for x in TIMING_BEATS],
        "non_graphic": True,
    }
