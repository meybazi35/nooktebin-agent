"""Evidence-aware content/channel audit agent."""
from .common import envelope, require_text

def run(data):
    topic = require_text(data, "topic")
    metrics = data.get("metrics", {})
    if not isinstance(metrics, dict):
        raise ValueError("'metrics' must be an object")
    known = {}
    for key in ("views", "impressions", "click_through_rate", "average_view_duration", "retention", "shares", "saves"):
        if key in metrics:
            known[key] = metrics[key]
    return envelope("yt-audit", topic, {
        "provided_metrics": known,
        "observations": ["فقط داده‌های ارائه‌شده در این گزارش لحاظ شده‌اند."],
        "questions": ["بازه زمانی و زمان انتشار چیست؟", "عملکرد را با کدام ویدئوهای هم‌موضوع مقایسه می‌کنید؟", "آیا منبع ترافیک و نمودار نگهداشت موجود است؟"],
        "next_actions": ["داده‌های ناقص را تکمیل کنید.", "افت‌های نمودار نگهداشت را با بخش متناظر ویدئو تطبیق دهید.", "برای هر تغییر، یک فرضیه قابل سنجش تعریف کنید."]
    }, ["بدون داده تحلیلی واقعی، هیچ نتیجه‌گیری عددی یا ادعای رشد ساخته نمی‌شود."])
