"""Persian script structure agent with a complete, cautious narration draft."""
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

    final_takeaway = takeaway or "اگر شواهد کافی نداریم، صادقانه بگوییم هنوز پاسخ قطعی نداریم."
    hook = f"امروز در نکته‌بین سراغ این پرسش می‌رویم: {topic}."
    voiceover = " ".join([
        hook,
        "قبل از پذیرفتن هر ادعا، سه چیز را بررسی می‌کنیم: منبع اولیه چیست، شواهد قابل راستی‌آزمایی کدام‌اند، و چه شرط یا محدودیتی ممکن است از قلم افتاده باشد؟",
        "اول، خود ادعا را از برداشت‌ها و تفسیرها جدا می‌کنیم.",
        "بعد، تاریخ انتشار، اعتبار منبع و امکان بررسی مستقل اطلاعات را می‌سنجیم.",
        "در قدم بعد، نتیجه را فقط به اندازه شواهد بیان می‌کنیم؛ نه بیشتر و نه با قطعیت ساختگی.",
        final_takeaway,
        "اگر مدرک کافی در دسترس نباشد، پاسخ درست این است که هنوز نمی‌دانیم. اینجا در نکته‌بین، قبل از بازنشر بررسی می‌کنیم."
    ])

    warnings = [
        "این سناریو چارچوب تحلیلی است؛ جزئیات اختصاصی موضوع باید با منابع واقعی تکمیل شود.",
        "هیچ ادعای واقعی بدون منبع تأییدشده برای انتشار آماده نیست."
    ]
    if not sources:
        warnings.append("منبعی ارائه نشده؛ ادعاها و مثال‌های موضوعی باید پیش از انتشار بررسی شوند.")
    if research:
        warnings.append("این مرحله خروجی تحقیق yt-viral را دریافت کرده؛ منابع همچنان نیازمند بررسی انسانی‌اند.")

    return envelope("yt-script", topic, {
        "duration_seconds": duration,
        "takeaway": final_takeaway,
        "hook": hook,
        "voiceover": voiceover,
        "beats": [
            {"time": "0-15%", "heading": "پرسش اصلی", "purpose": "نمایش پرسش اصلی موضوع", "caption": topic, "visual": "تیتر بزرگ و شکل سه‌بعدی پرسش"},
            {"time": "15-38%", "heading": "منبع", "purpose": "تفکیک ادعا از منبع اولیه", "caption": "منبع اولیه کجاست؟", "visual": "سند و ذره‌بین"},
            {"time": "38-65%", "heading": "شواهد", "purpose": "بررسی شواهد و امکان راستی‌آزمایی", "caption": "شواهد قابل بررسی", "visual": "نمودار و کارت‌های شواهد"},
            {"time": "65-85%", "heading": "محدودیت‌ها", "purpose": "بررسی شرط‌ها و محدودیت‌های ادعا", "caption": "چه چیزی جا افتاده؟", "visual": "لایه‌های اطلاعاتی و علامت هشدار"},
            {"time": "85-100%", "heading": "جمع‌بندی", "purpose": "بیان نتیجه متناسب با شواهد", "caption": final_takeaway, "visual": "جمع‌بندی مینیمال با نشان نکته‌بین"}
        ],
        "fact_check_queue": [s["url"] for s in sources],
        "research_handoff": {
            "source_agent": "yt-viral" if research else None,
            "research_question": research_payload.get("research_question"),
            "source_count": len(sources)
        },
        "voice_style": "فارسی طبیعی، روشن، موجز و بدون اغراق"
    }, warnings)
