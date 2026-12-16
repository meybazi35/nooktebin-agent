"""Six-agent Noktebin editorial pipeline with optional model-backed drafting."""
from agents import run_viral, run_script, run_package, run_plan, run_audit, run_seo
from llm import enhance_draft, is_enabled

AGENT_ORDER = ("yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo")


def run_pipeline(brief):
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")
    topic = brief.get("topic")
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("brief.topic is required")

    base = dict(brief)
    outputs = []
    llm_enabled = is_enabled()
    stages = (
        ("yt-viral", run_viral),
        ("yt-script", run_script),
        ("yt-package", run_package),
        ("yt-plan", run_plan),
        ("yt-audit", run_audit),
        ("yt-seo", run_seo),
    )
    for agent_name, runner in stages:
        stage_input = dict(base)
        stage_input["upstream"] = {item["agent"]: item for item in outputs}
        result = runner(stage_input)
        if result.get("agent") != agent_name:
            raise RuntimeError(f"{agent_name} returned an unexpected agent identity")
        if llm_enabled:
            result = enhance_draft(agent_name, topic.strip(), stage_input, result)
        outputs.append(result)

    return {
        "project": "Nooktebin",
        "topic": topic.strip(),
        "pipeline_status": "draft_ready_for_human_review",
        "agent_order": list(AGENT_ORDER),
        "handoff_mode": "sequential_full_output",
        "llm_enabled": llm_enabled,
        "outputs": outputs,
        "publication_approved": False,
        "note": "در صورت تنظیم API، هر مرحله با مدل زبانی بازنویسی می‌شود؛ وب‌گردی زنده، اتصال آمار یوتیوب و انتشار خودکار هنوز فعال نیست."
    }
