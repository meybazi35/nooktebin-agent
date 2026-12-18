"""Shared sound-design and audio-intelligence knowledge for all projects.

This is a deterministic production reference and cue-planning helper, not an audio model.
"""
SCHEMA_VERSION = "1.0"

VOICE_ACTING = {
    "dimensions": ["tone", "pitch_range", "pace", "energy", "emotion", "articulation", "breath", "pause", "emphasis", "character_identity"],
    "delivery_profiles": {
        "narration": "clear, steady, informative; emphasize meaning-bearing words",
        "children_friendly": "warm, expressive, energetic but never shrill; leave room for comprehension",
        "serious_warning": "calm, grounded, measured; use deliberate pauses and crisp consonants",
        "curious": "light, exploratory; vary pitch gently and use question-shaped phrasing",
        "comic": "precise timing, short reaction pauses and controlled exaggeration",
        "dramatic": "intentional dynamic range, motivated pauses and restrained intensity",
    },
    "rules": ["prioritize intelligibility over theatricality", "keep a consistent voice identity for recurring characters", "avoid excessive speed and exaggerated pitch", "use pauses to clarify meaning", "do not let music mask consonants"],
}

PERSIAN_SPEECH = {
    "normalization": ["normalize Arabic Yeh and Kaf to Persian ی and ک", "preserve correct نیم‌فاصله and punctuation", "avoid deleting meaningful diacritics when they disambiguate pronunciation", "expand ambiguous abbreviations and numerals when needed"],
    "pronunciation_workflow": ["identify difficult words and consonant clusters", "use a project pronunciation lexicon for names and uncommon terms", "rewrite only ambiguous phrasing without changing meaning", "test a short sample before rendering the full narration", "listen for consonant clarity, natural stress and phrase boundaries"],
    "common_review_points": ["ق/غ", "س/ص/ث", "ز/ذ/ض/ظ", "ت/ط", "ه/ح", "short vowels and ezafe", "compound words and نیم‌فاصله"],
    "rules": ["do not assume spelling normalization guarantees correct pronunciation", "never insert phonetic spelling blindly into final captions", "keep narration text and spoken pronunciation mapping separately", "review Persian speech with a human listener when quality matters"],
}

SFX_LIBRARY = {
    "families": {
        "movement": ["whoosh", "soft pass-by", "footstep", "cloth movement", "landing accent"],
        "cartoon": ["boing", "pop", "squeak", "comic reveal", "soft impact"],
        "magic_fantasy": ["sparkle", "energy shimmer", "soft magical rise", "fictional energy pulse", "portal transition"],
        "interface": ["subtle click", "notification", "confirmation", "error cue", "data tick"],
        "transitions": ["short riser", "soft sweep", "reverse swell", "gentle impact"],
        "environment": ["wind", "rain", "room tone", "forest ambience", "city ambience", "water"],
        "object_foley": ["paper rustle", "door movement", "object placement", "fabric rustle", "light handling sound"],
    },
    "rules": ["every effect must have a visible or narrative motivation", "time transients to the visual event", "use restrained layers rather than stacking many effects", "keep fictional fantasy effects clearly stylized", "avoid startling peaks in child-directed content"],
}

FOLEY_AND_AMBIENCE = {
    "foley": "Choose a sound with the right material, scale, distance and movement; sync the transient to visible contact.",
    "ambience": "Establish location and time with a quiet continuous bed; vary subtly and avoid distracting loops.",
    "perspective": ["near sounds are clearer and more present", "distant sounds are softer and less detailed", "reverberation should match the depicted space", "maintain consistent acoustic perspective across cuts"],
}

MUSIC_DIRECTION = {
    "moods": ["joyful", "curious", "playful", "calm", "mysterious", "tense", "inspiring", "reflective", "educational"],
    "structure": ["intro", "build", "main theme", "transition", "emotional accent", "outro"],
    "rules": ["music supports the story rather than competing with it", "leave spectral and dynamic room for dialogue", "use transitions to support edits", "avoid abrupt mood changes unless motivated", "use original or properly licensed music", "do not imitate a named living artist or reproduce copyrighted melodies"],
}

MIXING_MASTERING = {
    "priority": ["dialogue intelligibility", "important story effects", "ambience", "music"],
    "checks": ["no clipping or harsh peaks", "dialogue remains intelligible on phone speakers", "music ducks or reduces during important speech", "effects do not mask consonants", "consistent perceived loudness between scenes", "mono compatibility", "clean fades and no abrupt tails", "check headphones and phone speaker"],
    "delivery_guidance": {
        "true_peak_ceiling_dbTP": -1.0,
        "streaming_loudness_note": "Choose platform-appropriate integrated loudness during final mastering; do not normalize every project to one rigid target.",
        "sample_rate_hz": [44100, 48000],
        "bit_depth": [16, 24],
        "note": "These are common delivery options, not mandatory values. Follow the destination platform and project spec.",
    },
}

SYNCHRONIZATION = {
    "rules": ["place sound accents on visible action/contact frames", "start a sound slightly early only when it motivates an action", "match lip sync to spoken syllable timing", "use pre-lap and audio tails intentionally across cuts", "align music changes with narrative beats", "preserve consistent screen-space and acoustic direction"],
    "cue_fields": ["time_seconds", "scene", "category", "cue", "purpose", "duration_seconds", "priority", "duck_music", "notes"],
}

QUALITY_CONTROL = [
    "Voice words are complete, intelligible and naturally paced.",
    "Persian consonants and names are pronounced clearly.",
    "No clipping, crackle, dropouts, unintended silence or abrupt endings.",
    "Dialogue is not masked by music, ambience or effects.",
    "Effects align with visible events and have appropriate perspective.",
    "Music supports the intended emotion and respects rights/licensing.",
    "Levels and acoustic space remain consistent across scenes.",
    "The mix works on both headphones and a typical phone speaker.",
    "Final export matches requested duration, channels, sample rate and format.",
]

PROJECT_PROFILES = {
    "meellitoon": {
        "voice": "character-led, warm, expressive, age-appropriate and easy to understand",
        "music": "playful, gentle and story-supportive; default to no generated background music unless requested",
        "sfx": "clear, colorful, soft cartoon accents; avoid startling peaks",
        "mix": "dialogue first; keep effects short and leave breathing room",
    },
    "noktebin": {
        "voice": "confident, clear Persian narration; adapt tone to subject",
        "music": "subtle and topic-appropriate; avoid masking speech",
        "sfx": "precise motion-graphics accents and restrained transitions",
        "mix": "voice-forward, controlled loudness and mobile-speaker clarity",
    },
    "generic": {
        "voice": "match audience, role and narrative intent",
        "music": "match emotional arc and leave dialogue space",
        "sfx": "motivated by action, setting and edit",
        "mix": "prioritize intelligibility and clean delivery",
    },
}

def get_audio_knowledge(project="generic"):
    key = str(project or "generic").strip().lower()
    profile = PROJECT_PROFILES.get(key, PROJECT_PROFILES["generic"])
    return {
        "schema_version": SCHEMA_VERSION,
        "project_profile": profile,
        "voice_acting": VOICE_ACTING,
        "persian_speech": PERSIAN_SPEECH,
        "sound_effects": SFX_LIBRARY,
        "foley_and_ambience": FOLEY_AND_AMBIENCE,
        "music_direction": MUSIC_DIRECTION,
        "mixing_mastering": MIXING_MASTERING,
        "synchronization": SYNCHRONIZATION,
        "quality_control": list(QUALITY_CONTROL),
    }

def plan_audio_cues(scenes, project="generic"):
    """Build a human-reviewable starter cue sheet from scene descriptions.

    Each scene may contain start, duration, description, dialogue and soundCue.
    No audio is generated here.
    """
    project_key = str(project or "generic").strip().lower()
    cues = []
    for index, scene in enumerate(scenes or []):
        if not isinstance(scene, dict):
            continue
        start = float(scene.get("start", 0))
        duration = float(scene.get("duration", 0))
        description = str(scene.get("description", scene.get("visual", "")))
        dialogue = str(scene.get("dialogue", ""))
        explicit = str(scene.get("soundCue", "")).strip()
        text = (description + " " + dialogue + " " + explicit).lower()
        if dialogue.strip():
            cues.append({"time_seconds": start, "scene": index + 1, "category": "voice", "cue": "dialogue_or_narration", "purpose": "primary spoken content", "duration_seconds": duration, "priority": "critical", "duck_music": True, "notes": "Check diction, pacing and Persian pronunciation."})
        rules = [
            (("jump", "پرش", "می‌پرد"), "movement", "soft_whoosh_then_landing", "support a visible jump and landing"),
            (("walk", "step", "قدم", "راه می‌رود"), "foley", "footsteps", "match visible foot contacts"),
            (("door", "در باز", "در بسته"), "foley", "door_movement", "sync to visible door action"),
            (("magic", "جادو", "انرژی", "نورانی"), "sfx", "soft_magical_shimmer", "support a fictional visual reveal"),
            (("transition", "تغییر صحنه", "wipe"), "transition", "soft_sweep", "bridge the edit"),
            (("chart", "نمودار", "data", "داده"), "sfx", "subtle_data_ticks", "accent important graphic reveals"),
        ]
        for keywords, category, cue, purpose in rules:
            if explicit and category == "transition":
                continue
            if any(word in text for word in keywords):
                cues.append({"time_seconds": start, "scene": index + 1, "category": category, "cue": cue, "purpose": purpose, "duration_seconds": min(max(duration, 0), 1.5), "priority": "medium", "duck_music": False, "notes": "Starter suggestion; verify against the actual cut."})
        if explicit and not any(c["scene"] == index + 1 and c["cue"] == explicit for c in cues):
            cues.append({"time_seconds": start, "scene": index + 1, "category": "custom", "cue": explicit, "purpose": "user or director supplied cue", "duration_seconds": min(max(duration, 0), 2.0), "priority": "medium", "duck_music": False, "notes": "Preserve the supplied cue; human review required."})
    cues.sort(key=lambda c: (c["time_seconds"], 0 if c["priority"] == "critical" else 1))
    return {"schema_version": SCHEMA_VERSION, "project_profile": PROJECT_PROFILES.get(project_key, PROJECT_PROFILES["generic"]), "requires_human_review": True, "cues": cues, "quality_checks": list(QUALITY_CONTROL)}
