"""Guarded local YOLO Pose training with explicit keypoint-contract verification."""
from __future__ import annotations
import argparse, hashlib, json
from pathlib import Path

CANONICAL_LANDMARKS = (
    "head_center", "neck", "shoulder_left", "elbow_left", "wrist_left",
    "shoulder_right", "elbow_right", "wrist_right", "hip_center",
    "hip_left", "knee_left", "ankle_left", "hip_right", "knee_right", "ankle_right",
)
FLIP_IDX = [0,1,5,6,7,2,3,4,8,12,13,14,9,10,11]

def sha256_file(path):
    digest=hashlib.sha256()
    with Path(path).open("rb") as stream:
        for chunk in iter(lambda:stream.read(1024*1024),b""): digest.update(chunk)
    return digest.hexdigest()

def validate_training_inputs(data_yaml, weights, readiness_report, checkpoint_contract):
    errors=[];notes=[]
    data=Path(data_yaml);weight=Path(weights);readiness=Path(readiness_report);contract_path=Path(checkpoint_contract)
    for path,label in ((data,"dataset YAML"),(weight,"local checkpoint"),(readiness,"training-readiness report"),(contract_path,"checkpoint keypoint contract")):
        if not path.is_file(): errors.append(f"{label} does not exist: {path}")
    if errors:return {"valid":False,"errors":errors,"notes":notes}
    try:
        import yaml
        cfg=yaml.safe_load(data.read_text(encoding="utf-8"))
        root=Path(cfg.get("path",data.parent))
        if not root.is_absolute(): root=(data.parent/root).resolve()
        expected_kpt=[len(CANONICAL_LANDMARKS),3]
        if cfg.get("kpt_shape")!=expected_kpt: errors.append(f"dataset kpt_shape must be {expected_kpt}")
        if cfg.get("flip_idx")!=FLIP_IDX: errors.append("dataset flip_idx does not match canonical left/right mapping")
        for key in ("train","val","test"):
            value=cfg.get(key)
            if not value: errors.append(f"dataset YAML missing {key} path");continue
            folder=Path(value);folder=folder if folder.is_absolute() else root/folder
            if not folder.is_dir() or not any(p.is_file() for p in folder.iterdir()):
                errors.append(f"{key} image folder missing or empty: {folder}")
            labels=folder.parent.parent/"labels"/folder.name
            if not labels.is_dir() or not any(labels.glob("*.txt")):
                errors.append(f"{key} label folder missing or empty: {labels}")
    except ImportError: errors.append("PyYAML is required to validate dataset YAML")
    except Exception as exc: errors.append(f"invalid dataset YAML: {exc}")
    try:
        report=json.loads(readiness.read_text(encoding="utf-8"))
        if report.get("ready") is not True: errors.append("training-readiness report is not ready")
        if report.get("source_video_leakage") is not False: errors.append("source-video leakage is not explicitly ruled out")
    except Exception as exc: errors.append(f"invalid readiness report: {exc}")
    try:
        contract=json.loads(contract_path.read_text(encoding="utf-8"))
        if contract.get("keypoint_names")!=list(CANONICAL_LANDMARKS):
            errors.append("checkpoint keypoint_names must exactly match the canonical 15-landmark order")
        if contract.get("flip_idx")!=FLIP_IDX: errors.append("checkpoint flip_idx does not match canonical mapping")
        if contract.get("kpt_shape")!=[15,3]: errors.append("checkpoint kpt_shape must be [15, 3]")
        if contract.get("bbox_format")!="xywh_normalized": errors.append("checkpoint contract bbox_format must be xywh_normalized")
        notes.append("Checkpoint compatibility is based on the supplied contract declaration; weight tensors are not independently inspected.")
    except Exception as exc: errors.append(f"invalid checkpoint contract: {exc}")
    return {"valid":not errors,"errors":errors,"notes":notes,
            "checkpoint_sha256":sha256_file(weight) if weight.is_file() else None,
            "checkpoint_contract_sha256":sha256_file(contract_path) if contract_path.is_file() else None}

def main():
    p=argparse.ArgumentParser(description="Train a local cartoon-pose YOLO checkpoint after all safety gates pass")
    p.add_argument("--data",required=True);p.add_argument("--weights",required=True)
    p.add_argument("--readiness-report",required=True);p.add_argument("--checkpoint-contract",required=True)
    p.add_argument("--output-project",default="runs/cartoon-pose");p.add_argument("--name",default="cartoon-pose-baseline")
    p.add_argument("--epochs",type=int,default=50);p.add_argument("--imgsz",type=int,default=640)
    p.add_argument("--batch",type=int,default=8);p.add_argument("--device",default="cpu")
    p.add_argument("--confirm-training",action="store_true")
    a=p.parse_args()
    if not a.confirm_training: raise SystemExit("Training not started: explicit --confirm-training is required.")
    if a.epochs<1 or a.imgsz<32 or a.batch<1: raise SystemExit("epochs/batch must be positive and imgsz >= 32")
    validation=validate_training_inputs(a.data,a.weights,a.readiness_report,a.checkpoint_contract)
    if not validation["valid"]: raise SystemExit("Training blocked:\\n- "+"\\n- ".join(validation["errors"]))
    try: from ultralytics import YOLO
    except ImportError: raise SystemExit("Install optional dependencies: pip install ultralytics pyyaml")
    model=YOLO(str(Path(a.weights).resolve()))
    result=model.train(data=str(Path(a.data).resolve()),epochs=a.epochs,imgsz=a.imgsz,batch=a.batch,
                       device=a.device,project=a.output_project,name=a.name,exist_ok=False,pretrained=True)
    save=Path(result.save_dir)
    manifest={"status":"training_finished","save_dir":str(save.resolve()),
              "best_weights":str((save/"weights"/"best.pt").resolve()),
              "last_weights":str((save/"weights"/"last.pt").resolve()),
              "dataset_yaml":str(Path(a.data).resolve()),"checkpoint_sha256":validation["checkpoint_sha256"],
              "checkpoint_contract_sha256":validation["checkpoint_contract_sha256"],
              "compatibility_basis":"external_contract_declaration_not_weight_tensor_inspection",
              "human_review_required":True,"test_set_must_remain_held_out":True}
    (save/"training-manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
