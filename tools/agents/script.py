"""Topic-led short-form scriptwriter with distinct story beats and a real ending."""
from .common import envelope, require_text, source_list

def run(data):
    topic=require_text(data,"topic")
    takeaway=str(data.get("takeaway","")).strip()
    duration=data.get("duration_seconds",45)
    if not isinstance(duration,int) or duration<10 or duration>1800: raise ValueError("'duration_seconds' must be an integer between 10 and 1800")
    upstream=data.get("upstream",{})
    if not isinstance(upstream,dict): raise ValueError("'upstream' must be an object")
    research=upstream.get("yt-viral",{}); rp=research.get("payload",{}) if isinstance(research,dict) else {}
    hp=upstream.get("yt-hook",{}); hook_data=hp.get("payload",{}) if isinstance(hp,dict) else {}
    selected=hook_data.get("selected_hook",{}); hook=str(selected.get("text","")).strip() if isinstance(selected,dict) else ""
    if not hook: raise ValueError("A selected hook from yt-hook is required before scriptwriting")
    claim=str(data.get("specific_claim",data.get("claim",""))).strip()
    proof=str(data.get("verified_evidence",data.get("evidence",""))).strip()
    limitation=str(data.get("limitation","")).strip()
    action=str(data.get("audience_action","قبل از ثبت‌نام یا پرداخت، شرایط و محدودیت‌ها را بخوان.")).strip()
    sources=source_list(data)
    if not sources and isinstance(rp.get("source_register"),list): sources=[x for x in rp["source_register"] if isinstance(x,dict) and x.get("url")]
    verdict=takeaway or ("این ادعا فقط تا جایی پذیرفتنی است که شواهد و شرایطش آن را تأیید کنند." if proof else "تا وقتی منبع و شرایط روشن نیست، نتیجه قطعی نگیریم.")
    reveal=f"اما سؤال اصلی این است: {claim}" if claim else "اما ظاهر جذاب یک وعده، به‌تنهایی چیزی را ثابت نمی‌کند."
    evidence=f"چیزی که فعلاً می‌توانیم بررسی کنیم: {proof}" if proof else "باید منبع اولیه، تاریخ انتشار و محدودیت‌های واقعی را کنار هم بگذاریم."
    limit=f"این محدودیت را هم در نظر بگیر: {limitation}" if limitation else "اگر شرطی در توضیحات یا نسخه رایگان پنهان مانده باشد، باید قبل از تصمیم روشن شود."
    voiceover=" ".join([hook,reveal,evidence,limit,verdict,action])
    beats=[
      {"time":"0-22%","heading":"توقف اسکرول","purpose":"طرح مسئله و ایجاد شکاف کنجکاوی","caption":hook,"visual":"هوک تمام‌صفحه و تضاد بصری مرتبط با ادعا","action":"یک ادعا یا پرسش بزرگ وارد قاب شود؛ کات سریع روی واژه کلیدی."},
      {"time":"22-45%","heading":"آنچه وعده داده شده","purpose":"روشن‌کردن ادعای اصلی و بخش مبهم آن","caption":reveal,"visual":"کارت ادعا با بخش کلیدی هایلایت‌شده","action":"کارت باز شود و شرط یا پرسش اصلی آشکار شود."},
      {"time":"45-76%","heading":"راستی‌آزمایی","purpose":"مقایسه ادعا با منبع و شواهد موجود","caption":evidence+" "+limit,"visual":"سند، منبع، خط زمانی یا نمودار فقط در صورت وجود داده واقعی","action":"منبع وارد قاب شود؛ بخش مرتبط با نشانگر و زوم مشخص شود."},
      {"time":"76-100%","heading":"حکم و پایان","purpose":"دادن پاسخ روشن و پایان‌بندی به‌یادماندنی","caption":verdict,"visual":"نتیجه بزرگ و خوانا، سپس کارت پایانی برند","action":"عناصر قبلی جمع شوند؛ نتیجه ثابت بماند و پایان برند حداقل ۱.۲ ثانیه دیده شود."}]
    warnings=["سناریو بر اساس ورودی‌های واقعی ساخته شده؛ ادعای تأییدنشده به‌عنوان واقعیت بیان نمی‌شود."]
    if not proof: warnings.append("شاهد مشخصی ارائه نشده؛ صحنه شواهد نباید نمودار یا عدد ساختگی نمایش دهد.")
    if not sources: warnings.append("منبع قابل استناد ارائه نشده؛ پیش از انتشار باید منبع اولیه اضافه شود.")
    return envelope("yt-script",topic,{"duration_seconds":duration,"takeaway":verdict,"hook":hook,"hook_id":selected.get("id"),"hook_strategy_handoff":hook_data,"voiceover":voiceover,"beats":beats,"ending":{"spoken_line":action,"brand_line":"نکته‌بین؛ قبل از باور، بررسی کن.","minimum_duration_seconds":1.2},"fact_check_queue":[x["url"] for x in sources],"research_handoff":{"source_agent":"yt-viral" if research else None,"research_question":rp.get("research_question"),"source_count":len(sources)},"voice_style":"فارسی طبیعی، موجز، قاطع و محاوره‌ایِ کنترل‌شده"},warnings)
