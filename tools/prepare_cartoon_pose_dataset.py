"""One-command local preparation: validate, audit, split and export cartoon pose data."""
from __future__ import annotations
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cartoon_pose_dataset import validate_dataset, split_by_source_video
from cartoon_pose_quality_audit import audit_dataset
from export_cartoon_pose_yolo_dataset import export_dataset

def prepare(annotation_payload, images_root, output_dir, validation=.15, test=.15, seed=17,
            min_landmark_coverage=.65, min_character_instances=8, require_clean_audit=False):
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
    split=split_by_source_video(annotation_payload,validation=validation,test=test,seed=seed)
    (output/"splits.json").write_text(json.dumps(split,ensure_ascii=False,indent=2),encoding="utf-8")
    manifest=export_dataset(split,images_root,output/"yolo-dataset")
    report={"schema_version":"1.0","status":"ready_for_human_review" if quality["status"]=="checks_passed" else "exported_with_review_warnings",
            "training_started":False,"requires_human_review":True,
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
    a=p.parse_args()
    payload=json.loads(Path(a.input).read_text(encoding="utf-8"))
    try:
        report=prepare(payload,a.images_root,a.output_dir,a.validation,a.test,a.seed,
                       a.min_landmark_coverage,a.min_character_instances,a.require_clean_audit)
    except (ValueError,FileNotFoundError) as exc:
        print(json.dumps({"status":"blocked","reason":str(exc)},ensure_ascii=False))
        raise SystemExit(2)
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
