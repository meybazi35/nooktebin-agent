"""Topic discovery brief builder. It does not claim to fetch live trends."""
from .common import envelope, require_text, source_list

def run(data):
    topic = require_text(data, "topic")
    audience = str(data.get("audience", "عموم مخاطبان فارسی‌زبان فناوری")).strip()
    sources = source_list(data)
    warnings = ["این ایجنت به‌تنهایی وب‌گردی یا سنجش زنده وایرال بودن انجام نمی‌دهد.",
                "هیچ آمار بازدید یا ادعای ترند بدون منبع معتبر تولید نمی‌شود."]
    if not sources:
        warnings.append("برای تأیید تازگی و میزان توجه به موضوع، منبع و داده واقعی اضافه کنید.")
    return envelope("yt-viral", topic, {
        "research_question": topic,
        "audience": audience,
        "angles_to_investigate": ["مسئله واقعی مخاطب چیست؟", "چه ادعای رایجی نیازمند راستی‌آزمایی است؟", "چه چیزی در این موضوع تازه یا قابل توضیح است؟"],
        "source_register": sources,
        "recommended_next_step": "پس از بررسی منابع، brief تأییدشده را به yt-script تحویل دهید."
    }, warnings)
