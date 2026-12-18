"""Shared Visual Intelligence Engine (VIE): reusable style and production knowledge.

Profiles are project adapters; visual principles and validation stay shared.
This first version is a deterministic, extensible registry with no external calls.
"""
from copy import deepcopy

SCHEMA_VERSION = "1.0"

STYLE_PROFILES = {
    "noktebin": {
        "project": "Noktebin",
        "identity": "آگاهی، تفکر نقادانه و راستی‌آزمایی",
        "palette": ["deep navy", "electric blue", "cyan", "white"],
        "visual_language": "premium cinematic motion graphics, polished 2.5D, glassmorphism, refined editorial hierarchy",
        "symbol": "modern eye symbol",
        "typography": "Persian RTL, high legibility, exact spelling, generous spacing",
        "continuity": ["same eye symbol in all brand appearances", "consistent palette", "no duplicate logo"],
        "motion_principles": ["clear visual hierarchy", "purposeful transitions", "readable hold for key message"],
        "avoid": ["clutter", "unreadable Persian text", "decorative elements competing with the message"],
    },
    "meellitoon": {
        "project": "MeelliToon",
        "identity": "شادی، کنجکاوی، یادگیری و قصه‌گویی کودکانه",
        "palette": ["vivid orange", "sky blue", "leaf green", "sunny yellow", "warm cream"],
        "visual_language": "polished bright 2D children's cartoon, expressive rounded characters, colorful storybook environments",
        "symbol": "official MeelliToon logo and recurring orange fox mascot",
        "typography": "simple, highly legible child-friendly typography; preserve requested language and spelling",
        "continuity": ["keep recurring character faces, proportions and outfits consistent", "keep the official MeelliToon logo visible when requested", "do not add unrequested characters or plot changes"],
        "motion_principles": ["clear readable actions", "expressive character poses", "age-appropriate gentle pacing"],
        "avoid": ["scary imagery", "visual clutter", "unapproved story changes", "inconsistent character design"],
    },
    "generic": {
        "project": "Generic",
        "identity": "clear communication and coherent visual storytelling",
        "palette": ["balanced primary", "supporting neutral", "high-contrast accent"],
        "visual_language": "clean contemporary visual storytelling with consistent composition",
        "symbol": "project logo only when supplied",
        "typography": "high legibility; preserve exact supplied text",
        "continuity": ["consistent palette", "consistent logo treatment", "stable visual language"],
        "motion_principles": ["one dominant idea per shot", "purposeful transitions", "readable key moments"],
        "avoid": ["clutter", "unrequested text", "unverified brand elements"],
    },
}

STYLE_CATEGORIES = {
    "2d_animation": {"use_for": "character-led animation and explainers", "constraints": ["stable character model", "consistent line and shading style"]},
    "2_5d_motion": {"use_for": "editorial explainers and brand promos", "constraints": ["depth supports hierarchy", "avoid fake interface text"]},
    "3d_animation": {"use_for": "volumetric character and product scenes", "constraints": ["consistent materials", "stable proportions"]},
    "flat_vector": {"use_for": "infographics and simple educational scenes", "constraints": ["limited palette", "clear icon semantics"]},
    "cinematic_live_action": {"use_for": "realistic brand and documentary scenes", "constraints": ["plausible lighting", "continuity across shots"]},
}

def normalize_project(project):
    value = str(project or "generic").strip().lower().replace("-", "").replace("_", "").replace(" ", "")
    if value in ("noktebin", "نکتهبین"):
        return "noktebin"
    if value in ("meellitoon", "meellitoon", "میلیتُون", "میلیتون"):
        return "meellitoon"
    return "generic"

def get_style_profile(project, override=None):
    """Return a validated copy of the requested project style profile."""
    if override is not None:
        if not isinstance(override, dict):
            raise ValueError("style_profile must be an object")
        profile = deepcopy(override)
    else:
        key = normalize_project(project)
        profile = deepcopy(STYLE_PROFILES[key])
    required = ("identity", "palette", "visual_language", "symbol", "typography", "continuity")
    missing = [field for field in required if field not in profile]
    if missing:
        raise ValueError("style profile missing required fields: " + ", ".join(missing))
    if not isinstance(profile["palette"], list) or not profile["palette"]:
        raise ValueError("style profile palette must be a non-empty list")
    return profile

def get_style_knowledge():
    return {"schema_version": SCHEMA_VERSION,
            "style_categories": deepcopy(STYLE_CATEGORIES),
            "available_profiles": sorted(STYLE_PROFILES)}
