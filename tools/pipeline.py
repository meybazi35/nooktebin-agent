"""Six-agent Noktebin editorial pipeline (no external AI/API calls)."""
from agents import run_viral, run_script, run_package, run_plan, run_audit, run_seo

AGENT_ORDER = ("yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo")

def run_pipeline(brief):
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")
    topic = brief.get("topic")
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("brief.topic is required")
    base = dict(brief)
    outputs = [
        run_viral(base),
        run_script(base),
        run_package(base),
        run_plan(base),
        run_audit(base),
        run_seo(base),
    ]
    return {
        "project": "Nooktebin",
        "topic": topic.strip(),
        "pipeline_status": "draft_ready_for_human_review",
        "agent_order": list(AGENT_ORDER),
        "outputs": outputs,
        "publication_approved": False,
        "note": "این pipeline خروجی ساختاریافته و پیش‌نویس می‌سازد؛ مدل زبانی، وب‌گردی زنده یا انتشار خودکار متصل نیست."
    }
