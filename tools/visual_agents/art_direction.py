"""Visual art-direction agent. Uses the project identity profile; no external calls."""
from copy import deepcopy

def run(data):
    brief = data["brief"]
    project = brief.get("project", "Noktebin")
    profile = data.get("style_profile") or {
        "project": "Noktebin",
        "identity": "آگاهی، تفکر نقادانه و راستی‌آزمایی",
        "palette": ["deep navy", "electric blue", "cyan", "white"],
        "visual_language": "premium cinematic motion graphics, polished 2.5D, glassmorphism, refined editorial hierarchy",
        "symbol": "modern eye symbol",
        "typography": "Persian RTL, high legibility, exact spelling, generous spacing",
        "continuity": ["same eye symbol in all brand appearances", "consistent palette", "no duplicate logo"]
    }
    return {
        "agent": "visual-art-director",
        "status": "draft",
        "requires_human_review": True,
        "payload": {"project": project, "style_profile": deepcopy(profile),
                    "design_constraints": ["No overlapping text/logo", "No watermark",
                                           "Keep all four panels distinct", "Preserve Persian text exactly"]}
    }
