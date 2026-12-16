"""Search metadata drafting agent."""
from .common import envelope, require_text

def run(data):
    topic = require_text(data, "topic")
    description = str(data.get("description", "")).strip()
    keywords = data.get("keywords", [])
    if not isinstance(keywords, list):
        raise ValueError("'keywords' must be a list")
    clean = [str(x).strip() for x in keywords if str(x).strip()][:20]
    if topic not in clean:
        clean.insert(0, topic)
    return envelope("yt-seo", topic, {
        "description_draft": description or f"در این ویدئو موضوع «{topic}» را روشن، دقیق و با تفکیک واقعیت از تحلیل بررسی می‌کنیم.",
        "keywords": clean,
        "hashtags": ["#نکته_بین", "#فناوری", "#آموزش"],
        "chapters_needed": True,
        "metadata_checks": ["کلیدواژه‌ها مرتبط و طبیعی باشند.", "توضیحات با محتوای واقعی ویدئو تطبیق داشته باشد.", "از هشتگ‌های نامرتبط و انباشتن کلیدواژه پرهیز شود."]
    }, ["این متن پیش‌نویس است و تضمینی برای رتبه یا بازدید ایجاد نمی‌کند."])
