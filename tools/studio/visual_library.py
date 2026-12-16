"""Planning helpers for the shared, approval-gated visual asset library."""
from __future__ import annotations

VISUAL_CATEGORIES = [
    {"key":"characters","kind":"image","query":"character","purpose":"Reusable character identity, proportions, palette and pose references"},
    {"key":"environments","kind":"image","query":"environment","purpose":"Scene-specific backgrounds and environment plates"},
    {"key":"vfx","kind":"motion_template","query":"visual effects","purpose":"Reusable transitions, particles, light, smoke and impact effects"},
    {"key":"typography","kind":"font","query":"font","purpose":"Licensed Persian and Latin font families and font pairing"},
    {"key":"audio","kind":"audio","query":"audio","purpose":"Licensed sound effects, ambience and music"},
]

def build_visual_library_plan(store, project_id, topic, limit_per_category=8):
    """Search approved shared/project resources first; report gaps without auto-approving assets."""
    categories = []
    for item in VISUAL_CATEGORIES:
        resources = store.search_resources(
            query=item["query"], kind=item["kind"], project_id=project_id,
            limit=limit_per_category,
        )
        categories.append({
            **item,
            "approved_resources": resources,
            "available": bool(resources),
            "next_step": "reuse_approved_resource" if resources else "request_or_create_asset",
        })
    return {
        "policy": "Search this shared library before requesting anything. Reuse only approved resources. "
                  "Do not assume a source or license is verified. Consolidate duplicate requests.",
        "topic": topic,
        "categories": categories,
        "missing_categories": [x["key"] for x in categories if not x["available"]],
        "human_review_required": True,
    }
