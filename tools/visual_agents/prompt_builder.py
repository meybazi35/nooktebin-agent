"""Prompt assembly agent; preserves the approved storyboard and brand profile."""
def run(data):
    style = data["art_direction"]["payload"]["style_profile"]
    camera = data["art_direction"]["payload"].get("camera_language", {})
    action = data["art_direction"]["payload"].get("action_motion", {})
    performance = data["art_direction"]["payload"].get("character_performance", {})
    board = data["storyboard"]["payload"]
    p = []
    p.append("Create one premium 1:1 square storyboard sheet with four distinct cinematic panels in a perfectly aligned 2x2 grid for a 12-second Persian brand advertisement.")
    p.append("Brand identity: " + style["identity"] + ".")
    p.append("Palette: " + ", ".join(style["palette"]) + ".")
    p.append("Visual language: " + style["visual_language"] + ".")
    p.append("Brand symbol: " + style["symbol"] + ".")
    p.append("Typography: " + style["typography"] + ".")
    p.append("Continuity rules: " + "; ".join(style["continuity"]) + ".")
    p.append("CAMERA GRAMMAR: Choose framing (extreme wide, wide, medium-wide, medium, medium close-up, close-up, detail), angle (eye-level, high, low, overhead, Dutch only when motivated), movement (static, pan, tilt, dolly, truck, pedestal, crane, orbit, tracking, zoom, rack focus) and lens/focus to serve the story. State the subject and purpose of each move. A dolly physically moves the camera; a zoom changes focal length. Prefer one motivated move per shot; static is valid.")
    p.append("CAMERA CONTINUITY: Maintain the 180-degree line, screen direction, eyelines, geography and subject scale across adjacent shots. Use wide-to-medium-to-close coverage when it clarifies the action. Never let motion hide faces, exact Persian text, logos or key action.")
    p.append("ACTION ANIMATION GRAMMAR: Stage major motion as anticipation, action, accent, follow-through and settle. Use readable silhouettes, curved arcs, easing, overlap, visible weight on landings, and distinct motion signatures for each character. Keep one dominant action per character per beat. Fantasy props must stay aligned to the correct hand; trails follow the prop and fade after the motion. For group action, assign separate screen-space lanes and depth planes. Prefer theatrical blocks, evasions, light accents and energy effects; keep all action fictional and non-graphic.")
    p.append("ACTION TIMING: Start with a flexible 20/35/15/20/10 split for anticipation/action/accent/follow-through/settle, adapting to the intended rhythm. Do not animate every body part in unison.")
    p.append("CHARACTER PERFORMANCE: Apply the shared character performance library. Animate body mechanics with readable contact, center of gravity, anticipation, balance and recovery. Coordinate facial expression, gaze, head tilt, hand gestures and torso intention. Secondary motion (hair, cloth, ears, tail, wings and accessories) follows the primary motion with restrained overlap and settles naturally. Lip sync follows spoken syllables with clear broad mouth shapes and a natural resting pose during silence. Preserve approved face, proportions, costume, colors, markings and attachment points. Use intentional timing, spacing, holds, easing and follow-through.\")\n    p.append("2.5D RULE: For layered motion, separate foreground/midground/background and use restrained parallax and perspective. Do not call 2.5D full 3D.")
    for panel in board["panels"]:
        direction = panel.get("camera_direction", {})
        guidance = "; ".join(direction.get("guidance", []))
        model_camera_notes = panel.get("camera_notes", "")
        action_direction = panel.get("action_direction", {})
        performance_direction = panel.get("character_performance", {})
        model_performance_notes = panel.get("performance_notes", "")
        model_action_notes = panel.get("action_notes", "")
        p.append(f'PANEL {panel["panel"]} ({panel["time"]}): {panel["visual"]}. Camera: {panel["camera"]}. Camera intent: {guidance}. Additional cinematography notes: {model_camera_notes}. Action choreography: {action_direction}. Additional action notes: {model_action_notes}. Character performance direction: {performance_direction}. Additional acting notes: {model_performance_notes}. Exact Persian on-screen text: «{panel["on_screen_text"]}».')
    p.append("Strict requirements: correct Persian spelling and RTL layout; readable text; no random glyphs; no overlap; no duplicated logo; clean panel dividers; all four panels visible; no watermark.")
    prompt = "\\n\\n".join(p)
    return {"agent": "visual-prompt-builder", "status": "draft", "requires_human_review": True,
            "payload": {"prompt": prompt, "layout": board["layout"], "aspect_ratio": board["aspect_ratio"],
                        "panel_count": len(board["panels"]), "camera_curriculum_version": camera.get("schema_version", "1.0"),
                        "action_motion_curriculum_version": action.get("schema_version", "1.0"),
                        "character_performance_curriculum_version": performance.get("schema_version", "1.0")}}
