"""Title and thumbnail packaging agent."""
from .common import envelope, require_text

def run(data):
    topic = require_text(data, "topic")
    promise = str(data.get("takeaway", "یک توضیح روشن و کاربردی")).strip()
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
        "packaging_checks": ["عنوان با محتوای واقعی ویدئو منطبق باشد.", "از ترساندن یا وعده غیرواقعی پرهیز شود.", "متن کاور کوتاه و خوانا باشد."]
    }, ["این‌ها پیشنهاد اولیه‌اند؛ پیش از انتشار با سناریوی نهایی تطبیق دهید."])
