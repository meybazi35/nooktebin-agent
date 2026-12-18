"""One-command local preparation: validate, audit, split and export cartoon pose data."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cartoon_pose_dataset import validate_dataset, split_by_source_video
from cartoon_pose_quality_audit import audit_dataset
from export_cartoon_pose_yolo_dataset import export_dataset

def training_readiness(split_payload, quality_status, min_instances_per_split=30,
                        min_source_videos_per_split=1, min_train_landmark_observations=5):
    errors=[];warnings=[];details={}
    splits=split_payload.get("splits",{})
    for name in ("train","validation","test"):
        frames=splits.get(name,[])
        videos={f.get("source_video") for f in frames}
        instances=[ch for f in frames for ch in f.get("characters",[])]
        counts={}
        for ch in instances:
            for joint,point in ch.get("landmarks",{}).items():
                if float(point.get("visibility",1))>0:
                    counts[joint]=counts.get(joint,0)+1
        details[name]={"frames":len(frames),"source_videos":len(videos),
                       "instances":len(instances),"landmark_observations":counts}
        if not frames: errors.append(f"{name} split is empty")
        if len(videos)<min_source_videos_per_split:
            warnings.append(f"{name}: only {len(videos)} source videos; minimum {min_source_videos_per_split}")
        if len(instances)<min_instances_per_split:
            warnings.append(f"{name}: {len(instances)} instances; minimum {min_instances_per_split}")
    train_counts=details.get("train",{}).get("landmark_observations",{})
    from cartoon_pose_dataset import CANONICAL_LANDMARKS
    for joint in CANONICAL_LANDMARKS:
        count=train_counts.get(joint,0)
        if count<min_train_landmark_observations:
            warnings.append(f"train: {joint} has {count} visible observations; minimum {min_train_landmark_observations}")
    if quality_status!="checks_passed":
        warnings.append("deterministic quality audit has unresolved warnings; human review required")
    ready=not errors and not warnings
    return {"schema_version":"1.0","ready":ready,"source_video_leakage":False,
            "training_allowed_by_audit":ready,"errors":errors,"warnings":warnings,
            "thresholds":{"min_instances_per_split":min_instances_per_split,
                          "min_source_videos_per_split":min_source_videos_per_split,
                          "min_train_landmark_observations":min_train_landmark_observations},
            "splits":details,"training_started":False}

def prepare(annotation_payload, images_root, output_dir, validation=.15, test=.15, seed=17,
            min_landmark_coverage=.65, min_character_instances=8, require_clean_audit=False,
            min_instances_per_split=30, min_source_videos_per_split=1, min_train_landmark_observations=5,\n            held_out_test_videos=None):
    output=Path(output_dir)
    output.mkdir(parents=True,exist_ok=True)
    structural=validate_dataset(annotation_payload)
    (output/"annotation-validation.json").write_text(json.dumps(structural,ensure_ascii=False,indent=2),encoding="utf-8")
    if not structural["valid"]:
        raise ValueError("annotation validation failed: "+"; ".join(structural["errors"][:10]))
    quality=audit_dataset(annotation_payload,min_landmark_coverage=min_landmark_coverage,
                          min_character_instances=min_character_instances)
    (output/"quality-audit.json").write_text(json.dumps(quality,ensure_ascii=False,indent=2),encoding="utf-8")
    if quality["status"]=="blocked":
        raise ValueError("quality audit blocked dataset: "+"; ".join(quality["errors"][:10]))
    if require_clean_audit and quality["status"]!="checks_passed":
        raise ValueError("clean quality audit required; inspect quality-audit.json")
    split=split_by_source_video(annotation_payload,validation=validation,test=test,seed=seed,\n                                 held_out_test_videos=held_out_test_videos)
    (output/"splits.json").write_text(json.dumps(split,ensure_ascii=False,indent=2),encoding="utf-8")
    readiness=training_readiness(split,quality["status"],min_instances_per_split,
                                 min_source_videos_per_split,min_train_landmark_observations)
    (output/"training-readiness.json").write_text(json.dumps(readiness,ensure_ascii=False,indent=2),encoding="utf-8")
    manifest=export_dataset(split,images_root,output/"yolo-dataset")
    report={"schema_version":"1.0","status":"ready_for_human_review" if quality["status"]=="checks_passed" else "exported_with_review_warnings",
            "training_started":False,"training_ready":readiness["ready"],"training_readiness_warnings":readiness["warnings"],"requires_human_review":True,
            "validation":structural["summary"],"quality_status":quality["status"],
            "quality_warnings":quality["warnings"],"source_video_split":split["source_video_split"],
            "export":manifest["splits"],"dataset_yaml":str((output/"yolo-dataset"/"dataset.yaml").resolve()),
            "next_gate":"Review source frames, annotation overlay, keypoint order and labels before any model training."}
    (output/"dataset-preparation-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description="Prepare a cartoon pose dataset in one local command")
    p.add_argument("--input",required=True);p.add_argument("--images-root",default=".")
    p.add_argument("--output-dir",default="prepared-cartoon-pose-dataset")
    p.add_argument("--validation",type=float,default=.15);p.add_argument("--test",type=float,default=.15)
    p.add_argument("--seed",type=int,default=17);p.add_argument("--min-landmark-coverage",type=float,default=.65)
    p.add_argument("--min-character-instances",type=int,default=8)
    p.add_argument("--require-clean-audit",action="store_true")
    p.add_argument("--min-instances-per-split",type=int,default=30)
    p.add_argument("--min-source-videos-per-split",type=int,default=1)
    p.add_argument("--min-train-landmark-observations",type=int,default=5)\n    p.add_argument("--held-out-test-video",action="append",default=[])
    a=p.parse_args()
    payload=json.loads(Path(a.input).read_text(encoding="utf-8"))
    try:
        report=prepare(payload,a.images_root,a.output_dir,a.validation,a.test,a.seed,
                       a.min_landmark_coverage,a.min_character_instances,a.require_clean_audit,
                       a.min_instances_per_split,a.min_source_videos_per_split,a.min_train_landmark_observations,\n                       a.held_out_test_video or None)
    except (ValueError,FileNotFoundError) as exc:
        print(json.dumps({"status":"blocked","reason":str(exc)},ensure_ascii=False))
        raise SystemExit(2)
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
