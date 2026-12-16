"""Editorial planning agent; proposes a simple, non-binding schedule."""
from .common import envelope, require_text


def run(data):
    topic = require_text(data, "topic")
    frequency = data.get("posts_per_week", 2)
    if not isinstance(frequency, int) or not 1 <= frequency <= 7:
        raise ValueError("'posts_per_week' must be an integer from 1 to 7")
    upstream = data.get("upstream", {})
    if not isinstance(upstream, dict):
        raise ValueError("'upstream' must be an object")
    script = upstream.get("yt-script", {})
    package = upstream.get("yt-package", {})
    script_payload = script.get("payload", {}) if isinstance(script, dict) else {}
    package_payload = package.get("payload", {}) if isinstance(package, dict) else {}
    selected_title = (package_payload.get("title_options") or [topic])[0]

    return envelope("yt-plan", topic, {
        "posts_per_week": frequency,
        "weekly_slots": [{"slot": i + 1, "content": topic if i == 0 else "محتوای مکمل یا پاسخ به پرسش مخاطبان", "status": "idea"} for i in range(frequency)],
        "featured_title_draft": selected_title,
        "script_duration_seconds": script_payload.get("duration_seconds"),
        "production_order": ["تحقیق و راستی‌آزمایی", "سناریو", "کاور و عنوان", "تولید و کنترل کیفیت", "انتشار پس از تأیید انسانی"],
        "success_metrics_to_review": ["نگهداشت مخاطب", "نرخ کلیک", "ذخیره و اشتراک‌گذاری", "کیفیت بازخورد"],
        "handoff_sources": [name for name, value in (("yt-script", script), ("yt-package", package)) if value]
    }, ["تقویم پیشنهادی است؛ زمان انتشار باید با ظرفیت واقعی تولید تنظیم شود."])
