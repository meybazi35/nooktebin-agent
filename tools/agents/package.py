"""Title and thumbnail packaging agent."""
from .common import envelope, require_text


def run(data):
    topic = require_text(data, "topic")
    upstream = data.get("upstream", {})
    if not isinstance(upstream, dict):
        raise ValueError("'upstream' must be an object")
    script = upstream.get("yt-script", {})
    script_payload = script.get("payload", {}) if isinstance(script, dict) else {}
    promise = str(data.get("takeaway", "")).strip() or str(
        script_payload.get("takeaway", "یک توضیح روشن و کاربردی")
    ).strip()
    hook = str(script_payload.get("hook", "")).strip()

    is_noktebin_promo = "نکته‌بین" in topic and ("تبلیغ" in topic or "معرفی" in topic)
    title_options = (
        ["هرچی وایرال شد، حتماً درسته؟", "قبل از باور، بررسی کن", "نکته‌بین رو دنبال کن"]
        if is_noktebin_promo else [
            f"{topic}؛ واقعیت چیست؟",
            f"قبل از باور کردن {topic} این نکته را بدانید",
            f"{topic} را ساده و دقیق بررسی کنیم"
        ]
    )
    thumbnail_concepts = (
        [
            {"visual": "تلفن همراه با ویدیوی متوقف‌شده و ذره‌بین؛ کنتراست بالا و فضای خالی", "text": "قبل از باور، بررسی کن"},
            {"visual": "نام نکته‌بین در مرکز و نماد مکث در کنار آن", "text": "مکث کن؛ بررسی کن"}
        ] if is_noktebin_promo else [
            {"visual": "یک سوژه مرکزی و یک نشانه بصری واضح", "text": "واقعیت یا فریب؟"},
            {"visual": "مقایسه دو وضعیت متضاد با فضای خالی کافی", "text": "اصل ماجرا چیست؟"}
        ]
    )

    return envelope("yt-package", topic, {
        "title_options": title_options,
        "thumbnail_concepts": thumbnail_concepts,
        "core_promise": promise,
        "script_handoff": {
            "source_agent": "yt-script" if script else None,
            "hook": hook,
            "duration_seconds": script_payload.get("duration_seconds")
        },
        "packaging_checks": ["عنوان با محتوای واقعی ویدئو منطبق باشد.", "از ترساندن یا وعده غیرواقعی پرهیز شود.", "متن کاور کوتاه و خوانا باشد."]
    }, ["این‌ها پیشنهاد اولیه‌اند؛ پیش از انتشار با سناریوی نهایی تطبیق دهید."])
