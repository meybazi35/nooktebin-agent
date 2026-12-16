"""Six-agent Noktebin editorial pipeline with explicit stage handoffs."""
from agents import run_viral, run_script, run_package, run_plan, run_audit, run_seo

AGENT_ORDER = ("yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo")


def run_pipeline(brief):
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")
    topic = brief.get("topic")
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("brief.topic is required")

    base = dict(brief)
    outputs = []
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
        # Each stage receives the complete, reviewable outputs of all prior stages.
        stage_input["upstream"] = {item["agent"]: item for item in outputs}
        result = runner(stage_input)
        if result.get("agent") != agent_name:
            raise RuntimeError(f"{agent_name} returned an unexpected agent identity")
        outputs.append(result)

    return {
        "project": "Nooktebin",
        "topic": topic.strip(),
        "pipeline_status": "draft_ready_for_human_review",
        "agent_order": list(AGENT_ORDER),
        "handoff_mode": "sequential_full_output",
        "outputs": outputs,
        "publication_approved": False,
        "note": "خروجی هر ایجنت به مراحل بعدی تحویل می‌شود؛ این نسخه هنوز به مدل زبانی، وب‌گردی زنده یا انتشار خودکار متصل نیست."
    }
