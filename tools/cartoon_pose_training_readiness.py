"""Pre-training audit for grouped cartoon-pose datasets."""
import argparse,json
from collections import Counter
from pathlib import Path
from cartoon_pose_dataset import CANONICAL_LANDMARKS

def audit_split(split_payload, min_instances=30, min_videos=3, min_landmark_observations=5):
    errors=[];warnings=[];splits=split_payload.get("splits",{})
    required=("train","validation","test")
    for name in required:
        if name not in splits: errors.append(f"missing split: {name}")
        elif not splits[name]: errors.append(f"{name} split is empty")
    videos={name:{f.get("source_video") for f in splits.get(name,[])} for name in required}
    for i,a in enumerate(required):
        for b in required[i+1:]:
            overlap=videos[a]&videos[b]
            if overlap: errors.append(f"source-video leakage between {a} and {b}: {sorted(overlap)}")
    report={"schema_version":"1.0","splits":{},"source_video_leakage":False}
    total=0
    for name in required:
        frames=splits.get(name,[]);instances=0;counts=Counter()
        for frame in frames:
            for char in frame.get("characters",[]):
                instances+=1
                for joint,p in char.get("landmarks",{}).items():
                    if float(p.get("visibility",1))>0: counts[joint]+=1
        total+=instances
        report["splits"][name]={"frames":len(frames),"source_videos":len(videos[name]),"instances":instances,"landmark_observations":dict(counts)}
        if instances<min_instances: warnings.append(f"{name}: only {instances} instances; recommended minimum is {min_instances}")
        if len(videos[name])<min_videos: warnings.append(f"{name}: only {len(videos[name])} source videos; recommended minimum is {min_videos}")
    train_counts=report["splits"].get("train",{}).get("landmark_observations",{})
    for joint in CANONICAL_LANDMARKS:
        count=train_counts.get(joint,0)
        if count<min_landmark_observations: warnings.append(f"train: {joint} has {count} visible observations; recommended minimum is {min_landmark_observations}")
    report["source_video_leakage"]=any("source-video leakage" in e for e in errors)
    report["total_instances"]=total;report["ready"]=not errors;report["errors"]=errors;report["warnings"]=warnings
    report["training_allowed_by_audit"]=not errors
    return report

def main():
    p=argparse.ArgumentParser();p.add_argument("--input",required=True);p.add_argument("--output",default="training-readiness.json")
    p.add_argument("--min-instances",type=int,default=30);p.add_argument("--min-videos",type=int,default=3);p.add_argument("--min-landmark-observations",type=int,default=5)
    a=p.parse_args();payload=json.loads(Path(a.input).read_text(encoding="utf-8"))
    report=audit_split(payload,a.min_instances,a.min_videos,a.min_landmark_observations)
    Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if not report["ready"]: raise SystemExit(2)
if __name__=="__main__":main()
