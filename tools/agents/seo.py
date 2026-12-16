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

    upstream = data.get("upstream", {})
    if not isinstance(upstream, dict):
        raise ValueError("'upstream' must be an object")
    script = upstream.get("yt-script", {})
    package = upstream.get("yt-package", {})
    script_payload = script.get("payload", {}) if isinstance(script, dict) else {}
    package_payload = package.get("payload", {}) if isinstance(package, dict) else {}
    hook = str(script_payload.get("hook", "")).strip()
    selected_title = (package_payload.get("title_options") or [topic])[0]
    draft_description = description or (
        f"در این ویدئو با پرسش «{hook or topic}» موضوع «{topic}» را روشن، دقیق و با تفکیک واقعیت از تحلیل بررسی می‌کنیم."
    )

    return envelope("yt-seo", topic, {
        "description_draft": draft_description,
        "title_reference": selected_title,
        "keywords": clean,
        "hashtags": ["#نکته_بین", "#فناوری", "#آموزش"],
        "chapters_needed": True,
        "handoff_sources": [name for name, value in (("yt-script", script), ("yt-package", package)) if value],
        "metadata_checks": ["کلیدواژه‌ها مرتبط و طبیعی باشند.", "توضیحات با محتوای واقعی ویدئو تطبیق داشته باشد.", "از هشتگ‌های نامرتبط و انباشتن کلیدواژه پرهیز شود."]
    }, ["این متن پیش‌نویس است و تضمینی برای رتبه یا بازدید ایجاد نمی‌کند."])
