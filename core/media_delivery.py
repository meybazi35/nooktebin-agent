"""User-choice contract for the two interchangeable media delivery paths."""
from __future__ import annotations

from core.media_gateway import MediaGatewayError, build_external_media_request
from core.scene_media_plan import build_scene_media_tasks, tasks_as_dicts


def media_delivery_choices(approved_production: dict) -> dict:
    """Expose the choice only after script and character-bible approval."""
    if not isinstance(approved_production, dict):
        raise MediaGatewayError("production must be an object")
    if approved_production.get("script_approved") is not True:
        raise MediaGatewayError("media source choice is available only after script approval")
    if not approved_production.get("character_bibles"):
        raise MediaGatewayError("character bibles must be completed before media source selection")
    script = approved_production.get("script")
    if not isinstance(script, dict) or not isinstance(script.get("scenes"), list) or not script["scenes"]:
        raise MediaGatewayError("completed script scenes are required")

    external = build_external_media_request(approved_production)
    scene_requirements = approved_production.get("scene_media_requirements", [])
    central_available = False
    central_reason = "No explicit per-scene media requirements are available."
    central_plan = []
    if isinstance(scene_requirements, list) and scene_requirements:
        central_plan = tasks_as_dicts(build_scene_media_tasks(scene_requirements, max_scenes=20))
        central_available = True
        central_reason = "Central internet intake can use the approved per-scene requirements."

    return {
        "status": "awaiting_user_media_source_choice",
        "question": "How would you like to supply the images for this production?",
        "choices": [
            {
                "id": "central_internet",
                "label": "Use the central internet media service",
                "eligible": central_available,
                "description": central_reason,
            },
            {
                "id": "external_zip",
                "label": "Generate images externally and import a ZIP",
                "eligible": True,
                "description": (
                    "Create a scene-by-scene prompt package. An external AI or image tool "
                    "creates the images; the returned ZIP is validated and imported into "
                    "the same project folders without the production runtime needing internet."
                ),
            },
        ],
        "project_id": external["project_id"],
        "central_scene_plan": central_plan if central_available else [],
        "external_request": external,
        "user_choice_required": True,
        "default_choice": None,
    }


def select_media_delivery(approved_production: dict, choice: str) -> dict:
    """Resolve the user's explicit choice; never silently choose a provider."""
    options = media_delivery_choices(approved_production)
    if choice == "central_internet":
        if not options["choices"][0]["eligible"]:
            raise MediaGatewayError("central internet intake is unavailable for this production")
        return {
            "status": "central_intake_selected",
            "project_id": options["project_id"],
            "scene_plan": options["central_scene_plan"],
            "requires_user_confirmation": False,
        }
    if choice == "external_zip":
        return {
            "status": "external_zip_selected",
            "project_id": options["project_id"],
            "request": options["external_request"],
            "requires_user_confirmation": True,
        }
    raise MediaGatewayError("user must explicitly choose central_internet or external_zip")



def media_delivery_after_central_failure(approved_production: dict, failure_summary: dict) -> dict:
    """Offer external ZIP as a user-approved fallback after central intake fails."""
    options = media_delivery_choices(approved_production)
    if not isinstance(failure_summary, dict) or not failure_summary:
        raise MediaGatewayError("a central intake failure summary is required")
    return {
        "status": "central_intake_failed",
        "project_id": options["project_id"],
        "message": (
            "Central media intake did not complete successfully. "
            "Would you like to prepare an external image-generation ZIP instead?"
        ),
        "failure_summary": failure_summary,
        "fallback_choice": {
            "id": "external_zip",
            "eligible": True,
            "request": options["external_request"],
        },
        "user_choice_required": True,
        "automatic_fallback": False,
    }
