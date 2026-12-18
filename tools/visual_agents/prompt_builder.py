"""Prompt assembly agent; preserves the approved storyboard and brand profile."""
def run(data):
    style = data["art_direction"]["payload"]["style_profile"]
    board = data["storyboard"]["payload"]
    p = []
    p.append("Create one premium 1:1 square storyboard sheet with four distinct cinematic panels in a perfectly aligned 2x2 grid for a 12-second Persian brand advertisement.")
    p.append("Brand identity: " + style["identity"] + ".")
    p.append("Palette: " + ", ".join(style["palette"]) + ".")
    p.append("Visual language: " + style["visual_language"] + ".")
    p.append("Brand symbol: " + style["symbol"] + ".")
    p.append("Typography: " + style["typography"] + ".")
    p.append("Continuity rules: " + "; ".join(style["continuity"]) + ".")
    for panel in board["panels"]:
        p.append(f'PANEL {panel["panel"]} ({panel["time"]}): {panel["visual"]}. Camera: {panel["camera"]}. Exact Persian on-screen text: «{panel["on_screen_text"]}».')
    p.append("Strict requirements: correct Persian spelling and RTL layout; readable text; no random glyphs; no overlap; no duplicated logo; clean panel dividers; all four panels visible; no watermark.")
    prompt = "\n\n".join(p)
    return {"agent": "visual-prompt-builder", "status": "draft", "requires_human_review": True,
            "payload": {"prompt": prompt, "layout": board["layout"], "aspect_ratio": board["aspect_ratio"],
                        "panel_count": len(board["panels"])}}
