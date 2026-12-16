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

    return envelope("yt-package", topic, {
        "title_options": [
            f"{topic}؛ واقعیت چیست؟",
            f"قبل از باور کردن {topic} این نکته را بدانید",
            f"{topic} را ساده و دقیق بررسی کنیم"
        ],
        "thumbnail_concepts": [
            {"visual": "یک سوژه مرکزی و یک نشانه بصری واضح", "text": "واقعیت یا فریب؟"},
            {"visual": "مقایسه دو وضعیت متضاد با فضای خالی کافی", "text": "اصل ماجرا چیست؟"}
        ],
        "core_promise": promise,
        "script_handoff": {
            "source_agent": "yt-script" if script else None,
            "hook": hook,
            "duration_seconds": script_payload.get("duration_seconds")
        },
        "packaging_checks": ["عنوان با محتوای واقعی ویدئو منطبق باشد.", "از ترساندن یا وعده غیرواقعی پرهیز شود.", "متن کاور کوتاه و خوانا باشد."]
    }, ["این‌ها پیشنهاد اولیه‌اند؛ پیش از انتشار با سناریوی نهایی تطبیق دهید."])
