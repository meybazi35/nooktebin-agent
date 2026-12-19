"""Storyboard planning agent. Converts an approved script handoff into timed visual panels."""
from camera_language import describe_camera, get_camera_knowledge
from action_motion import describe_action, get_action_knowledge
from character_performance import describe_character_performance, get_character_performance_knowledge
from knowledge_governance import build_knowledge_pack, attach_knowledge_receipt


def run(data):
    script = data["script"]
    payload = script.get("payload", {})
    shots = payload.get("shot_list", [])
    if len(shots) != 4:
        raise ValueError("The storyboard requires exactly four shot-list beats.")
    duration = data.get("duration_seconds", 12)
    aspect_ratio = data.get("aspect_ratio", "1:1")
    if not isinstance(duration, int) or duration < 1:
        raise ValueError("duration_seconds must be a positive integer")
    panels = []
    for index, shot in enumerate(shots, 1):
        dialogue = next((x.get("dialogue", "") for x in payload.get("script_text", [])
                         if x.get("time") == shot.get("time")), "")
        camera = shot.get("camera", "")
        panels.append({"panel": index, "time": shot["time"], "visual": shot["visual"],
                       "camera": camera, "camera_direction": describe_camera(camera),
                       "action_direction": describe_action(shot["visual"]),
                       "character_performance": describe_character_performance(shot["visual"] + " " + dialogue),
                       "on_screen_text": dialogue})
    result = {"agent": "visual-storyboard", "status": "draft", "requires_human_review": True,
              "payload": {"layout": "2x2", "aspect_ratio": aspect_ratio, "duration_seconds": duration,
                          "camera_curriculum_version": get_camera_knowledge()["schema_version"],
                          "action_motion_curriculum_version": get_action_knowledge()["schema_version"],
                          "character_performance_curriculum_version": get_character_performance_knowledge()["schema_version"],
                          "sequence_camera_checks": [
                              "Preserve 180-degree line and screen direction where applicable",
                              "Vary shot size only when it improves information or emotion",
                              "Use motivated movement; static framing is valid",
                              "Keep all essential text, faces and actions visible",
                              "Stage major movements with anticipation, action, follow-through and settle",
                              "Keep fictional action non-graphic and silhouettes spatially distinct",
                              "Coordinate body mechanics, face, gaze, gesture, dialogue and secondary motion",
                              "Preserve approved character model sheets and identity across panels"
                          ],
                          "panels": panels}}
    project = data.get("project", "Noktebin")
    pack = build_knowledge_pack("visual-storyboard", project)
    result["payload"]["knowledge_pack"] = pack
    return attach_knowledge_receipt("visual-storyboard", result, pack,
        applied_rules=["camera continuity", "action readability", "character performance"])
