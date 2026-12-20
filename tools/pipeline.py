"""Six-agent Noktebin pipeline with automatic external-to-offline fallback."""
from agents import run_viral, run_script, run_package, run_plan, run_audit, run_seo
from llm import (
    enhance_draft, is_enabled,
    LLMConfigurationError, LLMRequestError,
)
from search import (
    search_topic, is_enabled as search_is_enabled,
    SearchConfigurationError, SearchRequestError,
)
from core.provider_runtime import evaluate_runtime_endpoint

AGENT_ORDER = ("yt-viral", "yt-script", "yt-package", "yt-plan", "yt-audit", "yt-seo")


def _merge_sources(user_sources, search_sources):
    merged = []
    seen = set()
    for item in list(user_sources or []) + list(search_sources or []):
        url = item if isinstance(item, str) else item.get("url") if isinstance(item, dict) else None
        if isinstance(url, str) and url not in seen:
            seen.add(url)
            merged.append(item)
    return merged


def _safe_error_kind(exc):
    """Expose a category only; never leak endpoint URLs, credentials, or response bodies."""
    if isinstance(exc, LLMConfigurationError):
        return "configuration"
    if isinstance(exc, SearchConfigurationError):
        return "search_configuration"
    if isinstance(exc, (LLMRequestError, SearchRequestError)):
        return "provider_unavailable_or_rejected_request"
    return "external_service_error"


def run_pipeline(brief):
    if not isinstance(brief, dict):
        raise ValueError("brief must be a JSON object")
    topic = brief.get("topic")
    if not isinstance(topic, str) or not topic.strip():
        raise ValueError("brief.topic is required")

    base = dict(brief)
    outputs = []
    llm_configured = is_enabled()
    search_configured = search_is_enabled()
    llm_endpoint = os.getenv("NOKTEBIN_LLM_BASE_URL", "").strip() or "https://api.openai.com/v1"
    search_endpoint = "https://api.search.brave.com/res/v1/web/search"
    llm_decision = evaluate_runtime_endpoint(
        "configured_llm", llm_endpoint, "text",
        requires_credentials=bool(os.getenv("NOKTEBIN_LLM_API_KEY", "").strip()),
    ) if llm_configured else None
    search_decision = evaluate_runtime_endpoint(
        "brave_search", search_endpoint, "web_search", requires_credentials=True,
    ) if search_configured else None
    llm_active = bool(llm_configured and llm_decision and llm_decision.allowed)
    search_active = bool(search_configured and search_decision and search_decision.allowed)
    fallback_events = []
    if llm_configured and not llm_active:
        fallback_events.append({
            "service": "llm",
            "reason": "blocked_by_zero_cost_policy",
            "fallback": "use_deterministic_agents",
        })
    if search_configured and not search_active:
        fallback_events.append({
            "service": "search",
            "reason": "blocked_by_zero_cost_policy",
            "fallback": "continue_without_live_search",
        })

    search_metadata = {
        "enabled": False, "provider": None, "query": topic.strip(),
        "result_count": 0,
        "mode": "blocked_by_zero_cost_policy" if search_configured and not search_active else "offline_no_live_search",
    }
    if search_active:
        try:
            search_sources, search_metadata = search_topic(topic.strip())
            base["sources"] = _merge_sources(base.get("sources", []), search_sources)
            search_metadata["mode"] = "live_search"
        except (SearchConfigurationError, SearchRequestError) as exc:
            search_active = False
            fallback_events.append({
                "service": "search", "reason": _safe_error_kind(exc),
                "fallback": "continue_without_live_search",
            })
            search_metadata = {
                "enabled": False, "provider": None, "query": topic.strip(),
                "result_count": 0, "mode": "offline_fallback",
                "warning": "جست‌وجوی زنده در دسترس نبود؛ تحلیل بدون منبع تازه ادامه یافت.",
            }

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
        if agent_name == "yt-viral":
            result["payload"]["search_run"] = search_metadata
            if search_metadata.get("enabled"):
                result["warnings"].append(
                    "نتایج جست‌وجوی وب دریافت شده‌اند، اما هنوز منابع تأییدشده محسوب نمی‌شوند."
                )
            elif search_configured:
                result["warnings"].append(
                    "جست‌وجوی زنده در دسترس نبود؛ این تحلیل بر پایه اطلاعات ورودی و دانش/قواعد داخلی است."
                )

        if llm_active:
            try:
                result = enhance_draft(agent_name, topic.strip(), stage_input, result)
            except (LLMConfigurationError, LLMRequestError) as exc:
                # Switch once: do not keep retrying a depleted or unavailable provider
                # for every remaining agent. The deterministic agents continue in order.
                llm_active = False
                fallback_events.append({
                    "service": "llm", "failed_at_agent": agent_name,
                    "reason": _safe_error_kind(exc),
                    "fallback": "continue_remaining_agents_offline",
                })
                result.setdefault("warnings", []).append(
                    "مدل خارجی در دسترس نبود؛ این ایجنت و ایجنت‌های بعدی با موتور داخلی ادامه می‌دهند."
                )
        outputs.append(result)

    if llm_active:
        execution_mode = "hybrid_local_model" if llm_decision and llm_decision.provider_id == "configured_llm" and llm_endpoint.startswith(("http://localhost", "http://127.0.0.1", "http://[::1]")) else "hybrid_external_model"
    elif llm_configured or fallback_events:
        execution_mode = "offline_fallback"
    else:
        execution_mode = "offline_native"

    return {
        "project": "Nooktebin",
        "topic": topic.strip(),
        "pipeline_status": "draft_ready_for_human_review",
        "execution_mode": execution_mode,
        "agent_order": list(AGENT_ORDER),
        "handoff_mode": "sequential_full_output",
        "llm_configured": llm_configured,
        "llm_enabled": llm_active,
        "llm_policy": (
            {"allowed": llm_decision.allowed, "reason": llm_decision.reason}
            if llm_decision else {"allowed": False, "reason": "not_configured"}
        ),
        "search_configured": search_configured,
        "search_policy": (
            {"allowed": search_decision.allowed, "reason": search_decision.reason}
            if search_decision else {"allowed": False, "reason": "not_configured"}
        ),
        "search_enabled": bool(search_metadata.get("enabled")),
        "search_run": search_metadata,
        "fallback_events": fallback_events,
        "offline_mode_note": (
            "حالت آفلاین از ایجنت‌های قطعی و قواعد داخلی موجود استفاده می‌کند؛ "
            "این حالت معادل استدلال یک مدل زبانی محلی/مستقل نیست. "
            "اطلاعات روز و ادعاهای نیازمند منبع باید جداگانه راستی‌آزمایی شوند."
        ),
        "outputs": outputs,
        "production_gate": {
            "status": "awaiting_script_approval",
            "required_final_artifact": "mp4",
            "video_rendered": False,
            "reason": "سناریو باید ابتدا توسط کاربر تأیید شود؛ اجرای این پایپ‌لاین به‌تنهایی تولید ویدیو نیست.",
        },
        "publication_approved": False,
        "note": "جست‌وجوی زنده فقط با تنظیم NOKTEBIN_SEARCH_API_KEY فعال می‌شود. نتایج جست‌وجو سرنخ‌اند، نه مدرک تأییدشده. انتشار خودکار انجام نمی‌شود و همه خروجی‌ها نیازمند بازبینی انسانی‌اند.",
    }
