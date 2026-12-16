"""Persian script structure agent."""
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
    research_sources = research_payload.get("source_register", [])
    sources = source_list(data)
    if not sources and isinstance(research_sources, list):
        sources = [item for item in research_sources if isinstance(item, dict) and item.get("url")]

    warnings = ["متن زیر چارچوب سناریو است و باید با منابع واقعی تکمیل و بازبینی شود."]
    if not sources:
        warnings.append("منبعی ارائه نشده؛ هیچ ادعای factual را بدون بررسی منتشر نکنید.")
    if research:
        warnings.append("این مرحله خروجی تحقیق yt-viral را دریافت کرده؛ منابع همچنان نیازمند بررسی انسانی‌اند.")

    return envelope("yt-script", topic, {
        "duration_seconds": duration,
        "takeaway": takeaway or "پیام اصلی را پیش از نگارش نهایی مشخص کنید.",
        "hook": f"تا حالا به این سؤال فکر کرده‌اید: {topic}؟",
        "beats": [
            {"time": "0-10%", "purpose": "هوک و طرح پرسش"},
            {"time": "10-30%", "purpose": "زمینه و توضیح مسئله"},
            {"time": "30-75%", "purpose": "سه نکته اصلی با تفکیک واقعیت از تحلیل"},
            {"time": "75-90%", "purpose": "جمع‌بندی و پاسخ"},
            {"time": "90-100%", "purpose": "دعوت کوتاه به تعامل"}
        ],
        "fact_check_queue": [s["url"] for s in sources],
        "research_handoff": {
            "source_agent": "yt-viral" if research else None,
            "research_question": research_payload.get("research_question"),
            "source_count": len(sources)
        },
        "voice_style": "فارسی طبیعی، روشن، موجز و بدون اغراق"
    }, warnings)
