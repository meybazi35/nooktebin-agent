"""Turn a structured scene plan into bounded media search tasks."""
from dataclasses import dataclass, asdict
from typing import Any, Iterable
import re


@dataclass(frozen=True)
class SceneMediaTask:
    scene_id: str
    query: str
    visual_purpose: str = ""
    must_verify: str = ""


def _safe_scene_id(value: str, fallback: str) -> str:
    value = (value or "").strip().lower()
    value = re.sub(r"[^a-z0-9_-]+", "-", value).strip("-_")
    return value[:40] or fallback


def build_scene_media_tasks(scene_plan: Iterable[dict], max_scenes: int = 20) -> list[SceneMediaTask]:
    """Validate scene inputs; never invent a query when one is absent."""
    if not isinstance(max_scenes, int) or max_scenes < 1 or max_scenes > 50:
        raise ValueError("max_scenes must be between 1 and 50")
    if not isinstance(scene_plan, list):
        raise ValueError("scene_plan must be a list")
    if not scene_plan:
        raise ValueError("scene_plan must contain at least one scene")
    if len(scene_plan) > max_scenes:
        raise ValueError(f"scene plan exceeds limit of {max_scenes} scenes")

    tasks = []
    used_ids = set()
    for index, scene in enumerate(scene_plan, start=1):
        if not isinstance(scene, dict):
            raise ValueError(f"scene {index} must be an object")
        query = scene.get("query")
        if not isinstance(query, str) or not query.strip():
            raise ValueError(f"scene {index} needs a non-empty media query")
        scene_id = _safe_scene_id(str(scene.get("scene_id", "")), f"scene-{index:02d}")
        if scene_id in used_ids:
            raise ValueError(f"duplicate scene_id: {scene_id}")
        used_ids.add(scene_id)
        tasks.append(SceneMediaTask(
            scene_id=scene_id,
            query=query.strip()[:300],
            visual_purpose=str(scene.get("visual_purpose", "")).strip()[:500],
            must_verify=str(scene.get("must_verify", "")).strip()[:500],
        ))
    return tasks


def tasks_as_dicts(tasks: list[SceneMediaTask]) -> list[dict[str, Any]]:
    return [asdict(task) for task in tasks]


def scene_plan_from_approved_discovery(brief) -> list[dict[str, Any]]:
    """Create media tasks only from explicit requirements in an approved brief."""
    from core.discovery import DiscoveryBrief

    if not isinstance(brief, DiscoveryBrief):
        raise TypeError("brief must be a DiscoveryBrief")
    if not brief.script_unlocked:
        raise ValueError("discovery brief must be complete and explicitly approved")
    requirements = brief.scene_media_requirements
    if not requirements:
        raise ValueError("approved brief contains no explicit scene media requirements")
    return tasks_as_dicts(build_scene_media_tasks(requirements, max_scenes=20))


def scene_plan_from_approved_discovery_data(data: dict) -> list[dict[str, Any]]:
    """Validate a serialized DiscoveryBrief before creating media search tasks."""
    if not isinstance(data, dict):
        raise TypeError("discovery data must be an object")
    # Discovery CLI output wraps the serialized brief with specialist outputs.
    if isinstance(data.get("brief"), dict):
        data = data["brief"]
    if data.get("status") != "discovery_complete" or data.get("user_approved") is not True:
        raise ValueError("serialized discovery brief must be complete and explicitly approved")
    requirements = data.get("scene_media_requirements")
    if not isinstance(requirements, list) or not requirements:
        raise ValueError("approved brief contains no explicit scene media requirements")
    return tasks_as_dicts(build_scene_media_tasks(requirements, max_scenes=20))
