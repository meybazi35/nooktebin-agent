"""Creative director and cinematographer: plan shot coverage for every scene beat."""
from .common import envelope, require_text

COVERAGE = [
    ("wide", "eye_level", "locked", "معرفی فضا و جایگاه سوژه"),
    ("medium", "three_quarter", "slow_push_in", "نمایش کنش اصلی"),
    ("close_up", "low_angle", "micro_orbit_left", "تأکید روی واکنش یا نکته"),
    ("insert", "top_down", "quick_dolly_in", "نمای جزئیات، سند یا داده"),
    ("over_shoulder", "over_shoulder", "lateral_slide", "ایجاد عمق و ارتباط فضایی"),
]

def run(data):
    topic = require_text(data, "topic")
    upstream = data.get("upstream", {})
    script = upstream.get("yt-script", {}) if isinstance(upstream, dict) else {}
    payload = script.get("payload", {}) if isinstance(script, dict) else {}
    beats = payload.get("beats", [])
    if not isinstance(beats, list) or not beats:
        raise ValueError("yt-director requires script beats")
    scene_plans = []
    for index, beat in enumerate(beats):
        if not isinstance(beat, dict):
            continue
        purpose = str(beat.get("purpose") or beat.get("caption") or topic)
        # Each beat receives coverage alternatives. The editor chooses the final cut.
        shots = []
        for shot_index, (size, angle, move, rationale) in enumerate(COVERAGE):
            shots.append({
                "shot_id": f"S{index+1}-{shot_index+1}",
                "shot_size": size,
                "camera_angle": angle,
                "camera_move": move,
                "visual_focus": purpose,
                "story_function": rationale,
                "start_state": "camera begins composed and stable",
                "end_state": "camera settles before the next cut",
                "continuity_lock": ["same subject identity", "same wardrobe", "same location and lighting", "screen direction preserved"],
                "estimated_seconds": 1.5 if shot_index in (0, 3) else 2.0,
            })
        scene_plans.append({
            "beat_index": index,
            "heading": str(beat.get("heading") or f"بخش {index+1}"),
            "purpose": purpose,
            "coverage": shots,
            "coverage_minimum": 3,
            "director_note": "از نماهای جایگزین برای تدوین استفاده شود؛ همه برداشت‌ها نباید پشت سر هم مصرف شوند."
        })
    return envelope("yt-director", topic, {
        "visual_style": "Noktebin editorial motion graphics; high contrast, readable mobile typography",
        "scene_plans": scene_plans,
        "camera_rules": [
            "هر حرکت دوربین باید نقطه شروع، پایان، سرعت و بخش ثابت قاب را مشخص کند.",
            "حرکت چرخشی فقط وقتی استفاده شود که اطلاعات فضایی تازه‌ای بدهد.",
            "بین نمای باز، متوسط، نزدیک و جزئیات پوشش تصویری وجود داشته باشد.",
            "در هر برداشت فقط یک حرکت اصلی دوربین و یک کنش اصلی بصری اجرا شود.",
            "پیوستگی جهت نگاه، نور، رنگ، جای سوژه و مقیاس حفظ شود."
        ],
        "reference_basis": ["AustinZ21/cinematic-skills: shot-director", "wuwangzhang1216/DirectorSKILL: cinematic-director"]
    }, ["برنامه نماها طرح کارگردانی است؛ قابلیت تولید برداشت‌های واقعی به ابزار تولید تصویر/ویدئو متصل‌شده بستگی دارد."])
