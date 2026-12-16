"""Nine-stage Noktebin pipeline: research, hooks, script, direction, edit and packaging."""
from agents import run_viral, run_hook, run_script, run_director, run_editor, run_package, run_plan, run_audit, run_seo
from llm import enhance_draft, is_enabled
from search import search_topic, is_enabled as search_is_enabled
from skill_registry import load_task_skills

AGENT_ORDER = ("yt-viral", "yt-hook", "yt-script", "yt-director", "yt-editor", "yt-package", "yt-plan", "yt-audit", "yt-seo")
TASK_PROFILE_BY_AGENT = {
    "yt-viral": "research",
    "yt-hook": "hook-strategy",
    "yt-script": "editorial",
    "yt-director": "cinematic-directing",
    "yt-editor": "editing",
    "yt-package": "editorial",
    "yt-plan": "editorial",
    "yt-audit": "editorial",
    "yt-seo": "editorial",
}

def _merge_sources(user_sources, search_sources):
    merged, seen = [], set()
    for item in list(user_sources or []) + list(search_sources or []):
        url = item if isinstance(item, str) else item.get("url") if isinstance(item, dict) else None
        if isinstance(url, str) and url not in seen:
            seen.add(url)
            merged.append(item)
    return merged

def run_pipeline(brief):
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")
    topic = brief.get("topic")
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("brief.topic is required")
    base = dict(brief)
    outputs = []
    llm_enabled = is_enabled()
    search_enabled = search_is_enabled()
    search_metadata = {"enabled": False, "provider": None, "query": topic.strip(), "result_count": 0}
    if search_enabled:
        search_sources, search_metadata = search_topic(topic.strip())
        base["sources"] = _merge_sources(base.get("sources", []), search_sources)
    stages = (
        ("yt-viral", run_viral), ("yt-hook", run_hook), ("yt-script", run_script),
        ("yt-director", run_director), ("yt-editor", run_editor),
        ("yt-package", run_package), ("yt-plan", run_plan), ("yt-audit", run_audit), ("yt-seo", run_seo),
    )
    skill_trace = []
    for agent_name, runner in stages:
        stage_input = dict(base)
        stage_input["upstream"] = {item["agent"]: item for item in outputs}
        profile = TASK_PROFILE_BY_AGENT[agent_name]
        skill_records, skill_instructions = load_task_skills(profile)
        result = runner(stage_input)
        if result.get("agent") != agent_name:
            raise RuntimeError(f"{agent_name} returned an unexpected agent identity")
        if agent_name == "yt-viral":
            result["payload"]["search_run"] = search_metadata
            if search_enabled:
                result["warnings"].append("نتایج جست‌وجوی وب دریافت شده‌اند، اما هنوز منابع تأییدشده محسوب نمی‌شوند.")
        if llm_enabled:
            result = enhance_draft(
                agent_name, topic.strip(), stage_input, result,
                task_skill_instructions=skill_instructions,
                task_skill_records=skill_records,
            )
        result["task_skill_profile"] = profile
        result["task_skill_trace"] = skill_records
        outputs.append(result)
        skill_trace.append({"agent": agent_name, "profile": profile,
                            "loaded_skill_ids": [item["skill_id"] for item in skill_records]})
    return {
        "project": "Nooktebin", "topic": topic.strip(),
        "pipeline_status": "draft_ready_for_human_review",
        "agent_order": list(AGENT_ORDER), "handoff_mode": "sequential_full_output",
        "task_skill_trace": skill_trace, "llm_enabled": llm_enabled,
        "search_enabled": search_enabled, "search_run": search_metadata,
        "outputs": outputs, "publication_approved": False,
        "note": "هوک، کارگردانی نما و تدوین در مراحل مستقل طراحی می‌شوند. فهرست نماها به‌تنهایی به معنی تولید برداشت‌های ویدئویی نیست؛ خروجی نهایی نیازمند رندر و بازبینی انسانی است."
    }
