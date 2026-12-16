"""Topic discovery brief builder with traceable, explicitly unverified evidence."""
from .common import envelope, require_text
from evidence import normalize_sources, normalize_claims


def run(data):
    topic = require_text(data, "topic")
    audience = str(data.get("audience", "عموم مخاطبان فارسی‌زبان فناوری")).strip()
    sources, source_warnings = normalize_sources(data.get("sources", []))
    claims, claim_warnings = normalize_claims(data.get("claims", []), sources)

    warnings = [
        "این ایجنت به‌تنهایی میزان وایرال بودن را از روی آمار بازدید اثبات نمی‌کند.",
        "وجود لینک یا نتیجه جست‌وجو به معنی تأیید محتوای آن نیست.",
        "هیچ آمار بازدید یا ادعای ترند بدون داده و منبع معتبر تولید نمی‌شود.",
    ]
    warnings.extend(source_warnings)
    warnings.extend(claim_warnings)
    if not sources:
        warnings.append("برای تأیید تازگی و میزان توجه به موضوع، منبع و داده واقعی اضافه کنید.")

    return envelope("yt-viral", topic, {
        "research_question": topic,
        "audience": audience,
        "angles_to_investigate": [
            "مسئله واقعی مخاطب چیست؟",
            "چه ادعای رایجی نیازمند راستی‌آزمایی است؟",
            "چه چیزی در این موضوع تازه یا قابل توضیح است؟"
        ],
        "source_register": sources,
        "claim_ledger": claims,
        "editorial_separation": {
            "facts": "فقط گزاره‌های مستند با منبع بررسی‌شده توسط انسان",
            "analysis": "برداشت تحلیلی که باید از واقعیت جدا بماند",
            "hypotheses": "فرضیه‌هایی که هنوز تأیید نشده‌اند"
        },
        "recommended_next_step": "منابع و ارجاع هر ادعا را بررسی کنید؛ سپس brief تأییدشده را به yt-script تحویل دهید."
    }, warnings)
