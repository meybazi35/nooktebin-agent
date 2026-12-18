"""Visual production sub-pipeline connected to the six-agent editorial core."""
import json
from pathlib import Path

from visual_agents.art_direction import run as run_art_direction
from visual_agents.storyboard import run as run_storyboard
from visual_agents.prompt_builder import run as run_prompt_builder
from visual_agents.model_adapter import enhance as enhance_visual_draft, is_enabled
from knowledge_governance import audit_pipeline
from knowledge_auditor import audit_pipeline as audit_knowledge_compliance
from knowledge_event_store import append_audit_event, read_audit_events
from knowledge_dashboard import build_dashboard, render_markdown


def _apply_model(agent, topic, inputs, output):
    """Apply a constrained model refinement; keep the deterministic draft on any failure."""
    baseline = output["payload"]
    result = dict(output)
    result["warnings"] = list(output.get("warnings", []))
    if not is_enabled():
        result["execution"] = {"mode": "deterministic_fallback", "model_used": False}
        return result
    try:
        candidate = enhance_visual_draft(agent, topic, inputs, baseline)
        if not isinstance(candidate, dict):
            raise ValueError("Model returned no payload")
        if agent == "visual-art-director":
            # The shared VIE profile is canonical and cannot be model-overwritten.
            if candidate.get("style_profile") != baseline["style_profile"]:
                raise ValueError("Model attempted to alter the canonical style profile")
            if candidate.get("vie") != baseline["vie"]:
                raise ValueError("Model attempted to alter VIE metadata")
            if candidate.get("design_constraints") != baseline["design_constraints"]:
                raise ValueError("Model attempted to alter mandatory design constraints")
            merged = dict(baseline)
            for key in ("creative_direction", "composition", "lighting", "typography_notes", "camera_strategy", "motion_strategy"):
                if key in candidate:
                    merged[key] = candidate[key]
        elif agent == "visual-storyboard":
            original = baseline["panels"]
            revised = candidate.get("panels")
            if not isinstance(revised, list) or len(revised) != len(original):
                raise ValueError("Model changed the four-panel storyboard structure")
            merged_panels = []
            for old, new in zip(original, revised):
                if not isinstance(new, dict):
                    raise ValueError("Invalid storyboard panel")
                for locked in ("panel", "time", "visual", "camera", "on_screen_text"):
                    if new.get(locked) != old.get(locked):
                        raise ValueError("Model changed locked storyboard content: " + locked)
                panel = dict(old)
                if "visual_notes" in new:
                    panel["visual_notes"] = new["visual_notes"]
                if "camera_notes" in new:
                    if not isinstance(new["camera_notes"], str):
                        raise ValueError("camera_notes must be a string")
                    panel["camera_notes"] = new["camera_notes"]
                if "action_notes" in new:
                    if not isinstance(new["action_notes"], str):
                        raise ValueError("action_notes must be a string")
                    panel["action_notes"] = new["action_notes"]
                if "performance_notes" in new:
                    if not isinstance(new["performance_notes"], str):
                        raise ValueError("performance_notes must be a string")
                    panel["performance_notes"] = new["performance_notes"]
                if "transition_notes" in new:
                    panel["transition_notes"] = new["transition_notes"]
                merged_panels.append(panel)
            merged = dict(baseline)
            merged["panels"] = merged_panels
            for key in ("overall_visual_notes", "transition_strategy"):
                if key in candidate:
                    merged[key] = candidate[key]
        elif agent == "visual-prompt-builder":
            prompt = candidate.get("prompt")
            if not isinstance(prompt, str) or not prompt.strip():
                raise ValueError("Model prompt is empty")
            # Locked brand and storyboard strings must remain present verbatim.
            required = [baseline["prompt"]]
            # Require all original prompt content to survive; model may only append clarity.
            if not all(token in prompt for token in required):
                raise ValueError("Model removed or altered locked prompt content")
            merged = dict(baseline)
            merged["prompt"] = prompt
        else:
            raise ValueError("Unknown visual agent")
        result["payload"] = merged
        result["execution"] = {"mode": "model_assisted", "model_used": True}
    except Exception as exc:
        # Never leak provider response bodies or credentials into artifacts.
        result["execution"] = {"mode": "deterministic_fallback", "model_used": False}
        result["warnings"].append("مدل بصری استفاده نشد؛ خروجی پایه حفظ شد: " + str(exc))
    result["requires_human_review"] = True
    return result


def run_visual_pipeline(editorial_result, style_profile=None):
    if not isinstance(editorial_result, dict):
        raise ValueError("editorial_result must be an object")
    outputs = {x.get("agent"): x for x in editorial_result.get("outputs", [])}
    script = outputs.get("yt-script")
    if not script:
        raise ValueError("The central editorial pipeline did not return yt-script.")
    topic = editorial_result.get("topic", "")
    brief = {"project": editorial_result.get("project", "Noktebin"), "topic": topic}
    art = run_art_direction({"brief": brief, "style_profile": style_profile})
    art = _apply_model("visual-art-director", topic, {"brief": brief}, art)
    board = run_storyboard({"script": script, "upstream": {"visual-art-director": art}})
    board = _apply_model("visual-storyboard", topic,
                         {"script": script, "art_direction": art["payload"]}, board)
    prompt = run_prompt_builder({"art_direction": art, "storyboard": board})
    prompt = _apply_model("visual-prompt-builder", topic,
                          {"art_direction": art["payload"], "storyboard": board["payload"]}, prompt)
    visual_agents = [art, board, prompt]
    governance = audit_pipeline(visual_agents)
    knowledge_audit = audit_knowledge_compliance(visual_agents, project=brief["project"])
    modes = {x["agent"]: x["execution"]["mode"] for x in visual_agents}
    model_count = sum(1 for x in visual_agents if x["execution"]["model_used"])
    result = {
        "project": brief["project"],
        "pipeline_status": "visual_prompt_ready_for_generation" if governance["passed"] and knowledge_audit["decision"] != "blocked" else "blocked_by_knowledge_audit",
        "upstream_editorial_agents": [x.get("agent") for x in editorial_result.get("outputs", [])],
        "visual_agent_order": [x["agent"] for x in visual_agents],
        "handoff_mode": "sequential_full_output_with_constrained_model_refinement",
        "knowledge_governance": governance,
        "knowledge_audit": knowledge_audit,
        "visual_execution": {"configured": is_enabled(), "model_assisted_agents": model_count,
                             "agent_modes": modes,
                             "camera_curriculum": "shared camera-language v1.0; shot sizes, angles, movement, lens/focus, composition and continuity",
                             "action_motion_curriculum": "shared action-motion v1.0; anticipation, action, accent, follow-through, settle, silhouette, weight, prop continuity and non-graphic staging",
                             "character_performance_curriculum": "shared character-performance v1.0; body mechanics, facial acting, gesture, secondary motion, lip sync, timing/spacing and identity continuity",
                             "knowledge_policy": "All visual agents receive mandatory versioned knowledge packs; structural receipts are audited. Semantic compliance still requires independent QC.",
                             "note": "Model output is constrained and structurally validated; fallback preserves deterministic drafts."},
        "outputs": visual_agents,
        "generation": {"provider": "Hugging Face ZeroGPU", "submitted": False,
                       "reason": "Prompt is prepared; image generation requires HF_TOKEN and an explicit workflow run."},
        "requires_human_review": True
    }
    return result


def write_visual_artifacts(editorial_path, visual_path, prompt_path, event_log_path=None):
    editorial = json.loads(Path(editorial_path).read_text(encoding="utf-8"))
    visual = run_visual_pipeline(editorial)
    Path(visual_path).write_text(json.dumps(visual, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prompt = visual["outputs"][-1]["payload"]["prompt"]
    Path(prompt_path).write_text(prompt + "\n", encoding="utf-8")
    event_path = Path(event_log_path) if event_log_path else Path(visual_path).parent / "knowledge-audit-events.jsonl"
    append_audit_event(event_path, visual["knowledge_audit"], project=visual["project"])
    dashboard = build_dashboard(read_audit_events(event_path))
    dashboard_base = event_path.parent / "knowledge-dashboard"
    dashboard_base.with_suffix(".json").write_text(
        json.dumps(dashboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    dashboard_base.with_suffix(".md").write_text(render_markdown(dashboard), encoding="utf-8")
    visual["telemetry"] = {
        "audit_event_log": str(event_path),
        "dashboard_json": str(dashboard_base.with_suffix(".json")),
        "dashboard_markdown": str(dashboard_base.with_suffix(".md")),
        "event_written": True,
    }
    Path(visual_path).write_text(json.dumps(visual, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return visual
