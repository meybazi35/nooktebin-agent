"""Six-agent Noktebin editorial pipeline with fail-closed task skill loading."""
import os

from agents import run_viral, run_script, run_package, run_plan, run_audit, run_seo
from llm import enhance_draft, is_enabled
from search import search_topic, is_enabled as search_is_enabled
from governance import load_agent_instructions, validate_agent_envelope
from skill_registry import load_task_skills

AGENT_ORDER = ("yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo")
TASK_PROFILE_BY_AGENT = {
    "yt-viral": "research",
    "yt-script": "editorial",
    "yt-package": "editorial",
    "yt-plan": "editorial",
    "yt-audit": "editorial",
    "yt-seo": "editorial",
}


def _merge_sources(user_sources, search_sources):
    merged = []
    seen = set()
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
    supplied_sources = list(base.get("sources", []) or [])
    supplied_search_metadata = base.get("search_run") or {}
    supplied_news_search = (
        bool(supplied_sources)
        and isinstance(supplied_search_metadata, dict)
        and supplied_search_metadata.get("provider") == "GDELT DOC 2.0"
    )
    brave_search_enabled = (
        search_is_enabled()
        and not supplied_news_search
        and os.getenv("NOKTEBIN_SEARCH_USE_BRAVE", "").lower() == "true"
    )
    search_enabled = brave_search_enabled or supplied_news_search
    search_metadata = {"enabled": False, "provider": None, "query": topic.strip(), "result_count": 0}
    search_sources = []
    if brave_search_enabled:
        search_sources, search_metadata = search_topic(topic.strip())
        base["sources"] = _merge_sources(supplied_sources, search_sources)
    elif supplied_news_search:
        search_metadata = dict(supplied_search_metadata)
        search_metadata["enabled"] = True
        base["sources"] = supplied_sources
    else:
        base["sources"] = supplied_sources

    stages = (
        ("yt-viral", run_viral),
        ("yt-script", run_script),
        ("yt-package", run_package),
        ("yt-plan", run_plan),
        ("yt-audit", run_audit),
        ("yt-seo", run_seo),
    )
    governance_records = []
    skill_trace = []
    for agent_name, runner in stages:
        # Required task skills are loaded at runtime. Missing or malformed files
        # raise SkillRegistryError and stop the pipeline before this stage runs.
        task_profile = TASK_PROFILE_BY_AGENT[agent_name]
        task_skill_records, task_skill_instructions = load_task_skills(task_profile)
        _, legacy_loaded_skills = load_agent_instructions(agent_name)
        stage_input = dict(base)
        stage_input["upstream"] = {item["agent"]: item for item in outputs}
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
                task_skill_instructions=task_skill_instructions,
                task_skill_records=task_skill_records,
            )
        gate = validate_agent_envelope(agent_name, result)
        result["loaded_skills"] = legacy_loaded_skills
        result["task_skill_profile"] = task_profile
        result["task_skill_trace"] = task_skill_records
        result["governance"] = gate
        skill_trace.append({
            "agent": agent_name,
            "profile": task_profile,
            "loaded_skill_ids": [item["skill_id"] for item in task_skill_records],
        })
        governance_records.append(gate)
        outputs.append(result)

    return {
        "project": "Nooktebin",
        "topic": topic.strip(),
        "pipeline_status": "draft_ready_for_human_review",
        "agent_order": list(AGENT_ORDER),
        "handoff_mode": "sequential_full_output",
        "governance_status": "passed",
        "governance_agents_checked": len(governance_records),
        "mandatory_skills": ["systematic-debugging", "agent-watchdog", "verification-before-completion"],
        "task_skill_trace": skill_trace,
        "llm_enabled": llm_enabled,
        "search_enabled": search_enabled,
        "search_run": search_metadata,
        "outputs": outputs,
        "publication_approved": False,
        "note": "مهارت‌های پروفایل هر مرحله در زمان اجرا بارگذاری و اثرانگشت آن‌ها ثبت می‌شود. جست‌وجوی زنده فقط با تنظیم NOKTEBIN_SEARCH_API_KEY فعال می‌شود؛ نتایج جست‌وجو نیازمند بازبینی انسانی‌اند. اتصال آمار یوتیوب و انتشار خودکار هنوز فعال نیست."
    }
