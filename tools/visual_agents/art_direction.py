"""Visual art-direction agent backed by the shared Visual Intelligence Engine."""
from copy import deepcopy
from visual_intelligence import get_style_profile, get_style_knowledge
from camera_language import get_camera_knowledge
from action_motion import get_action_knowledge
from character_performance import get_character_performance_knowledge
from knowledge_governance import build_knowledge_pack, attach_knowledge_receipt

def run(data):
    brief = data["brief"]
    project = brief.get("project", "Noktebin")
    profile = get_style_profile(project, data.get("style_profile"))
    knowledge = get_style_knowledge()
    camera = get_camera_knowledge()
    action_motion = get_action_knowledge()
    character_performance = get_character_performance_knowledge()
    return {
        "agent": "visual-art-director",
        "status": "draft",
        "requires_human_review": True,
        "payload": {
            "project": project,
            "style_profile": deepcopy(profile),
            "vie": {"schema_version": knowledge["schema_version"],
                    "matched_profile": profile.get("project", "Custom"),
                    "available_profiles": knowledge["available_profiles"],
                    "style_categories": knowledge["style_categories"]},
            "camera_language": camera,
            "action_motion": action_motion,
            "character_performance": character_performance,
            "design_constraints": ["No overlapping text/logo", "No watermark",
                                   "Keep all storyboard panels distinct",
                                   "Preserve supplied text exactly",
                                   "Respect project-specific character and brand continuity",
                                   "Every shot must have a narrative camera purpose",
                                   "Maintain screen direction, eyelines and spatial continuity",
                                   "Use readable anticipation, action, follow-through and settle for major movement",
                                   "Keep action fictional, stylized and non-graphic",
                                   "Preserve character model sheets, facial identity and costume continuity",
                                   "Coordinate body mechanics, facial acting, gestures, secondary motion and lip sync"]
        }
    }


# Governance wrapper: the required knowledge pack is loaded and attached on every run.
_run_art_direction = run
def run(data):
    result = _run_art_direction(data)
    project = data.get("brief", {}).get("project", "Noktebin")
    pack = build_knowledge_pack("visual-art-director", project)
    result["payload"]["knowledge_pack"] = pack
    return attach_knowledge_receipt("visual-art-director", result, pack,
        applied_rules=["visual identity", "camera grammar", "action staging", "character continuity"])
