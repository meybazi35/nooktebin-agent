"""Strict registry for independent downstream content projects.

This module contains routing metadata only. It never shares project assets,
scripts, publishing data, or brand instructions across project boundaries.
"""
from __future__ import annotations

from copy import deepcopy


_PROJECTS = {
    "noktebin": {
        "project_id": "noktebin",
        "display_name": "Noktebin",
        "aliases": ("نکته‌بین", "نکته بین", "noktebin", "nooktebin"),
        "audience": "مخاطبان فارسی‌زبان علاقه‌مند به فناوری، رسانه و راستی‌آزمایی",
        "content_language": "Persian",
        "content_type": "evidence-first editorial short videos",
        "visual_language": "premium editorial motion graphics with layered compositions and kinetic typography",
        "assets_root": "assets/noktebin/",
        "data_root": "data/noktebin/",
        "pipeline_id": "noktebin_research_studio",
        "pipeline_status": "implemented_provider_gated",
    },
    "meellitoon": {
        "project_id": "meellitoon",
        "display_name": "MeelliToon",
        "aliases": ("میلی‌تون", "میلی تون", "meellitoon", "meelli toon"),
        "audience": "children ages 3–9",
        "content_language": "English",
        "content_type": "children's educational and storytelling animation",
        "visual_language": "expressive 2D illustrated characters staged in polished 3D-looking environments",
        "assets_root": "assets/meellitoon/",
        "data_root": "data/meellitoon/",
        "pipeline_id": "meellitoon_visual_studio",
        "pipeline_status": "foundation_only",
    },
}


class UnknownProjectError(ValueError):
    pass


def resolve_project(project_name: str) -> dict:
    """Resolve a project name or alias to an isolated, immutable-by-copy profile."""
    if not isinstance(project_name, str) or not project_name.strip():
        raise UnknownProjectError("A project name is required")
    needle = " ".join(project_name.casefold().strip().split())
    for profile in _PROJECTS.values():
        candidates = (profile["project_id"], profile["display_name"].casefold(), *profile["aliases"])
        if needle in {" ".join(value.casefold().split()) for value in candidates}:
            return deepcopy(profile)
    raise UnknownProjectError(f"Unknown project: {project_name}")


def list_projects() -> list[dict]:
    """Return safe routing metadata without exposing mutable registry objects."""
    return [deepcopy(profile) for profile in _PROJECTS.values()]


def require_implemented_pipeline(project_name: str) -> dict:
    """Resolve a project and fail closed if its downstream pipeline is not ready."""
    profile = resolve_project(project_name)
    if profile["pipeline_status"] != "implemented_provider_gated":
        raise NotImplementedError(
            f"{profile['display_name']} is registered but its production pipeline is not integrated yet"
        )
    return profile
