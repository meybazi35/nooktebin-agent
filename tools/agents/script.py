"""Persian script agent: must use the upstream hook selection."""
from .common import envelope, require_text, source_list

def run(data):
    topic = require_text(data, "topic")
    takeaway = str(data.get("takeaway", "")).strip()
    duration = data.get("duration_seconds", 45)
    if not isinstance(duration, int) or duration < 10 or duration > 1800:
        raise ValueError("'duration_seconds' must be an integer between 10 and 1800")
    upstream = data.get("upstream", {})
    if not isinstance(upstream, dict):
        raise ValueError("'upstream' must be an object")
    research = upstream.get("yt-viral", {})
    research_payload = research.get("payload", {}) if isinstance(research, dict) else {}
    hook_result = upstream.get("yt-hook", {})
    hook_payload = hook_result.get("payload", {}) if isinstance(hook_result, dict) else {}
    selected = hook_payload.get("selected_hook", {})
    hook = str(selected.get("text", "")).strip() if isinstance(selected, dict) else ""
    if not hook:
        raise ValueError("A selected hook from yt-hook is required before scriptwriting")
    research_sources = research_payload.get("source_register", [])
    sources = source_list(data)
    if not sources and isinstance(research_sources, list):
        sources = [item for item in research_sources if isinstance(item, dict) and item.get("url")]
    final_takeaway = takeaway or "اگر شواهد کافی نداریم، صادقانه بگوییم هنوز پاسخ قطعی نداریم."
    voiceover = " ".join([
        hook,
        "برای پاسخ، اول ادعا را از برداشت و تبلیغ جدا می‌کنیم.",
        "بعد منبع اولیه، تاریخ اطلاعات و شواهد قابل بررسی را کنار هم می‌گذاریم.",
        "اگر شرط یا محدودیتی وجود داشته باشد، آن را پنهان نمی‌کنیم.",
        final_takeaway
    ])
    warnings = ["سناریو پیش‌نویس است و ادعاهای موضوعی باید با منابع واقعی تکمیل شوند.",
                "هوک انتخاب‌شده هنوز از نظر عملکرد با داده نگهداشت واقعی آزمایش نشده است."]
    if not sources:
        warnings.append("منبعی ارائه نشده؛ مثال‌ها و ادعاهای اختصاصی موضوع باید پیش از انتشار بررسی شوند.")
    beats = [
        {"time":"0-18%","heading":"هوک","purpose":"اجرای وعده هوک و ایجاد پرسش روشن","caption":hook,"visual":"کنتراست تصویری مرتبط با هوک"},
        {"time":"18-42%","heading":"بررسی ادعا","purpose":"تفکیک ادعا از منبع اولیه","caption":"ادعا دقیقاً چیست؟","visual":"نمای نزدیک از متن ادعا و نشانه منبع"},
        {"time":"42-72%","heading":"شواهد","purpose":"بررسی شواهد و امکان راستی‌آزمایی","caption":"چه چیزی قابل بررسی است؟","visual":"جزئیات سند یا نمودار مستند"},
        {"time":"72-100%","heading":"نتیجه","purpose":"بیان نتیجه متناسب با شواهد","caption":final_takeaway,"visual":"جمع‌بندی روشن و بدون اغراق"},
    ]
    return envelope("yt-script", topic, {
        "duration_seconds":duration, "takeaway":final_takeaway, "hook":hook,
        "hook_id":selected.get("id"), "hook_strategy_handoff":hook_payload,
        "voiceover":voiceover, "beats":beats,
        "fact_check_queue":[s["url"] for s in sources],
        "research_handoff":{"source_agent":"yt-viral" if research else None,
                            "research_question":research_payload.get("research_question"),
                            "source_count":len(sources)},
        "voice_style":"فارسی طبیعی، روشن، موجز و بدون اغراق"
    }, warnings)
