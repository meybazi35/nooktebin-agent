"""Canonical visual bible and harmless prop designs for original cartoon combat characters.

This module describes non-functional magical performance props only. It does not
specify real weapons, construction, materials, dimensions, or fighting techniques.
"""
from copy import deepcopy

from tools.cartoon_combat_engine import ARCHETYPES

CHARACTER_BIBLE_VERSION = "1.0"

CHARACTERS = {
    "fire": {
        "id": "ember", "name": "Ember", "archetype": "fire",
        "silhouette": "compact rounded sticker-ninja silhouette, oversized expressive head, short limbs",
        "face": "confident friendly eyes, thick curved brows, playful determined expression",
        "costume": "deep ember-red hood and tunic, orange scarf tails, gold trim, simple soft gloves and boots",
        "palette": ["#C9362B", "#FF8A32", "#F8C84A"],
        "signature_prop": "sunflare_orb",
        "performance": "bold readable gestures, broad curved movement arcs, buoyant landings",
        "continuity_locks": ["same hood shape", "same scarf length", "same gold trim", "same eye shape"],
    },
    "ice": {
        "id": "glacier", "name": "Glacier", "archetype": "ice",
        "silhouette": "slim rounded sticker-ninja silhouette, oversized expressive head, soft angular hood tips",
        "face": "calm bright eyes, relaxed brows, gentle confident smile",
        "costume": "ice-blue hood and tunic, white collar, silver-blue trim, soft mittens and boots",
        "palette": ["#77DDF4", "#DDF8FF", "#A9BBD0"],
        "signature_prop": "frost_prism",
        "performance": "smooth gliding transitions, precise held poses, delicate crystal-like flourishes",
        "continuity_locks": ["same hood tips", "same white collar", "same silver-blue trim", "same eye shape"],
    },
    "shadow": {
        "id": "violet", "name": "Violet", "archetype": "shadow",
        "silhouette": "small agile rounded sticker-ninja silhouette, oversized expressive head, soft curved hood",
        "face": "mischievous kind eyes, expressive brows, knowing half-smile",
        "costume": "deep-violet hood and tunic, magenta sash, plum gloves and boots, no sharp costume edges",
        "palette": ["#4C287E", "#9B59D0", "#E27BEA"],
        "signature_prop": "echo_ribbon",
        "performance": "playful silhouette swaps, quick pose accents, readable afterimage trails",
        "continuity_locks": ["same hood curve", "same magenta sash", "same plum gloves", "same eye shape"],
    },
    "lightning": {
        "id": "spark", "name": "Spark", "archetype": "lightning",
        "silhouette": "springy rounded sticker-ninja silhouette, oversized expressive head, soft zigzag hood crest",
        "face": "wide cheerful eyes, lively brows, energetic grin",
        "costume": "teal-and-lime hood and tunic, bright yellow piping, soft gloves and boots",
        "palette": ["#147E83", "#A6E84C", "#F5D94E"],
        "signature_prop": "glow_loop",
        "performance": "rhythmic bouncy pose changes, snappy pauses, friendly sparkle accents",
        "continuity_locks": ["same soft zigzag crest", "same yellow piping", "same teal boots", "same eye shape"],
    },
}

MAGIC_PROPS = {
    "sunflare_orb": {
        "owner": "fire", "name": "Sunflare Orb",
        "form": "small floating golden light sphere with a soft orange halo",
        "function": "hovers, pulses, and releases a harmless warm light ripple",
        "animation": "gentle bob, two light pulses, expands into a feather-shaped glow that fades",
        "safety": "light-only magical prop; no heat, flame contact, projectile, impact, or physical weapon function",
    },
    "frost_prism": {
        "owner": "ice", "name": "Frost Prism",
        "form": "rounded translucent cyan crystal ornament with fully softened corners",
        "function": "floats and scatters tiny light-reflecting snowflake sparkles",
        "animation": "slow quarter-turn, crystalline shimmer, dissolves into harmless confetti-like snow sparkles",
        "safety": "soft-edged decorative light prop; never sharp, thrown, launched, or used to strike",
    },
    "echo_ribbon": {
        "owner": "shadow", "name": "Echo Ribbon",
        "form": "floating violet fabric-like light ribbon with rounded ends",
        "function": "draws a looping afterimage and briefly frames a character silhouette",
        "animation": "smooth loop around empty space, makes a duplicate shadow outline, then vanishes",
        "safety": "non-contact visual trail; never binds, restrains, trips, or touches another character",
    },
    "glow_loop": {
        "owner": "lightning", "name": "Glow Loop",
        "form": "large flexible-looking teal and lime luminous ring, visibly made of light",
        "function": "floats beside the character and creates a rhythmic sparkle halo",
        "animation": "gentle orbit in open air, three rhythmic flashes, expands into a soft glowing outline",
        "safety": "light-only decorative ring; no electricity, shock, projectile, collision, or restraint",
    },
}

GLOBAL_VISUAL_LOCKS = [
    "original friendly sticker-cartoon characters; no resemblance to existing game franchises",
    "large readable eyes and rounded non-threatening silhouettes",
    "no blades, firearms, bows, explosive devices, realistic weapons, or weapon handling",
    "props are non-contact magical light ornaments and never strike or restrain anyone",
    "consistent costume, face, palette, scale, and prop identity in every shot",
    "all four characters remain safe and unharmed; end with a friendly group pose",
]


def get_character_bible():
    return {
        "version": CHARACTER_BIBLE_VERSION,
        "characters": deepcopy(CHARACTERS),
        "props": deepcopy(MAGIC_PROPS),
        "global_visual_locks": list(GLOBAL_VISUAL_LOCKS),
    }


def build_character_sheet_prompts(project="generic"):
    """Return one production-ready image prompt per original character."""
    if project not in {"generic", "noktebin", "meellitoon"}:
        raise ValueError("project must be generic, noktebin, or meellitoon")
    prompts = {}
    for key, character in CHARACTERS.items():
        prop = MAGIC_PROPS[character["signature_prop"]]
        prompts[key] = {
            "character_id": character["id"],
            "project": project,
            "positive_prompt": (
                f"Create an original full-body 2D sticker-cartoon character turnaround and expression sheet "
                f"for {character['name']}. {character['silhouette']}. Face: {character['face']}. "
                f"Costume: {character['costume']}. Palette: {', '.join(character['palette'])}. "
                f"Performance personality: {character['performance']}. Include front, three-quarter, "
                f"profile and back views, plus five clear facial expressions. Show the signature magical "
                f"prop {prop['name']}: {prop['form']}. {prop['animation']}. Clean bold outlines, "
                f"flat polished 2D colors, consistent proportions, white neutral background, no text."
            ),
            "negative_prompt": (
                "photorealism, gore, injury, threatening realism, blades, guns, real weapons, "
                "weapon handling, sharp prop edges, franchise lookalikes, costume variation, extra limbs"
            ),
            "continuity_locks": list(character["continuity_locks"]),
            "prop_id": character["signature_prop"],
            "prop_safety": prop["safety"],
            "human_review_required": True,
        }
    return prompts
