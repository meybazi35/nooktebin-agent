"""Storyboard planning agent. Converts the approved script handoff into timed visual panels."""
def run(data):
    script = data["script"]
    payload = script.get("payload", {})
    shots = payload.get("shot_list", [])
    if len(shots) != 4:
        raise ValueError("The Noktebin promo storyboard requires exactly four shot-list beats.")
    panels = []
    for index, shot in enumerate(shots, 1):
        dialogue = next((x.get("dialogue", "") for x in payload.get("script_text", [])
                         if x.get("time") == shot.get("time")), "")
        panels.append({"panel": index, "time": shot["time"], "visual": shot["visual"],
                       "camera": shot.get("camera", ""), "on_screen_text": dialogue})
    return {"agent": "visual-storyboard", "status": "draft", "requires_human_review": True,
            "payload": {"layout": "2x2", "aspect_ratio": "1:1", "duration_seconds": 12,
                        "panels": panels}}
