"""Shared camera-language curriculum for all visual production agents.

This is a deterministic reference library: it teaches vocabulary, intent, continuity
and selection rules without making a model call.
"""
SCHEMA_VERSION = "1.0"

SHOT_SIZES = {
    "extreme_wide": "Establishes geography, scale and isolation; subject is small in frame.",
    "wide": "Shows the full subject and enough environment to understand the action.",
    "medium_wide": "Frames roughly knees-up; balances gesture and surroundings.",
    "medium": "Frames roughly waist-up; useful for dialogue and readable action.",
    "medium_close_up": "Frames chest-up; emphasizes expression while retaining context.",
    "close_up": "Prioritizes face, object or decisive detail.",
    "extreme_close_up": "Shows a tiny detail; use sparingly for emphasis or reveal.",
    "over_the_shoulder": "Places one character in foreground while framing the other; supports dialogue geography.",
    "two_shot": "Keeps two subjects together to show relationship and reactions.",
    "point_of_view": "Shows what a character sees; establish whose viewpoint it is.",
}

CAMERA_ANGLES = {
    "eye_level": "Neutral, direct and relatable; a dependable dialogue default.",
    "high_angle": "Looks down; can communicate vulnerability, scale or overview without automatically implying weakness.",
    "low_angle": "Looks up; can communicate confidence, importance or wonder.",
    "birds_eye": "Near-vertical overhead; clarifies layout, patterns and spatial relationships.",
    "worms_eye": "Very low viewpoint; dramatic scale, use only when motivated.",
    "dutch_tilt": "A deliberate horizon roll for instability or disorientation; avoid as decoration.",
    "top_down": "Straight-down view for tabletop action, diagrams and object arrangement.",
}

CAMERA_MOVES = {
    "static": "Locked camera; gives the audience time to read, compare or feel stillness.",
    "pan": "Rotates horizontally from a fixed position; reveals or follows lateral action.",
    "tilt": "Rotates vertically from a fixed position; reveals height or follows vertical action.",
    "dolly_in": "Camera physically moves closer; increases intimacy or emphasis.",
    "dolly_out": "Camera physically moves away; reveals context or creates emotional distance.",
    "truck": "Camera moves sideways through space; follows movement or reveals foreground parallax.",
    "pedestal": "Camera rises or lowers vertically while keeping orientation.",
    "crane": "Camera travels on an elevated arc; useful for broad reveals and scale.",
    "orbit": "Camera travels around a subject; reveals volume and dimensionality.",
    "tracking": "Camera travels with a moving subject; preserves screen relationship.",
    "handheld": "Subtle human-operated motion; immediacy, not random shaking.",
    "zoom_in": "Changes focal length without moving camera; distinct from dolly-in and changes perspective less.",
    "rack_focus": "Shifts focus between depth planes to redirect attention.",
}

LENS_AND_DEPTH = {
    "wide_lens": "Expansive field of view and stronger near/far size difference; watch edge distortion.",
    "normal_lens": "Natural spatial rendering; versatile for dialogue and general coverage.",
    "telephoto": "Narrower field of view and compressed depth; isolates subjects and simplifies backgrounds.",
    "deep_focus": "Foreground and background remain legible; useful for spatial storytelling.",
    "shallow_focus": "Selective focus separates subject from background; never obscure essential information.",
}

COMPOSITION = {
    "rule_of_thirds": "Place important subjects near thirds intersections when it supports the story.",
    "centered_symmetry": "Use deliberate central framing for authority, simplicity or graphic clarity.",
    "leading_lines": "Use environmental lines to guide the eye toward the subject.",
    "negative_space": "Reserve uncluttered space for breathing room or titles.",
    "foreground_framing": "Use a foreground object to create depth and guide attention.",
    "headroom_lookroom": "Leave natural space above heads and in the direction a subject looks or moves.",
    "layered_depth": "Separate foreground, midground and background with scale, overlap, light and parallax.",
}

SELECTION_RULES = [
    "Choose camera framing and movement to clarify the story beat, not to show off technique.",
    "One dominant camera move per shot; combine moves only when the path is simple and motivated.",
    "Use static or restrained movement when Persian text, labels or important details must be read.",
    "Keep screen direction and the 180-degree line consistent across conversational coverage.",
    "Preserve eyelines, screen position, subject scale and spatial geography across adjacent shots.",
    "Use motivated cuts: wide to establish, medium to act, close-up to reveal a reaction or detail.",
    "Avoid unmotivated zooms, random orbiting, excessive Dutch tilts and constant camera motion.",
    "For 2.5D, create depth through separated planes, overlap, perspective and restrained parallax; do not describe it as true 3D.",
    "For children's animation, keep camera motion smooth, readable and age-appropriate; avoid disorienting shake.",
    "Never let camera movement hide required text, logos, faces or key actions.",
]

def get_camera_knowledge():
    return {
        "schema_version": SCHEMA_VERSION,
        "shot_sizes": dict(SHOT_SIZES),
        "angles": dict(CAMERA_ANGLES),
        "moves": dict(CAMERA_MOVES),
        "lenses_and_focus": dict(LENS_AND_DEPTH),
        "composition": dict(COMPOSITION),
        "selection_rules": list(SELECTION_RULES),
    }

def describe_camera(value):
    """Attach useful production guidance to a supplied camera shorthand."""
    raw = str(value or "eye-level medium static").strip()
    tokens = raw.lower().replace("-", "_").split()
    matches = []
    for group in (SHOT_SIZES, CAMERA_ANGLES, CAMERA_MOVES, LENS_AND_DEPTH, COMPOSITION):
        for key, description in group.items():
            if key in tokens or key.replace("_", " ") in raw.lower():
                matches.append(f"{key}: {description}")
    return {"source_label": raw, "guidance": matches or [
        "Interpret the supplied camera label conservatively; keep framing readable and movement motivated."
    ]}
