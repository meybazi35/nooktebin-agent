"""Build render props from the actual six-agent handoff.

The current deterministic script agent supplies a hook and beat plan, not a
fully written voiceover. Preserve that distinction: use a complete narration
when a future script agent provides one; otherwise create a clearly flagged
draft from available fields and never invent factual claims.
"""
import json
import re
import sys
from pathlib import Path


def _text(value):
    return value.strip() if isinstance(value, str) else ""


def _script_payload(data):
    for item in data.get("outputs", []):
        if isinstance(item, dict) and item.get("agent") == "yt-script":
            payload = item.get("payload", {})
            return payload if isinstance(payload, dict) else {}
    return {}


def _full_narration(script):
    for key in ("narration", "voiceover", "spoken_script", "full_script", "script_text", "script"):
        value = _text(script.get(key))
        if value:
            return value, True
    return "", False


def _percent_range(value, fallback_start, fallback_end):
    if isinstance(value, str):
        match = re.fullmatch(r"\s*(\d+(?:\.\d+)?)\s*[-–]\s*(\d+(?:\.\d+)?)\s*%\s*", value)
        if match:
            a, b = map(float, match.groups())
            return max(0.0, min(1.0, a / 100)), max(0.0, min(1.0, b / 100))
    return fallback_start, fallback_end


def _scenes(script, duration, topic):
    beats = script.get("beats", [])
    if not isinstance(beats, list) or not beats:
        beats = [
            {"time": "0-15%", "purpose": "طرح پرسش اصلی"},
            {"time": "15-40%", "purpose": "توضیح زمینه موضوع"},
            {"time": "40-75%", "purpose": "بررسی نکات و شواهد"},
            {"time": "75-90%", "purpose": "جمع‌بندی"},
            {"time": "90-100%", "purpose": "پیام پایانی نکته‌بین"},
        ]
    result = []
    n = len(beats)
    for i, beat in enumerate(beats):
        if not isinstance(beat, dict):
            continue
        a, b = _percent_range(beat.get("time"), i / n, (i + 1) / n)
        purpose = _text(beat.get("purpose")) or _text(beat.get("caption")) or topic
        heading = _text(beat.get("heading")) or _text(beat.get("title")) or f"بخش {i + 1}"
        caption = _text(beat.get("caption")) or _text(beat.get("visual")) or purpose
        result.append({
            "start": round(a * duration, 2),
            "end": round(b * duration, 2),
            "heading": heading,
            "caption": caption,
            "purpose": purpose,
        })
    return result


def main():
    if len(sys.argv) != 3:
        raise SystemExit("Usage: python tools/build_production.py output.json production-props.json")
    source, output = map(Path, sys.argv[1:3])
    data = json.loads(source.read_text(encoding="utf-8"))
    script = _script_payload(data)
    topic = _text(data.get("topic")) or "موضوع امروز"
    duration = int(data.get("duration_seconds") or script.get("duration_seconds") or 45)
    if not 10 <= duration <= 180:
        raise ValueError("duration_seconds must be between 10 and 180")

    narration, complete = _full_narration(script)
    if not narration:
        hook = _text(script.get("hook")) or f"امروز درباره «{topic}» یک سؤال مهم داریم."
        takeaway = _text(data.get("takeaway")) or _text(script.get("takeaway"))
        narration = " ".join(part for part in (hook, takeaway) if part)
    if not narration:
        raise ValueError("The six-agent result did not contain usable narration text.")

    scenes = _scenes(script, duration, topic)
    if not scenes:
        raise ValueError("No renderable scene beats were produced.")

    warnings = []
    if not complete:
        warnings.append("script_agent_did_not_supply_full_voiceover")
    warnings.extend(
        warning
        for item in data.get("outputs", [])
        if isinstance(item, dict)
        for warning in (item.get("warnings") or [])
        if isinstance(warning, str)
    )
    payload = {
        "title": topic,
        "durationSeconds": duration,
        "narrationText": narration,
        "narrationIsCompleteScript": complete,
        "scenes": scenes,
        "agentOrder": data.get("agent_order", []),
        "pipelineStatus": data.get("pipeline_status", "draft_ready_for_human_review"),
        "publicationApproved": False,
        "reviewWarnings": list(dict.fromkeys(warnings)),
        "agentOutputs": data.get("outputs", []),
    }
    output.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\\n", encoding="utf-8")
    print(
        f"Prepared {len(scenes)} scenes / {duration}s; "
        f"narration chars={len(narration)}; complete_script={complete}"
    )


if __name__ == "__main__":
    main()
