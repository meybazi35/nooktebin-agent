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

    is_noktebin_promo = (
        "نکته‌بین" in topic
        and duration == 12
        and ("تبلیغاتی" in topic or "معرفی صفحه" in topic)
    )
    if is_noktebin_promo:
        hook = "اگه یه ویدئو همه‌جا پخش شد، یعنی حتماً درسته؟"
        script_text = [
            {"time": "0-3s", "dialogue": hook, "purpose": "هوک پرسشی"},
            {"time": "3-7s", "dialogue": "صبر کن! قبل از باور یا بازنشر، یک لحظه بررسی کن.", "purpose": "هوک میانی و ایجاد مکث"},
            {"time": "7-10s", "dialogue": "نکته‌بین؛ برای نگاه دقیق‌تر به چیزهایی که می‌بینی.", "purpose": "معرفی ارزش صفحه"},
            {"time": "10-12s", "dialogue": "نکته‌بین رو دنبال کن.", "purpose": "دعوت روشن به دنبال‌کردن"}
        ]
        shots = [
            {"time": "0-3s", "visual": "نمای نزدیک تلفن؛ چند ویدیوی کوتاه و تیترهای مبهم روی صفحه، بدون نمایش ادعای واقعی یا نام رسانه", "camera": "سریع و نزدیک"},
            {"time": "3-7s", "visual": "تصویر برای لحظه‌ای متوقف می‌شود؛ علامت مکث و ذره‌بین روی صفحه ظاهر می‌شود", "camera": "توقف کوتاه، سپس حرکت آرام به جلو"},
            {"time": "7-10s", "visual": "چند کارت محتوایی مرتب می‌شوند و هویت بصری ساده نکته‌بین شکل می‌گیرد", "camera": "حرکت نرم و منظم"},
            {"time": "10-12s", "visual": "نمای پایانی خوانا با نام نکته‌بین و دعوت به دنبال‌کردن", "camera": "ثابت"}
        ]
        takeaway_text = takeaway or "پیش از باور یا بازنشر محتوای پربازدید، آن را بررسی کن."
        creative_notes = [
            "ریتم تند اما خوانا؛ هر جمله باید در زمان خودش کامل شنیده شود.",
            "لحن کنجکاو و مطمئن، نه ترساننده.",
            "متن روی تصویر فقط فارسی و کوتاه؛ از نمایش آمار یا ادعای اثبات‌نشده خودداری شود."
        ]
    else:
        hook = f"تا حالا به این سؤال فکر کرده‌اید: {topic}؟"
        script_text = []
        shots = []
        takeaway_text = takeaway or "پیام اصلی را پیش از نگارش نهایی مشخص کنید."
        creative_notes = []

    return envelope("yt-script", topic, {
        "duration_seconds": duration,
        "takeaway": takeaway_text,
        "hook": hook,
        "script_text": script_text,
        "shot_list": shots,
        "mid_video_hook": "صبر کن! قبل از باور یا بازنشر، یک لحظه بررسی کن." if is_noktebin_promo else None,
        "cta": "نکته‌بین رو دنبال کن." if is_noktebin_promo else None,
        "creative_notes": creative_notes,
        "beats": [
            {"time": "0-25%", "purpose": "هوک و طرح پرسش"},
            {"time": "25-58%", "purpose": "هوک میانی و ایجاد مکث"},
            {"time": "58-83%", "purpose": "معرفی ارزش و پیام اصلی"},
            {"time": "83-100%", "purpose": "دعوت کوتاه و روشن به تعامل"}
        ] if is_noktebin_promo else [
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
