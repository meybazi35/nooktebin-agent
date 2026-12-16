"""Hook strategist: force a specific audience problem and a visible open loop."""
from .common import envelope, require_text

def run(data):
    topic=require_text(data,"topic")
    audience=str(data.get("audience","مخاطب فارسی‌زبان نکته‌بین")).strip()
    problem=str(data.get("audience_problem","")).strip()
    claim=str(data.get("specific_claim",data.get("claim",""))).strip()
    surprise=str(data.get("verified_surprise","")).strip()
    consequence=str(data.get("consequence","")).strip()
    if claim and consequence:
        chosen={"id":"H1","type":"ادعا و پیامد","text":f"این وعده را دیدی: «{claim}»؟ سؤال مهم این است: {consequence}","visual":"ادعا تمام صفحه؛ واژه کلیدی با ضربه بصری جدا می‌شود و علامت سؤال وارد قاب می‌شود."}
    elif surprise:
        chosen={"id":"H2","type":"جزئیات مستند","text":f"این جزئیات را از دست نده: {surprise}","visual":"نمای بسیار نزدیک جزئیات واقعی؛ عقب‌کشیدن سریع برای آشکارشدن زمینه."}
    elif problem:
        chosen={"id":"H3","type":"مسئله مخاطب","text":f"{problem}؟ قبل از اینکه تصمیم بگیری، این نکته را ببین.","visual":"نمایش یک انتخاب واقعی و دو مسیر متضاد؛ توقف روی نقطه تصمیم."}
    else:
        chosen={"id":"H4","type":"سؤال مشخص","text":f"درباره «{topic}» یک سؤال تعیین‌کننده داریم: دقیقاً چه چیزی را باید بررسی کنیم؟","visual":"سؤال بزرگ و تمام‌صفحه؛ سه کلمه کلیدی با کات‌های سریع وارد قاب می‌شوند."}
    alternatives=[{"id":"A1","text":f"اگر «{topic}» را همین‌طور که تبلیغ می‌شود بپذیریم، چه چیزی را هنوز بررسی نکرده‌ایم؟","style":"شکستن تصور"},{"id":"A2","text":"یک ادعا، یک منبع، یک تصمیم: کدام بخش واقعاً قابل اثبات است؟","style":"چالش سه‌مرحله‌ای"},{"id":"A3","text":f"قبل از انتخاب درباره «{topic}»، این سؤال را بی‌جواب نگذار.","style":"ریسک تصمیم"},{"id":"A4","text":f"فقط یک بخش از «{topic}» را بررسی کنیم که می‌تواند نتیجه را عوض کند.","style":"تمرکز روی جزئیات"}]
    return envelope("yt-hook",topic,{"audience":audience,"selected_hook":chosen,"hook_options":[chosen]+alternatives,"selection_status":"problem_led_hook_requires_editorial_review","hook_visual_plan":chosen["visual"],"must_change_from_previous":"No generic intro, no floating abstract shapes, no logo-first opening.","evaluation_rubric":["موضوع یا مسئله در دو ثانیه اول روشن باشد","یک سؤال باز مشخص بسازد","وعده ویدئو در پایان پاسخ داده شود","هیچ واقعیت یا عدد بی‌منبعی نسازد"]},["اگر ادعای دقیق یا پیامد مستند به ورودی داده نشود، هوک پرسشی می‌ماند و نباید ادعای ساختگی بسازد."])
