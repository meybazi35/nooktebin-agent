"""Deterministic audio director using the shared sound-design knowledge."""
from audio_intelligence import get_audio_knowledge, plan_audio_cues
from knowledge_governance import build_knowledge_pack, attach_knowledge_receipt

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


_run_audio_director = run
def run(data):
    data = data or {}
    result = _run_audio_director(data)
    project = data.get("project", "generic")
    pack = build_knowledge_pack("audio-director", project)
    result["payload"]["knowledge_pack"] = pack
    return attach_knowledge_receipt("audio-director", result, pack,
        applied_rules=["voice intelligibility", "Persian pronunciation review", "motivated SFX", "mix priority", "audio QC"])


def run_with_telemetry(data, event_log_path, run_id=None):
    """Run the audio director and append its compact deterministic audit event."""
    from knowledge_event_store import record_agent_output
    result = run(data)
    project = (data or {}).get("project", "generic")
    event = record_agent_output(event_log_path, result, project=project, run_id=run_id)
    result["telemetry"] = {
        "event_type": event["event_type"],
        "run_id": event["run_id"],
        "event_written": True,
        "semantic_review": "not_performed",
    }
    return result
