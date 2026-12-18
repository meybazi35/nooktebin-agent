"""Deterministic quality audit for manually annotated cartoon-pose datasets."""
from __future__ import annotations
import argparse, json, math, statistics
from collections import Counter, defaultdict
from pathlib import Path

LANDMARKS = (
    "head_center", "neck", "shoulder_left", "elbow_left", "wrist_left",
    "shoulder_right", "elbow_right", "wrist_right", "hip_center",
    "hip_left", "knee_left", "ankle_left", "hip_right", "knee_right", "ankle_right",
)

def _unit(v):
    return isinstance(v, (int, float)) and math.isfinite(v) and 0 <= v <= 1

def audit_dataset(payload, min_landmark_coverage=0.65, min_character_instances=8,
                  bbox_tolerance=0.04, low_visibility_threshold=0.25):
    """Audit structure, annotation coverage and suspicious geometry; never edits labels."""
    if not isinstance(payload, dict) or not isinstance(payload.get("frames"), list):
        return {"status":"blocked","errors":["dataset must contain a frames array"],"warnings":[],"summary":{}}
    if not 0 <= min_landmark_coverage <= 1 or min_character_instances < 1 or bbox_tolerance < 0:
        raise ValueError("invalid audit thresholds")
    errors, warnings = [], []
    frames = payload["frames"]
    seen_frames, seen_images = set(), set()
    per_character = defaultdict(lambda: {"instances":0,"landmarks":Counter(),"low_visibility":Counter(),"bbox_outside":Counter(),"areas":[],"frames":[]})
    joint_totals = Counter()
    source_videos = set()
    valid_frame_records = 0

    for fi, frame in enumerate(frames):
        p=f"frames[{fi}]"
        if not isinstance(frame,dict):
            errors.append(f"{p} is not an object"); continue
        video=frame.get("source_video")
        idx=frame.get("frame_index")
        if not isinstance(video,str) or not video.strip():
            errors.append(f"{p}.source_video missing"); continue
        source_videos.add(video)
        if not isinstance(idx,int) or idx < 0:
            errors.append(f"{p}.frame_index invalid"); continue
        valid_frame_records += 1
        frame_key=(video,idx)
        if frame_key in seen_frames: errors.append(f"duplicate source_video/frame_index: {video}#{idx}")
        seen_frames.add(frame_key)
        image=frame.get("image")
        if isinstance(image,str) and image:
            image_key=(video,image)
            if image_key in seen_images: warnings.append(f"image reused more than once in {video}: {image}")
            seen_images.add(image_key)
        characters=frame.get("characters",[])
        if not isinstance(characters,list):
            errors.append(f"{p}.characters must be an array"); continue
        local_ids=set()
        for ci,ch in enumerate(characters):
            cp=f"{p}.characters[{ci}]"
            if not isinstance(ch,dict):
                errors.append(f"{cp} is not an object"); continue
            cid=ch.get("character_id")
            if not isinstance(cid,str) or not cid.strip():
                errors.append(f"{cp}.character_id missing"); continue
            if cid in local_ids: errors.append(f"{cp} duplicates character_id in frame")
            local_ids.add(cid)
            key=(video,cid)
            stats=per_character[key]; stats["instances"]+=1; stats["frames"].append(idx)
            box=ch.get("bbox")
            box_ok=(isinstance(box,list) and len(box)==4 and all(_unit(v) for v in box)
                    and box[2]>0 and box[3]>0 and box[0]+box[2]<=1.000001 and box[1]+box[3]<=1.000001)
            if not box_ok:
                errors.append(f"{cp}.bbox invalid")
            else: stats["areas"].append(box[2]*box[3])
            landmarks=ch.get("landmarks")
            if not isinstance(landmarks,dict):
                errors.append(f"{cp}.landmarks missing or invalid"); continue
            unknown=set(landmarks)-set(LANDMARKS)
            if unknown: warnings.append(f"{cp} contains unknown landmarks: {', '.join(sorted(unknown))}")
            for name,pt in landmarks.items():
                if not isinstance(pt,dict) or not _unit(pt.get("x")) or not _unit(pt.get("y")):
                    errors.append(f"{cp}.{name} has invalid normalized coordinates"); continue
                vis=pt.get("visibility",1.0)
                if not _unit(vis):
                    errors.append(f"{cp}.{name}.visibility must be 0..1"); continue
                stats["landmarks"][name]+=1; joint_totals[name]+=1
                if vis <= low_visibility_threshold: stats["low_visibility"][name]+=1
                if box_ok:
                    x,y=pt["x"],pt["y"]
                    if x < box[0]-bbox_tolerance or y < box[1]-bbox_tolerance or x > box[0]+box[2]+bbox_tolerance or y > box[1]+box[3]+bbox_tolerance:
                        stats["bbox_outside"][name]+=1

    character_reports=[]
    total_instances=sum(v["instances"] for v in per_character.values())
    for (video,cid),s in sorted(per_character.items()):
        coverage={name:round(s["landmarks"][name]/s["instances"],3) for name in LANDMARKS}
        missing=[name for name,value in coverage.items() if value < min_landmark_coverage]
        if s["instances"] < min_character_instances:
            warnings.append(f"{video}/{cid}: only {s['instances']} instances; below recommended {min_character_instances}")
        if missing:
            warnings.append(f"{video}/{cid}: low landmark coverage for {', '.join(missing)}")
        low={k:v for k,v in s["low_visibility"].items() if v}
        if low: warnings.append(f"{video}/{cid}: low-visibility points present ({sum(low.values())})")
        if s["areas"]:
            med=statistics.median(s["areas"])
            if med and any(a > med*4 or a < med/4 for a in s["areas"]):
                warnings.append(f"{video}/{cid}: unusually large bbox scale variation; review identity/box consistency")
        character_reports.append({"source_video":video,"character_id":cid,"instances":s["instances"],
            "landmark_coverage":coverage,"low_visibility_counts":dict(s["low_visibility"]),
            "landmarks_outside_bbox":dict(s["bbox_outside"]),
            "bbox_area_median":round(statistics.median(s["areas"]),5) if s["areas"] else None,
            "frame_index_min":min(s["frames"]),"frame_index_max":max(s["frames"])})
        if sum(s["bbox_outside"].values()):
            warnings.append(f"{video}/{cid}: {sum(s['bbox_outside'].values())} landmarks fall outside bbox tolerance")

    if len(source_videos)<3:
        warnings.append("fewer than 3 source videos; robust train/validation/test evaluation is not possible")
    if not frames: errors.append("dataset is empty")
    present=set(joint_totals)
    absent=sorted(set(LANDMARKS)-present)
    if absent: warnings.append("landmarks absent from entire dataset: "+", ".join(absent))

    status="blocked" if errors else ("review" if warnings else "checks_passed")
    return {"schema_version":"1.0","status":status,"requires_human_review":True,
        "thresholds":{"min_landmark_coverage":min_landmark_coverage,"min_character_instances":min_character_instances,
                      "bbox_tolerance":bbox_tolerance,"low_visibility_threshold":low_visibility_threshold},
        "errors":errors,"warnings":warnings,
        "summary":{"frames":len(frames),"valid_frame_records":valid_frame_records,"source_videos":len(source_videos),
                   "character_tracks":len(per_character),"character_instances":total_instances,
                   "landmark_counts":dict(sorted(joint_totals.items()))},
        "per_character":character_reports,
        "limitations":["Deterministic checks only; no visual inspection or semantic pose validation.",
          "Left/right correctness, identity truth, anatomical plausibility and temporal motion quality require human review.",
          "A checks_passed status is not proof that annotations are accurate or suitable for training."]}

def main():
    p=argparse.ArgumentParser(description="Audit cartoon pose annotation quality")
    p.add_argument("--input",required=True); p.add_argument("--output",default="cartoon-pose-quality-audit.json")
    p.add_argument("--min-landmark-coverage",type=float,default=.65)
    p.add_argument("--min-character-instances",type=int,default=8)
    p.add_argument("--bbox-tolerance",type=float,default=.04)
    a=p.parse_args()
    payload=json.loads(Path(a.input).read_text(encoding="utf-8"))
    report=audit_dataset(payload,a.min_landmark_coverage,a.min_character_instances,a.bbox_tolerance)
    Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":report["status"],"summary":report["summary"],"errors":len(report["errors"]),"warnings":len(report["warnings"])}))
    if report["status"]=="blocked": raise SystemExit(2)
if __name__=="__main__": main()
