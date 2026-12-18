"""Deterministic audio director using the shared sound-design knowledge."""
from audio_intelligence import get_audio_knowledge, plan_audio_cues

def run(data):
    data = data or {}
    project = data.get("project", "generic")
    scenes = data.get("scenes", [])
    knowledge = get_audio_knowledge(project)
    cue_sheet = plan_audio_cues(scenes, project)
    return {
        "agent": "audio-director",
        "status": "draft",
        "requires_human_review": True,
        "payload": {
            "project": project,
            "audio_direction": knowledge,
            "cue_sheet": cue_sheet,
            "mix_priority": knowledge["mixing_mastering"]["priority"],
            "qc_checklist": knowledge["quality_control"],
        },
    }
