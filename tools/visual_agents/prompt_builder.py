"""Prompt assembly agent; preserves the approved storyboard and brand profile."""
from knowledge_governance import build_knowledge_pack, attach_knowledge_receipt


def _compact_direction(value, kind):
    if not isinstance(value, dict):
        return str(value).strip() if value else ""
    parts = []
    for key in ("families", "modules", "principles"):
        items = value.get(key)
        if isinstance(items, list) and items:
            parts.append(key.replace("_", " ") + ": " + ", ".join(str(x) for x in items))
    guidance = value.get("guidance")
    if isinstance(guidance, list) and guidance:
        parts.extend(str(x) for x in guidance)
    elif isinstance(guidance, dict):
        if kind == "performance":
            for module, detail in guidance.items():
                if isinstance(detail, dict):
                    principles = detail.get("principles", [])
                    if principles:
                        parts.append(module.replace("_", " ") + ": " + ", ".join(str(x) for x in principles))
                    else:
                        parts.append(module.replace("_", " "))
                elif isinstance(detail, list):
                    parts.append(module.replace("_", " ") + ": " + ", ".join(str(x) for x in detail[:4]))
        else:
            parts.extend(str(k).replace("_", " ") for k in guidance.keys())
    beats = value.get("timing_beats")
    if isinstance(beats, list) and beats:
        parts.append("timing: " + ", ".join(str(x.get("name", "")) for x in beats if isinstance(x, dict)))
    return "; ".join(x for x in parts if x)


def run(data):
    style = data["art_direction"]["payload"]["style_profile"]
    camera = data["art_direction"]["payload"].get("camera_language", {})
    action = data["art_direction"]["payload"].get("action_motion", {})
    performance = data["art_direction"]["payload"].get("character_performance", {})
    board = data["storyboard"]["payload"]
    p = []
    p.append(f'Create one premium {board["aspect_ratio"]} storyboard sheet with four distinct cinematic panels in a perfectly aligned 2x2 grid for a {board["duration_seconds"]}-second brand promo.')
    p.append("Brand identity: " + style["identity"] + ".")
    p.append("Palette: " + ", ".join(style["palette"]) + ".")
    p.append("Visual language: " + style["visual_language"] + ".")
    p.append("Brand symbol: " + style["symbol"] + ".")
    p.append("Typography: " + style["typography"] + ".")
    p.append("Continuity rules: " + "; ".join(style["continuity"]) + ".")
    p.append("CAMERA GRAMMAR: Choose framing, angle, movement, lens/focus and composition to serve story purpose. Distinguish a physical dolly from a focal-length zoom. Prefer one motivated move per shot; static is valid.")
    p.append("CAMERA CONTINUITY: Maintain the 180-degree line, screen direction, eyelines, geography and subject scale. Never let motion hide faces, exact Persian text, logos or key action.")
    p.append("ACTION ANIMATION GRAMMAR: Stage major motion as anticipation, action, accent, follow-through and settle. Use readable silhouettes, curved arcs, easing, overlap and visible weight. Keep one dominant action per character per beat. Fantasy props stay aligned to the correct hand; trails follow the prop and fade. For group action, assign separate screen-space lanes and depth planes. Keep action fictional and non-graphic.")
    p.append("ACTION TIMING: Start with a flexible 20/35/15/20/10 split for anticipation/action/accent/follow-through/settle, adapting to rhythm. Do not animate every body part in unison.")
    p.append("CHARACTER PERFORMANCE: Apply the shared character performance library. Animate body mechanics with readable contact, center of gravity, anticipation, balance and recovery. Coordinate facial expression, gaze, head tilt, hand gestures and torso intention. Secondary motion follows primary motion with restrained overlap and settles naturally. Lip sync follows spoken syllables with clear broad mouth shapes and a natural resting pose during silence. Preserve approved face, proportions, costume, colors, markings and attachment points. Use intentional timing, spacing, holds, easing and follow-through.")
    p.append("2.5D RULE: For layered motion, separate foreground/midground/background and use restrained parallax and perspective. Do not call 2.5D full 3D.")
    for panel in board["panels"]:
        direction = panel.get("camera_direction", {})
        guidance = "; ".join(direction.get("guidance", [])) if isinstance(direction, dict) else ""
        details = [
            f'PANEL {panel["panel"]} ({panel["time"]}): {panel["visual"]}',
            "Camera: " + str(panel.get("camera", "")),
        ]
        if guidance:
            details.append("Camera intent: " + guidance)
        if panel.get("camera_notes"):
            details.append("Additional cinematography notes: " + str(panel["camera_notes"]))
        action_text = _compact_direction(panel.get("action_direction", {}), "action")
        if action_text:
            details.append("Action choreography: " + action_text)
        if panel.get("action_notes"):
            details.append("Additional action notes: " + str(panel["action_notes"]))
        performance_text = _compact_direction(panel.get("character_performance", {}), "performance")
        if performance_text:
            details.append("Character performance: " + performance_text)
        if panel.get("performance_notes"):
            details.append("Additional acting notes: " + str(panel["performance_notes"]))
        details.append("Exact Persian on-screen text: «" + str(panel.get("on_screen_text", "")) + "»")
        p.append(". ".join(details) + ".")
    p.append("Strict requirements: correct Persian spelling and RTL layout; readable text; no random glyphs; no overlap; no duplicated logo; clean panel dividers; all four panels visible; no watermark.")
    prompt = "\n\n".join(p)
    result = {"agent": "visual-prompt-builder", "status": "draft", "requires_human_review": True,
              "payload": {"prompt": prompt, "layout": board["layout"], "aspect_ratio": board["aspect_ratio"],
                          "panel_count": len(board["panels"]), "duration_seconds": board["duration_seconds"],
                          "camera_curriculum_version": camera.get("schema_version", "1.0"),
                          "action_motion_curriculum_version": action.get("schema_version", "1.0"),
                          "character_performance_curriculum_version": performance.get("schema_version", "1.0")}}
    project = data.get("art_direction", {}).get("payload", {}).get("project", "Noktebin")
    pack = build_knowledge_pack("visual-prompt-builder", project)
    result["payload"]["knowledge_pack"] = pack
    return attach_knowledge_receipt("visual-prompt-builder", result, pack,
        applied_rules=["style canon", "camera grammar", "action motion", "character performance"])
