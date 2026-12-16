"""Build render props from editorial, directing and editing agent outputs."""
import json
import re
import sys
from pathlib import Path

def _text(value):
    return value.strip() if isinstance(value, str) else ""

def _payload(data, agent):
    for item in data.get("outputs", []):
        if isinstance(item, dict) and item.get("agent") == agent:
            value = item.get("payload", {})
            return value if isinstance(value, dict) else {}
    return {}

def _script_payload(data):
    return _payload(data, "yt-script")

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
            return max(0.0, min(1.0, a/100)), max(0.0, min(1.0, b/100))
    return fallback_start, fallback_end

def _direction_for(beat, index, total):
    purpose = _text(beat.get("purpose")) or _text(beat.get("caption"))
    visual = _text(beat.get("visual")) or purpose
    if any(word in purpose for word in ("منبع", "سند", "ادعا")):
        event, camera, transition, sfx = "ورود کارت سند و برجسته‌شدن بخش مرتبط", "push_in_slow", "match_cut", "soft_paper_whoosh"
    elif any(word in purpose for word in ("شواهد", "نمودار", "داده")):
        event, camera, transition, sfx = "ظاهرشدن مرحله‌ای شواهد و اجزای نمودار", "parallax_drift", "data_morph", "subtle_data_tick"
    elif any(word in purpose for word in ("محدودیت", "هشدار", "ریسک")):
        event, camera, transition, sfx = "آشکارشدن لایه محدودیت", "brief_push_then_hold", "soft_wipe", "muted_warning_pulse"
    elif any(word in purpose for word in ("جمع‌بندی", "نتیجه", "پایانی")) or index == total-1:
        event, camera, transition, sfx = "جمع‌شدن عناصر در قاب نهایی", "slow_pull_back", "gentle_dissolve", "warm_resolve"
    else:
        event, camera, transition, sfx = "ورود سوژه و تأکید روی نکته کلیدی", "layered_depth_push", "directional_wipe", "light_transition_whoosh"
    return {"intent":purpose,"visualBrief":visual,"actionEvent":event,"cameraMove":camera,
            "depthTreatment":"foreground-midground-background parallax","transitionOut":transition,
            "soundCue":sfx,"voicePriority":"duck_music_and_sfx_under_narration",
            "validation":"check timing, legibility, continuity and voice clarity at normal speed"}

def _fallback_shots(start, end):
    span=end-start
    presets=[
        ("wide","eye_level","locked",0.18),
        ("medium","three_quarter","slow_push_in",0.27),
        ("close_up","low_angle","micro_orbit_left",0.30),
        ("insert","top_down","quick_dolly_in",0.25),
    ]
    cursor=start
    result=[]
    for i,(size,angle,move,weight) in enumerate(presets):
        shot_end=end if i==len(presets)-1 else min(end,cursor+span*weight)
        result.append({"shot_id":f"fallback-{i+1}","start":round(cursor,3),"end":round(shot_end,3),
                       "shot_size":size,"camera_angle":angle,"camera_move":move,
                       "visual_focus":"visual beat detail","cut_type":"scene_entry" if i==0 else "hard_cut"})
        cursor=shot_end
    return result

def _scenes(script, duration, topic, edit_payload):
    beats=script.get("beats",[])
    if not isinstance(beats,list) or not beats:
        beats=[
            {"time":"0-18%","heading":"هوک","purpose":"طرح پرسش اصلی"},
            {"time":"18-42%","heading":"بررسی ادعا","purpose":"بررسی منبع"},
            {"time":"42-72%","heading":"شواهد","purpose":"بررسی داده"},
            {"time":"72-100%","heading":"نتیجه","purpose":"جمع‌بندی"},
        ]
    cut_list=edit_payload.get("cut_list",[]) if isinstance(edit_payload,dict) else []
    result=[]
    for i,beat in enumerate(beats):
        if not isinstance(beat,dict): continue
        a,b=_percent_range(beat.get("time"),i/len(beats),(i+1)/len(beats))
        start,end=round(a*duration,3),round(b*duration,3)
        purpose=_text(beat.get("purpose")) or _text(beat.get("caption")) or topic
        heading=_text(beat.get("heading")) or _text(beat.get("title")) or f"بخش {i+1}"
        caption=_text(beat.get("caption")) or _text(beat.get("visual")) or purpose
        shots=[dict(s) for s in cut_list if isinstance(s,dict) and s.get("start",0)>=start-0.01 and s.get("end",0)<=end+0.01]
        if not shots: shots=_fallback_shots(start,end)
        result.append({"start":start,"end":end,"heading":heading,"caption":caption,
                       "purpose":purpose,"direction":_direction_for(beat,i,len(beats)),"shots":shots})
    return result

def main():
    if len(sys.argv)!=3: raise SystemExit("Usage: python tools/build_production.py output.json production-props.json")
    source,output=map(Path,sys.argv[1:3])
    data=json.loads(source.read_text(encoding="utf-8"))
    script=_script_payload(data)
    hook_payload=_payload(data,"yt-hook")
    director_payload=_payload(data,"yt-director")
    editor_payload=_payload(data,"yt-editor")
    topic=_text(data.get("topic")) or "موضوع امروز"
    duration=int(data.get("duration_seconds") or script.get("duration_seconds") or 45)
    if not 10<=duration<=180: raise ValueError("duration_seconds must be between 10 and 180")
    narration,complete=_full_narration(script)
    if not narration:
        hook=_text(script.get("hook")) or _text(hook_payload.get("selected_hook",{}).get("text"))
        takeaway=_text(data.get("takeaway")) or _text(script.get("takeaway"))
        narration=" ".join(part for part in (hook,takeaway) if part)
    if not narration: raise ValueError("No usable narration text was supplied.")
    scenes=_scenes(script,duration,topic,editor_payload)
    if not scenes: raise ValueError("No renderable scene beats were produced.")
    warnings=[]
    if not complete: warnings.append("script_agent_did_not_supply_full_voiceover")
    if not director_payload: warnings.append("director_agent_output_missing_fallback_shot_coverage_used")
    if not editor_payload: warnings.append("editor_agent_output_missing_fallback_cut_list_used")
    warnings.extend(w for item in data.get("outputs",[]) if isinstance(item,dict)
                    for w in (item.get("warnings") or []) if isinstance(w,str))
    payload={
        "title":topic,"durationSeconds":duration,"narrationText":narration,
        "hookText":_text(script.get("hook")),"hookOptions":hook_payload.get("hook_options",[]),
        "narrationIsCompleteScript":complete,"scenes":scenes,
        "directorShotCount":sum(len(s.get("shots",[])) for s in scenes),
        "editorCutList":editor_payload.get("cut_list",[]),
        "soundNarrative":{"voiceTrack":"Farid narration; primary foreground track",
            "musicTrack":"continuous background bed; duck under speech",
            "sfxTrack":"scene-specific cues from each scene direction",
            "mixReview":"check intelligibility and avoid masking consonants"},
        "productionQc":["Narration matches approved script and scene timing",
            "Persian consonants remain clear; music and SFX do not mask speech",
            "Every visual event supports narration; no decorative motion without purpose",
            "Every scene has distinct wide, medium, close-up and detail coverage",
            "Camera movement specifies start/end and preserves continuity",
            "Edit timeline contains meaningful cuts and no accidental gaps",
            "Text is readable on a phone at normal playback speed",
            "Check complete MP4 for black frames, clipping, missing audio and abrupt cuts",
            "Human approval is required before publication"],
        "agentOrder":data.get("agent_order",[]),"pipelineStatus":data.get("pipeline_status","draft_ready_for_human_review"),
        "publicationApproved":False,"reviewWarnings":list(dict.fromkeys(warnings)),
        "agentOutputs":data.get("outputs",[])
    }
    output.write_text(json.dumps(payload,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(f"Prepared {len(scenes)} directed scenes / {duration}s; shots={payload['directorShotCount']}; narration chars={len(narration)}; complete_script={complete}")

if __name__=="__main__": main()
