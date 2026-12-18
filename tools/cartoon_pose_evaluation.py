"""Evaluate predicted cartoon landmarks against held-out annotations."""
import argparse,json,math
from pathlib import Path

def iou(a,b):
    ax,ay,aw,ah=a;bx,by,bw,bh=b
    x1=max(ax,bx);y1=max(ay,by);x2=min(ax+aw,bx+bw);y2=min(ay+ah,by+bh)
    inter=max(0,x2-x1)*max(0,y2-y1);union=aw*ah+bw*bh-inter
    return inter/union if union>0 else 0.0

def evaluate(ground_truth,predictions,pck_threshold=.05,match_iou=.25):
    gt_frames=ground_truth.get("frames",[]);pred_frames=predictions.get("frames",[])
    pred_map={(f.get("source_video"),f.get("frame_index")):f.get("characters",[]) for f in pred_frames}
    total=matched=joint_total=joint_correct=0;errors=[];missed=[]
    for frame in gt_frames:
        key=(frame.get("source_video"),frame.get("frame_index")); preds=list(pred_map.get(key,[]))
        for gt in frame.get("characters",[]):
            total+=1
            best=None;best_iou=0
            for idx,pred in enumerate(preds):
                score=iou(gt.get("bbox",[0,0,0,0]),pred.get("bbox",[0,0,0,0]))
                if score>best_iou:best,best_iou=idx,score
            if best is None or best_iou<match_iou:
                missed.append({"source_video":key[0],"frame_index":key[1],"character_id":gt.get("character_id"),"reason":"no_bbox_match"})
                continue
            pred=preds.pop(best);matched+=1
            scale=max(1e-8,math.sqrt(gt["bbox"][2]**2+gt["bbox"][3]**2))
            for name,point in gt.get("landmarks",{}).items():
                if float(point.get("visibility",1))<=0:continue
                q=pred.get("landmarks",{}).get(name)
                joint_total+=1
                if not q: errors.append(None);continue
                err=math.hypot(float(point["x"])-float(q["x"]),float(point["y"])-float(q["y"]))/scale
                errors.append(err)
                if err<=pck_threshold:joint_correct+=1
    valid_errors=[e for e in errors if e is not None]
    return {"status":"evaluated","ground_truth_instances":total,"matched_instances":matched,
            "instance_recall":matched/total if total else 0.0,"visible_ground_truth_joints":joint_total,
            "pck_threshold_normalized_by_bbox_diagonal":pck_threshold,
            "pck":joint_correct/joint_total if joint_total else 0.0,
            "mean_normalized_joint_error":sum(valid_errors)/len(valid_errors) if valid_errors else None,
            "missing_joint_predictions":sum(e is None for e in errors),"unmatched_instances":missed,
            "limitations":["PCK is a geometric metric, not an artistic-quality score.","Predictions must use the same normalized landmark schema.","Review identity matching and occlusion cases manually."]}

def main():
    p=argparse.ArgumentParser();p.add_argument("--ground-truth",required=True);p.add_argument("--predictions",required=True);p.add_argument("--output",default="pose-evaluation.json");p.add_argument("--pck-threshold",type=float,default=.05)
    a=p.parse_args();gt=json.loads(Path(a.ground_truth).read_text(encoding="utf-8"));pr=json.loads(Path(a.predictions).read_text(encoding="utf-8"))
    report=evaluate(gt,pr,a.pck_threshold);Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8");print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
