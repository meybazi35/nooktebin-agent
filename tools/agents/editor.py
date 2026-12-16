"""Editor: select coverage shots and create a time-coded cut list."""
from .common import envelope, require_text
import re

def _range(value, fallback_a, fallback_b):
    if isinstance(value, str):
        match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*%\s*", value)
        if match:
            a, b = map(float, match.groups())
            return max(0, min(1, a/100)), max(0, min(1, b/100))
    return fallback_a, fallback_b

def run(data):
    topic = require_text(data, "topic")
    duration = data.get("duration_seconds", 45)
    if not isinstance(duration, int) or duration < 10:
        raise ValueError("duration_seconds must be at least 10")
    upstream = data.get("upstream", {})
    script = upstream.get("yt-script", {}).get("payload", {}) if isinstance(upstream, dict) else {}
    director = upstream.get("yt-director", {}).get("payload", {}) if isinstance(upstream, dict) else {}
    beats = script.get("beats", [])
    plans = director.get("scene_plans", [])
    if not beats or not plans:
        raise ValueError("yt-editor requires script beats and director coverage")
    cut_list = []
    for index, beat in enumerate(beats):
        if index >= len(plans):
            break
        a, b = _range(beat.get("time"), index/len(beats), (index+1)/len(beats))
        start, end = a*duration, b*duration
        span = max(0.1, end-start)
        coverage = plans[index].get("coverage", [])
        # Use four distinct shot sizes; retain over-shoulder as an alternate when useful.
        selected = [s for s in coverage if s.get("shot_size") in ("wide","medium","close_up","insert")]
        selected = selected[:4]
        if not selected:
            raise ValueError(f"No usable camera coverage for beat {index+1}")
        weights = [0.18, 0.27, 0.30, 0.25]
        cursor = start
        for shot, weight in zip(selected, weights):
            shot_end = min(end, cursor + span*weight)
            cut_list.append({
                **shot,
                "start": round(cursor, 3),
                "end": round(shot_end, 3),
                "duration_seconds": round(shot_end-cursor, 3),
                "cut_type": "hard_cut" if cursor > start else "scene_entry",
                "edit_reason": "تنوع مقیاس نما و حفظ ریتم روایت"
            })
            cursor = shot_end
    return envelope("yt-editor", topic, {
        "target_duration_seconds": duration,
        "cut_list": cut_list,
        "edit_rules": [
            "برش روی تغییر معنا، تأکید صوتی یا حرکت انجام شود، نه صرفاً برای شلوغی.",
            "از نمای باز برای تثبیت فضا و نمای نزدیک برای تأکید استفاده شود.",
            "نمای جزئیات باید با ادعای قابل بررسی یا عنصر تصویری مرتبط باشد.",
            "موسیقی زیر گفتار duck شود و افکت‌ها صامت‌های فارسی را نپوشانند.",
            "ریتم برش با سرعت گفتار هماهنگ و در زمان خواندن متن مکث کافی حفظ شود."
        ],
        "human_edit_review": "required"
    }, ["تایم‌لاین تدوین پیشنهادی است و باید روی فایل MP4 واقعی بازبینی شود."])
