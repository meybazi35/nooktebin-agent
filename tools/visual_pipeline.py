"""Visual production sub-pipeline connected to the six-agent editorial core."""
import json
from pathlib import Path
from visual_agents.art_direction import run as run_art_direction
from visual_agents.storyboard import run as run_storyboard
from visual_agents.prompt_builder import run as run_prompt_builder

def run_visual_pipeline(editorial_result, style_profile=None):
    if not isinstance(editorial_result, dict):
        raise ValueError("editorial_result must be an object")
    outputs = {x.get("agent"): x for x in editorial_result.get("outputs", [])}
    script = outputs.get("yt-script")
    if not script:
        raise ValueError("The central editorial pipeline did not return yt-script.")
    brief = {"project": editorial_result.get("project", "Noktebin"),
             "topic": editorial_result.get("topic", "")}
    art = run_art_direction({"brief": brief, "style_profile": style_profile})
    board = run_storyboard({"script": script, "upstream": {"visual-art-director": art}})
    prompt = run_prompt_builder({"art_direction": art, "storyboard": board})
    result = {
        "project": brief["project"],
        "pipeline_status": "visual_prompt_ready_for_generation",
        "upstream_editorial_agents": [x.get("agent") for x in editorial_result.get("outputs", [])],
        "visual_agent_order": [art["agent"], board["agent"], prompt["agent"]],
        "handoff_mode": "sequential_full_output",
        "outputs": [art, board, prompt],
        "generation": {"provider": "Hugging Face ZeroGPU", "submitted": False,
                       "reason": "Prompt is prepared; image generation requires HF_TOKEN and an explicit workflow run."},
        "requires_human_review": True
    }
    return result

def write_visual_artifacts(editorial_path, visual_path, prompt_path):
    editorial = json.loads(Path(editorial_path).read_text(encoding="utf-8"))
    visual = run_visual_pipeline(editorial)
    Path(visual_path).write_text(json.dumps(visual, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prompt = visual["outputs"][-1]["payload"]["prompt"]
    Path(prompt_path).write_text(prompt + "\n", encoding="utf-8")
    return visual
