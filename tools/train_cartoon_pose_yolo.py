"""Explicitly gated Ultralytics YOLO pose trainer; requires local weights and audited data."""
import argparse,json
from pathlib import Path

def validate_training_inputs(data_yaml,weights,readiness_report):
    errors=[];yaml_path=Path(data_yaml);weight_path=Path(weights);report_path=Path(readiness_report)
    if not yaml_path.is_file():errors.append("dataset YAML does not exist")
    if not weight_path.is_file():errors.append("weights must be a local checkpoint file; automatic downloads are disabled")
    if not report_path.is_file():errors.append("readiness report does not exist")
    else:
        report=json.loads(report_path.read_text(encoding="utf-8"))
        if not report.get("ready"):errors.append("dataset readiness audit did not pass")
        if report.get("source_video_leakage"):errors.append("source-video leakage detected")
    if yaml_path.is_file():
        try:
            import yaml
            cfg=yaml.safe_load(yaml_path.read_text(encoding="utf-8"));root=Path(cfg.get("path",yaml_path.parent))
            for key in ("train","val","test"):
                entry=cfg.get(key)
                if not entry:errors.append(f"dataset YAML missing {key} path");continue
                folder=Path(entry);folder=folder if folder.is_absolute() else root/folder
                if not folder.exists() or not any(folder.iterdir()):errors.append(f"{key} image folder is missing or empty")\n                labels=folder.parent/"labels"\n                if not labels.exists() or not any(labels.glob("*.txt")):errors.append(f"{key} labels folder is missing or has no label files")
        except ImportError: errors.append("PyYAML is required to validate dataset YAML")
        except Exception as exc: errors.append(f"invalid dataset YAML: {exc}")
    return errors

def main():
    p=argparse.ArgumentParser();p.add_argument("--data",required=True);p.add_argument("--weights",required=True)
    p.add_argument("--readiness-report",required=True);p.add_argument("--output-project",default="runs/cartoon-pose")
    p.add_argument("--name",default="sticker-pose-baseline");p.add_argument("--epochs",type=int,default=50)
    p.add_argument("--imgsz",type=int,default=640);p.add_argument("--batch",type=int,default=8)
    p.add_argument("--device",default="cpu");p.add_argument("--confirm-training",action="store_true")
    a=p.parse_args()
    if not a.confirm_training:raise SystemExit("Training not started. Re-run with --confirm-training after reviewing cost and data.")
    if a.epochs<1 or a.imgsz<32 or a.batch<1:raise SystemExit("epochs, batch must be positive and imgsz >= 32")
    errors=validate_training_inputs(a.data,a.weights,a.readiness_report)
    if errors:raise SystemExit("Training blocked:\n- "+"\n- ".join(errors))
    try:from ultralytics import YOLO
    except ImportError:raise SystemExit("Install optional dependency: pip install ultralytics pyyaml")
    model=YOLO(a.weights)
    result=model.train(data=a.data,epochs=a.epochs,imgsz=a.imgsz,batch=a.batch,device=a.device,project=a.output_project,name=a.name,exist_ok=False,pretrained=True)
    print(json.dumps({"status":"training_finished","save_dir":str(result.save_dir),"best_weights":str(Path(result.save_dir)/"weights"/"best.pt"),"last_weights":str(Path(result.save_dir)/"weights"/"last.pt"),"note":"Evaluate only on held-out test videos; inspect predictions and overlays."},indent=2))
if __name__=="__main__":main()
