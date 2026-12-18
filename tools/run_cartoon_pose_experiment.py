"""One-command orchestration for prepare -> train -> infer -> evaluate -> release review."""
from __future__ import annotations
import argparse,hashlib,json,subprocess,sys
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
TOOLS=ROOT/"tools"

def choose_annotation_inputs(single_annotations,batch_annotations,batch_image_roots):
    if single_annotations and batch_annotations:
        raise ValueError("use either --annotations or --annotation-inputs, not both")
    if batch_annotations:
        if not batch_image_roots or len(batch_annotations)!=len(batch_image_roots):
            raise ValueError("each --annotation-inputs entry needs exactly one matching --images-roots entry")
        return {"mode":"merge_batches","annotations":list(batch_annotations),"image_roots":list(batch_image_roots)}
    if single_annotations:
        if batch_image_roots:raise ValueError("--images-roots is only valid with --annotation-inputs")
        return {"mode":"single","annotations":single_annotations,"image_root":None}
    raise ValueError("provide --annotations or --annotation-inputs")

def create_finetuned_contract(source_contract,trained_weights,output_path):
    """Bind the fine-tuned checkpoint to the same declared 15-point schema."""
    source=Path(source_contract)
    data=json.loads(source.read_text(encoding="utf-8"))
    digest=hashlib.sha256(Path(trained_weights).read_bytes()).hexdigest()
    data["checkpoint_sha256"]=digest
    prior=str(data.get("declaration","")).strip()
    data["declaration"]=(prior+" Fine-tuned checkpoint produced by the guarded cartoon-pose experiment; "
                         "schema inheritance is declared, not independently verified from learned tensors.")
    target=Path(output_path)
    target.write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding="utf-8")
    return {"path":str(target),"checkpoint_sha256":digest}

def validate_test_holdout(split_payload,ground_truth,test_video_name):
    splits=split_payload.get("splits",{})
    test_frames=splits.get("test",[])
    test_keys={(f.get("source_video"),f.get("frame_index")) for f in test_frames}
    gt_frames=ground_truth.get("frames",[])
    gt_keys={(f.get("source_video"),f.get("frame_index")) for f in gt_frames}
    gt_sources={v for v,_ in gt_keys}
    errors=[]
    if not test_frames:errors.append("prepared test split is empty")
    if test_video_name not in {f.get("source_video") for f in test_frames}:
        errors.append("requested test video is not pinned to the prepared test split")
    if not gt_keys:errors.append("held-out annotation file has no frames")
    if gt_sources!={test_video_name}:errors.append("held-out annotations must contain only the selected test video filename")
    if not gt_keys.issubset(test_keys):errors.append("held-out annotation frames are not all present in the prepared test split")
    return {"valid":not errors,"errors":errors,"test_frames":len(test_frames),
            "ground_truth_frames":len(gt_keys),"test_video":test_video_name}

def _run(command,log_path):
    result=subprocess.run(command,cwd=ROOT,text=True,capture_output=True)
    Path(log_path).write_text("COMMAND: "+" ".join(map(str,command))+"\n\nSTDOUT:\n"+result.stdout+"\nSTDERR:\n"+result.stderr,encoding="utf-8")
    if result.returncode:
        raise RuntimeError(f"command failed ({result.returncode}); inspect {log_path}")
    return result

def run(args):
    out=Path(args.output_dir).resolve()
    out.mkdir(parents=True,exist_ok=True)
    report={"schema_version":"1.0","status":"started","steps":[],"training_started":False,
            "automatic_publish":False,"requires_human_review":True}
    source=choose_annotation_inputs(args.annotations,args.annotation_inputs,args.images_roots)
    if source["mode"]=="merge_batches":
        merged_annotations=out/"merged-annotations.json";merged_images=out/"merged-images"
        merge_cmd=[sys.executable,str(TOOLS/"merge_cartoon_pose_annotations.py"),"--inputs",*map(str,source["annotations"]),
                   "--images-roots",*map(str,source["image_roots"]),"--output",str(merged_annotations),"--images-output",str(merged_images)]
        _run(merge_cmd,out/"merge.log")
        annotation_path=merged_annotations;image_root=merged_images
        report["steps"].append({"name":"merge-annotation-batches","status":"completed","annotations":str(merged_annotations),"images":str(merged_images)})
    else:
        annotation_path=Path(source["annotations"]).resolve();image_root=Path(args.images_root).resolve()
    prep_cmd=[sys.executable,str(TOOLS/"prepare_cartoon_pose_dataset.py"),
      "--input",str(annotation_path),"--images-root",str(image_root),
      "--output-dir",str(out/"prepared"),"--validation",str(args.validation),"--test",str(args.test),
      "--seed",str(args.seed),"--min-instances-per-split",str(args.min_instances_per_split),
      "--min-source-videos-per-split",str(args.min_source_videos_per_split),
      "--min-train-landmark-observations",str(args.min_train_landmark_observations)]
    if args.test_video:prep_cmd.extend(["--held-out-test-video",Path(args.test_video).name])
    _run(prep_cmd,out/"prepare.log")
    prep=json.loads((out/"prepared"/"dataset-preparation-report.json").read_text(encoding="utf-8"))
    report["steps"].append({"name":"prepare","status":"completed","report":str(out/"prepared"/"dataset-preparation-report.json")})
    report["training_ready"]=prep.get("training_ready",False)
    if args.prepare_only:
        report["status"]="prepared_only";report["next"]="Review annotations and training-readiness.json before training."
        (out/"workflow-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
        return report
    if not args.confirm_training:raise RuntimeError("Training requires --confirm-training; preparation was completed without training.")
    for value,label in ((args.weights,"local checkpoint"),(args.checkpoint_contract,"checkpoint contract"),
                        (args.test_video,"held-out test video"),(args.test_annotations,"held-out test annotations")):
        if not value or not Path(value).is_file():raise RuntimeError(f"{label} file is missing")
    readiness_path=out/"prepared"/"training-readiness.json"
    readiness=json.loads(readiness_path.read_text(encoding="utf-8"))
    if not readiness.get("ready"):raise RuntimeError("training readiness failed; inspect training-readiness.json")
    splits=json.loads((out/"prepared"/"splits.json").read_text(encoding="utf-8"))
    gt=json.loads(Path(args.test_annotations).read_text(encoding="utf-8"))
    holdout=validate_test_holdout(splits,gt,Path(args.test_video).name)
    if not holdout["valid"]:raise RuntimeError("held-out test validation failed: "+"; ".join(holdout["errors"]))
    report["steps"].append({"name":"test-holdout-validation","status":"passed","details":holdout})
    run_dir=out/("model-run-"+datetime.now().strftime("%Y%m%d-%H%M%S-%f"));run_dir.mkdir(parents=True,exist_ok=False)
    train_cmd=[sys.executable,str(TOOLS/"train_cartoon_pose_yolo_guarded.py"),
      "--data",str((out/"prepared"/"yolo-dataset"/"dataset.yaml").resolve()),
      "--weights",str(Path(args.weights).resolve()),"--readiness-report",str(readiness_path.resolve()),
      "--checkpoint-contract",str(Path(args.checkpoint_contract).resolve()),
      "--output-project",str((run_dir/"runs").resolve()),"--name","cartoon-pose-baseline",
      "--epochs",str(args.epochs),"--imgsz",str(args.imgsz),"--batch",str(args.batch),
      "--device",args.device,"--confirm-training"]
    _run(train_cmd,out/"train.log");report["training_started"]=True
    manifests=list((run_dir/"runs").rglob("training-manifest.json"))
    if len(manifests)!=1:raise RuntimeError("could not uniquely identify training manifest")
    manifest=json.loads(manifests[0].read_text(encoding="utf-8"));best=Path(manifest["best_weights"])
    report["steps"].append({"name":"train","status":"completed","manifest":str(manifests[0]),"best_weights":str(best)})
    predictions=out/"predictions.json";overlay=out/"predictions-overlay.mp4"
    finetuned_contract=create_finetuned_contract(args.checkpoint_contract,best,run_dir/"best-checkpoint-contract.json")
    report["steps"].append({"name":"fine-tuned-checkpoint-contract","status":"created",**finetuned_contract})
    infer_cmd=[sys.executable,str(TOOLS/"run_cartoon_pose_yolo_inference.py"),
      "--video",str(Path(args.test_video).resolve()),"--weights",str(best),
      "--checkpoint-contract",str(Path(finetuned_contract["path"]).resolve()),
      "--output",str(predictions),"--overlay-video",str(overlay),
      "--sample-fps",str(args.sample_fps),"--device",args.device]
    _run(infer_cmd,out/"inference.log")
    report["steps"].append({"name":"inference","status":"completed","predictions":str(predictions),"overlay":str(overlay)})
    evaluation=out/"pose-evaluation.json"
    eval_cmd=[sys.executable,str(TOOLS/"cartoon_pose_evaluation.py"),
      "--ground-truth",str(Path(args.test_annotations).resolve()),"--predictions",str(predictions),
      "--output",str(evaluation),"--split-name","test"]
    _run(eval_cmd,out/"evaluation.log")
    report["steps"].append({"name":"evaluation","status":"completed","report":str(evaluation)})
    gate=out/"model-release-gate.json"
    gate_cmd=[sys.executable,str(TOOLS/"cartoon_pose_model_release_gate.py"),
      "--evaluation",str(evaluation),"--output",str(gate)]
    _run(gate_cmd,out/"release-gate.log")
    gate_report=json.loads(gate.read_text(encoding="utf-8"))
    report["steps"].append({"name":"release-gate","status":gate_report["status"],"report":str(gate)})
    report["status"]="experiment_completed";report["release_authorized"]=False
    report["human_review_required"]=True;report["final_gate"]=gate_report["status"]
    (out/"workflow-report.json").write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    return report

def main():
    p=argparse.ArgumentParser(description="Prepare and optionally train/evaluate a custom cartoon pose model")
    p.add_argument("--annotations");p.add_argument("--annotation-inputs",nargs="+");p.add_argument("--images-roots",nargs="+");p.add_argument("--images-root",default=".")
    p.add_argument("--output-dir",default="cartoon-pose-experiment")
    p.add_argument("--prepare-only",action="store_true");p.add_argument("--confirm-training",action="store_true")
    p.add_argument("--weights");p.add_argument("--checkpoint-contract");p.add_argument("--test-video");p.add_argument("--test-annotations")
    p.add_argument("--validation",type=float,default=.15);p.add_argument("--test",type=float,default=.15);p.add_argument("--seed",type=int,default=17)
    p.add_argument("--min-instances-per-split",type=int,default=30);p.add_argument("--min-source-videos-per-split",type=int,default=1)
    p.add_argument("--min-train-landmark-observations",type=int,default=5)
    p.add_argument("--epochs",type=int,default=50);p.add_argument("--imgsz",type=int,default=640)
    p.add_argument("--batch",type=int,default=8);p.add_argument("--device",default="cpu");p.add_argument("--sample-fps",type=float,default=2.0)
    a=p.parse_args()
    try:result=run(a)
    except Exception as exc:
        print(json.dumps({"status":"blocked_or_failed","reason":str(exc),"automatic_publish":False},ensure_ascii=False,indent=2))
        raise SystemExit(2)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
