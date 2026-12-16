"""Hook strategist: create distinct, evidence-safe openings before scriptwriting."""
from .common import envelope, require_text

def run(data):
    topic = require_text(data, "topic")
    audience = str(data.get("audience", "مخاطب فارسی‌زبان نکته‌بین")).strip()
    takeaway = str(data.get("takeaway", "")).strip()
    verified_surprise = str(data.get("verified_surprise", "")).strip()
    audience_problem = str(data.get("audience_problem", "")).strip()
    core = verified_surprise or audience_problem or takeaway or topic
    options = [
        {"id":"H1","type":"پیامد مستقیم","text":f"اگر درباره «{topic}» اشتباه برداشت کرده باشیم، چه چیزی را از دست می‌دهیم؟","visual":"شروع با یک تضاد تصویری واضح و مکث کوتاه","purpose":"ایجاد ارتباط با پیامد موضوع بدون ادعای ساختگی"},
        {"id":"H2","type":"شکستن تصور رایج","text":f"قبل از اینکه «{topic}» را باور کنی، این یک نکته را بررسی کن.","visual":"نمای نزدیک از یک ادعا؛ سپس توقف و آشکارشدن شرط پنهان","purpose":"دعوت به بررسی به‌جای وعده هیجانی"},
        {"id":"H3","type":"جزئیات غافلگیرکننده","text":f"نکته مهم درباره «{topic}» شاید همان چیزی باشد که معمولاً نادیده می‌گیریم: {core}","visual":"نمای جزئیات با حرکت سریع دوربین به سمت بخش مهم","purpose":"ساخت کنجکاوی بر پایه اطلاعات ورودی"},
        {"id":"H4","type":"چالش سریع","text":f"در چند ثانیه مشخص کنیم کدام بخش «{topic}» واقعیت است و کدام فقط برداشت.","visual":"دو قاب متضاد که به یک قاب بررسی شواهد تبدیل می‌شوند","purpose":"تعریف یک مأموریت روشن برای مخاطب"},
        {"id":"H5","type":"سؤال باز","text":f"یک سؤال ساده درباره «{topic}» هست که جوابش می‌تواند برداشت ما را عوض کند؛ آن سؤال چیست؟","visual":"شروع با سؤال روی تصویر و reveal تدریجی نشانه‌ها","purpose":"بازکردن حلقه کنجکاوی بدون لو دادن نتیجه"},
    ]
    # The agent does not fabricate performance scores. Human/model selection is explicit.
    preferred = "H3" if verified_surprise else ("H1" if audience_problem else "H2")
    chosen = next(item for item in options if item["id"] == preferred)
    return envelope("yt-hook", topic, {
        "audience": audience,
        "creative_brief": {"verified_surprise": verified_surprise or None, "audience_problem": audience_problem or None},
        "hook_options": options,
        "selected_hook": chosen,
        "selection_status": "provisional_rule_based_needs_editorial_review",
        "evaluation_rubric": ["وضوح در ۲ ثانیه اول", "ارتباط مستقیم با نیاز مخاطب", "کنجکاوی بدون ابهام", "وعده‌ای که ویدئو واقعاً پاسخ می‌دهد", "عدم طرح ادعای بی‌منبع"],
        "rejection_rule": "اگر هوک در آزمون وضوح، ارتباط، صداقت یا قابلیت پاسخ‌گویی رد شود، سناریو وارد مرحله نگارش نمی‌شود."
    }, ["هوک‌ها نسخه اولیه‌اند؛ امتیاز عملکرد یا نرخ نگهداشت بدون داده واقعی اعلام نمی‌شود."])
