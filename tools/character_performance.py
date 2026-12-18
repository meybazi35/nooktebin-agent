"""Shared Character Performance & Animation Library.

A deterministic production knowledge base for expressive, readable character animation.
It describes animation craft, not medical, physical-training, or combat instruction.
"""
SCHEMA_VERSION = "1.0"

BODY_MECHANICS = {
    "walk_cycle": ["contact", "down", "passing", "up"],
    "run_cycle": ["contact", "compression", "flight", "recovery"],
    "jump": ["anticipation", "takeoff", "apex", "descent", "landing", "settle"],
    "sit_stand": ["weight_shift", "preparation", "main_transition", "balance_recovery"],
    "turn": ["eye_lead", "head_turn", "torso_follow", "hip_follow", "settle"],
    "balance": ["center_of_mass", "supporting_pose", "counterbalance", "recovery"],
    "principles": ["clear foot contact", "readable center of gravity", "pose-to-pose silhouette", "acceleration and deceleration", "overlapping body parts", "consistent proportions"],
}

FACIAL_ACTING = {
    "channels": ["brows", "eyelids", "gaze", "cheeks", "mouth", "jaw", "head_tilt"],
    "emotion_sets": {
        "joy": ["softened brows", "bright eyes", "raised cheeks", "open or smiling mouth"],
        "sadness": ["inner brows raised", "slower gaze", "subtle mouth downturn", "head slightly lowered"],
        "surprise": ["raised brows", "widened eyes", "brief mouth opening", "short held pose"],
        "curiosity": ["focused gaze", "slight head tilt", "one brow subtly raised"],
        "anger_stylized": ["brows drawn inward", "focused gaze", "firm mouth", "controlled pose; avoid threatening realism"],
        "confusion": ["asymmetric brows", "small head tilt", "brief gaze shift"],
        "fear_mild": ["widened attentive eyes", "raised brows", "small recoil", "age-appropriate non-graphic staging"],
    },
    "rules": ["animate eyes and brows before or with the mouth when motivated", "avoid changing face identity", "keep expressions readable at target shot size", "use small transitions rather than instant face swaps", "match expression intensity to story tone"],
}

GESTURE_ACTING = {
    "families": {
        "explaining": ["open palm", "measured hand beat", "look toward subject"],
        "thinking": ["gaze shift", "small head tilt", "hand near chin as a simple pose"],
        "greeting": ["arm lift", "wrist wave", "friendly eye contact"],
        "celebrating": ["arms rise", "torso opens", "brief held pose"],
        "hesitating": ["partial reach", "pause", "hand retracts"],
        "listening": ["still torso", "attentive gaze", "small nod"],
        "pointing": ["clear arm line", "direct gaze", "hold long enough to read"],
    },
    "rules": ["gesture should support dialogue or intention", "hands must remain attached to arms", "avoid arbitrary repeated waving", "use readable negative space around hands", "coordinate gaze, head and gesture"],
}

SECONDARY_MOTION = {
    "systems": {
        "hair": "lags behind head turns and settles with soft overlap",
        "cloth": "follows torso acceleration, then ripples and settles",
        "ears": "react subtly to head motion and emotion",
        "tail": "counterbalances turns and continues after the torso stops",
        "wings": "use clear open, flap and rest poses with consistent attachment",
        "accessories": "follow the body with restrained delayed motion",
    },
    "rules": ["secondary motion follows primary motion; it does not lead without motivation", "use restrained amplitude", "preserve attachment points and silhouette", "avoid perpetual motion when the character is still", "settle before the next major action when readability requires it"],
}

LIP_SYNC = {
    "viseme_groups": {
        "closed": ["M", "B", "P"],
        "teeth_lip": ["F", "V"],
        "wide_open": ["AA", "AE"],
        "rounded": ["OO", "W"],
        "neutral": ["rest", "silence", "most transitions"],
    },
    "rules": ["align mouth changes to spoken syllable timing, not every audio frame", "favor clear broad mouth shapes at small screen sizes", "keep jaw motion coordinated with the mouth", "preserve the character's facial design", "use a closed resting mouth during silence unless acting requires otherwise", "for Persian dialogue, prioritize natural syllable timing and readable broad shapes over literal phoneme-by-phoneme over-animation"],
}

TIMING_SPACING = {
    "principles": ["anticipation", "ease-in", "ease-out", "holds", "overlap", "follow-through", "settle"],
    "guidance": "Use fewer drawings/poses for deliberate holds and more closely spaced poses for fast motion; timing must serve weight, emotion and readability.",
    "avoid": ["uniform speed on every movement", "instant pose changes without transition", "all body parts starting and stopping simultaneously"],
}

CHARACTER_CONTINUITY = [
    "Keep face, body proportions, costume, colors, markings and accessories consistent across shots.",
    "Preserve character scale and screen position logic unless the camera or story motivates a change.",
    "Maintain hand, foot, tail, wing and accessory attachment points.",
    "Do not invent extra limbs, fingers, costume pieces or facial features.",
    "Use a model sheet or approved reference as canonical identity; do not silently redesign.",
    "Keep eye direction consistent with the subject of attention.",
]

QUALITY_CHECKS = [
    "The action reads clearly as a silhouette.",
    "Body mechanics show contact, balance and believable weight for the chosen style.",
    "Face conveys the intended emotion without identity drift.",
    "Gaze, head, gesture and dialogue support the same intention.",
    "Secondary motion follows the primary action and settles naturally.",
    "Mouth shapes are timed to dialogue and rest naturally during silence.",
    "Character proportions, costume and attachment points remain consistent.",
    "Motion has intentional timing, spacing, holds and easing.",
    "The animation is readable at the final delivery size and frame rate.",
]

def get_character_performance_knowledge():
    return {
        "schema_version": SCHEMA_VERSION,
        "body_mechanics": BODY_MECHANICS,
        "facial_acting": FACIAL_ACTING,
        "gesture_acting": GESTURE_ACTING,
        "secondary_motion": SECONDARY_MOTION,
        "lip_sync": LIP_SYNC,
        "timing_spacing": TIMING_SPACING,
        "character_continuity": list(CHARACTER_CONTINUITY),
        "quality_checks": list(QUALITY_CHECKS),
    }

def describe_character_performance(description):
    """Classify a shot brief and return focused performance guidance."""
    raw = str(description or "")
    s = raw.lower()
    modules = []
    terms = {
        "body_mechanics": ("walk", "run", "jump", "land", "sit", "stand", "turn", "راه", "دو", "پرش", "فرود", "نشستن", "بلند", "چرخش"),
        "facial_acting": ("face", "expression", "emotion", "smile", "smil", "cry", "surprise", "چهره", "احساس", "لبخند", "تعجب", "غم", "خشم"),
        "gesture_acting": ("gesture", "hand", "wave", "point", "greet", "دست", "اشاره", "سلام", "ژست"),
        "secondary_motion": ("hair", "cloth", "tail", "ear", "wing", "cape", "مو", "لباس", "دم", "گوش", "بال", "شنل"),
        "lip_sync": ("dialogue", "speaks", "talk", "voice", "lip", "دیالوگ", "صحبت", "حرف", "صدا", "گفتگو"),
        "timing_spacing": ("slow", "fast", "pause", "hold", "rhythm", "آهسته", "سریع", "مکث", "ریتم"),
    }
    for module, keywords in terms.items():
        if any(word in s for word in keywords):
            modules.append(module)
    if not modules:
        modules = ["body_mechanics", "facial_acting", "gesture_acting"]
    knowledge = get_character_performance_knowledge()
    focused = {name: knowledge[name] for name in modules}
    return {
        "source_description": raw,
        "modules": modules,
        "guidance": focused,
        "continuity_rules": list(CHARACTER_CONTINUITY),
        "quality_checks": list(QUALITY_CHECKS),
    }
