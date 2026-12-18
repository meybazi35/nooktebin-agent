"""Export canonical cartoon-pose split JSON to Ultralytics YOLO Pose format."""
from __future__ import annotations
import argparse, hashlib, json, shutil
from collections import defaultdict
from pathlib import Path

LANDMARKS = (
    "head_center", "neck", "shoulder_left", "elbow_left", "wrist_left",
    "shoulder_right", "elbow_right", "wrist_right", "hip_center",
    "hip_left", "knee_left", "ankle_left", "hip_right", "knee_right", "ankle_right",
)
FLIP_IDX = [0, 1, 5, 6, 7, 2, 3, 4, 8, 12, 13, 14, 9, 10, 11]
SKELETON = [
    [0,1], [1,2], [2,3], [3,4], [1,5], [5,6], [6,7],
    [1,8], [8,9], [9,10], [10,11], [8,12], [12,13], [13,14], [9,12],
]
SPLITS = ("train", "validation", "test")

def _safe_name(image_path: Path, source_text: str) -> str:
    digest = hashlib.sha1(source_text.encode("utf-8")).hexdigest()[:12]
    return f"{image_path.stem}-{digest}{image_path.suffix.lower()}"

def _visibility(value):
    # Canonical annotations store 0..1 visibility/confidence. YOLO Pose expects 0/1/2.
    if value <= 0: return 0
    return 2 if value >= 0.5 else 1

def _validate_split_payload(payload):
    errors=[]
    if not isinstance(payload,dict) or not isinstance(payload.get("splits"),dict):
        return ["input must contain a splits object"]
    splits=payload["splits"]
    for name in SPLITS:
        if not isinstance(splits.get(name),list) or not splits[name]:
            errors.append(f"{name} split is missing or empty")
    video_owner={}
    seen_frames=set()
    for split_name in SPLITS:
        for fi,frame in enumerate(splits.get(split_name,[])):
            if not isinstance(frame,dict):
                errors.append(f"{split_name}[{fi}] is not an object"); continue
            video=frame.get("source_video")
            idx=frame.get("frame_index")
            if not isinstance(video,str) or not video:
                errors.append(f"{split_name}[{fi}] has no source_video"); continue
            if not isinstance(idx,int) or idx<0:
                errors.append(f"{split_name}[{fi}] has invalid frame_index"); continue
            owner=video_owner.setdefault(video,split_name)
            if owner != split_name: errors.append(f"source-video leakage: {video} in {owner} and {split_name}")
            key=(video,idx)
            if key in seen_frames: errors.append(f"duplicate frame key: {video}#{idx}")
            seen_frames.add(key)
            if not isinstance(frame.get("image"),str) or not frame["image"]:
                errors.append(f"{split_name}[{fi}] missing image path")
            chars=frame.get("characters")
            if not isinstance(chars,list) or not chars:
                errors.append(f"{split_name}[{fi}] has no characters"); continue
            for ci,ch in enumerate(chars):
                p=f"{split_name}[{fi}].characters[{ci}]"
                if not isinstance(ch,dict): errors.append(f"{p} invalid"); continue
                box=ch.get("bbox")
                if not isinstance(box,list) or len(box)!=4 or any(not isinstance(v,(int,float)) or not 0<=v<=1 for v in box) or box[2]<=0 or box[3]<=0 or box[0]+box[2]>1.000001 or box[1]+box[3]>1.000001:
                    errors.append(f"{p}.bbox must be normalized xywh inside image")
                lm=ch.get("landmarks")
                if not isinstance(lm,dict): errors.append(f"{p}.landmarks missing"); continue
                unknown=set(lm)-set(LANDMARKS)
                if unknown: errors.append(f"{p} has unknown landmarks: {sorted(unknown)}")
                for name,pt in lm.items():
                    if not isinstance(pt,dict) or any(not isinstance(pt.get(k),(int,float)) or not 0<=pt[k]<=1 for k in ("x","y")):
                        errors.append(f"{p}.{name} has invalid normalized x/y"); continue
                    vis=pt.get("visibility",1)
                    if not isinstance(vis,(int,float)) or not 0<=vis<=1: errors.append(f"{p}.{name} visibility must be 0..1")
    return errors

def export_dataset(payload, images_root, output_dir):
    errors=_validate_split_payload(payload)
    if errors: raise ValueError("invalid split dataset: "+"; ".join(errors[:12]))
    images_root=Path(images_root).resolve()
    output=Path(output_dir).resolve()
    output.mkdir(parents=True,exist_ok=True)
    classes=sorted({str(ch.get("class_name") or "cartoon_character")
                    for split in SPLITS for frame in payload["splits"][split] for ch in frame["characters"]})
    class_ids={name:i for i,name in enumerate(classes)}
    manifest={"schema_version":"1.0","format":"ultralytics-yolo-pose","keypoint_names":list(LANDMARKS),
              "kpt_shape":[len(LANDMARKS),3],"flip_idx":FLIP_IDX,"skeleton":SKELETON,
              "class_ids":class_ids,"requires_human_review":True,"splits":{},"warnings":[]}
    all_image_refs={}
    for split in SPLITS:
        grouped=defaultdict(list)
        image_sources={}
        for frame in payload["splits"][split]:
            raw=Path(frame["image"])
            src=(raw if raw.is_absolute() else images_root/raw).resolve()
            if not src.is_file(): raise FileNotFoundError(f"source image missing for {split}: {src}")
            try: rel=src.relative_to(images_root).as_posix()
            except ValueError: rel=src.as_posix()
            if rel in image_sources:
                out_name=image_sources[rel]
            else:
                out_name=_safe_name(src,rel)
                image_sources[rel]=out_name
            image_key=(split,rel)
            if image_key in all_image_refs and all_image_refs[image_key]!=out_name:
                raise ValueError(f"conflicting image mapping: {rel}")
            all_image_refs[image_key]=out_name
            for ch in frame["characters"]:
                x,y,w,h=ch["bbox"]
                class_name=str(ch.get("class_name") or "cartoon_character")
                parts=[str(class_ids[class_name]),f"{x+w/2:.8f}",f"{y+h/2:.8f}",f"{w:.8f}",f"{h:.8f}"]
                for name in LANDMARKS:
                    point=ch["landmarks"].get(name)
                    if point is None:
                        parts.extend(["0","0","0"])
                    else:
                        vis=_visibility(float(point.get("visibility",1)))
                        if vis==0: parts.extend(["0","0","0"])
                        else: parts.extend([f"{float(point['x']):.8f}",f"{float(point['y']):.8f}",str(vis)])
                grouped[out_name].append(" ".join(parts))
        for rel,out_name in image_sources.items():
            src=(Path(rel) if Path(rel).is_absolute() else images_root/rel).resolve()
            dest=output/"images"/split/out_name
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copy2(src,dest)
        for out_name,lines in grouped.items():
            label_name=Path(out_name).with_suffix(".txt").name
            dest=output/"labels"/split/label_name
            dest.parent.mkdir(parents=True,exist_ok=True)
            dest.write_text("\n".join(lines)+"\n",encoding="utf-8")
        manifest["splits"][split]={"images":len(image_sources),"instances":sum(len(v) for v in grouped.values())}
    names_yaml=", ".join(f"{i}: {json.dumps(name,ensure_ascii=False)}" for name,i in class_ids.items())
    yaml_text=(f"path: {json.dumps(str(output),ensure_ascii=False)}\n"
               "train: images/train\nval: images/validation\ntest: images/test\n"
               f"kpt_shape: [{len(LANDMARKS)}, 3]\n"
               f"flip_idx: {json.dumps(FLIP_IDX)}\n"
               f"names:\n  {names_yaml}\n")
    (output/"dataset.yaml").write_text(yaml_text,encoding="utf-8")
    (output/"export-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    return manifest

def main():
    p=argparse.ArgumentParser(description="Export cartoon pose splits to Ultralytics YOLO Pose")
    p.add_argument("--input",required=True,help="JSON from cartoon_pose_dataset.py --split-output")
    p.add_argument("--images-root",default=".",help="Root used to resolve relative image paths")
    p.add_argument("--output-dir",default="yolo-cartoon-pose")
    p.add_argument("--quality-audit",help="Optional JSON from cartoon_pose_quality_audit.py")
    args=p.parse_args()
    payload=json.loads(Path(args.input).read_text(encoding="utf-8"))
    if args.quality_audit:
        audit=json.loads(Path(args.quality_audit).read_text(encoding="utf-8"))
        if audit.get("status")=="blocked": raise SystemExit("Export blocked: quality audit contains structural errors")
    report=export_dataset(payload,args.images_root,args.output_dir)
    print(json.dumps({"status":"exported","output_dir":str(Path(args.output_dir).resolve()),
                      "dataset_yaml":str(Path(args.output_dir).resolve()/"dataset.yaml"),
                      "splits":report["splits"],"requires_human_review":True},ensure_ascii=False,indent=2))
if __name__=="__main__": main()
