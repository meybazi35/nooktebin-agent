"""Build the render-ready scene/audio handoff from the six-agent result."""
import json, sys
from pathlib import Path

def main():
    source, output = map(Path, sys.argv[1:3])
    data=json.loads(source.read_text(encoding="utf-8"))
    script=next((x.get("payload",{}) for x in data.get("outputs",[]) if x.get("agent")=="yt-script"),{})
    topic=data.get("topic","موضوع امروز")
    duration=int(data.get("duration_seconds",45))
    # A concise, clearly marked draft; factual claims remain subject to human review.
    narration=" ".join(x for x in [
        script.get("hook") or f"امروز می‌خواهیم درباره {topic} صحبت کنیم.",
        f"اول، موضوع را دقیق تعریف کنیم: {topic}.",
        "دوم، ادعاها را از واقعیت‌های قابل بررسی جدا کنیم.",
        "سوم، پیش از تصمیم‌گیری منبع و جزئیات را بررسی کنیم.",
        script.get("takeaway") or "جمع‌بندی: آگاهانه بررسی کنید و عجله نکنید."
    ] if x)
    spans=[(0,.15,"سؤال اصلی",script.get("hook") or f"{topic}؛ اصل ماجرا چیست؟"),
           (.15,.38,"زمینه موضوع","موضوع را دقیق و بدون اغراق تعریف کنیم."),
           (.38,.72,"سه نکته کلیدی","ادعا، شواهد و پیامدها را از هم جدا کنیم."),
           (.72,.90,"جمع‌بندی","پیش از تصمیم‌گیری، منبع را بررسی کنید."),
           (.90,1.0,"نکته‌بین","آگاهی، قبل از انتخاب.")]
    scenes=[{"start":round(a*duration,2),"end":round(b*duration,2),"heading":h,"caption":c} for a,b,h,c in spans]
    payload={"title":topic,"durationSeconds":duration,"narrationText":narration,"scenes":scenes}
    output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Prepared {len(scenes)} scenes / {duration}s; narration chars={len(narration)}")
if __name__=="__main__": main()
