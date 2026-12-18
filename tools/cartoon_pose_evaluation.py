"""Evaluate pose predictions against held-out annotations."""
import argparse,json,math
from pathlib import Path

def iou(a,b):
    ax,ay,aw,ah=a;bx,by,bw,bh=b
    x1,y1=max(ax,bx),max(ay,by);x2,y2=min(ax+aw,bx+bw),min(ay+ah,by+bh)
    inter=max(0,x2-x1)*max(0,y2-y1);union=aw*ah+bw*bh-inter
    return inter/union if union>0 else 0.0

def evaluate(ground_truth,predictions,pck_threshold=.05,match_iou=.25,split_name='unknown'):
    gt_frames=ground_truth.get("frames",[]);pred_frames=predictions.get("frames",[])
    pred_map={(f.get("source_video"),f.get("frame_index")):list(f.get("characters",[])) for f in pred_frames}
    total_predictions=sum(len(f.get("characters",[])) for f in pred_frames)
    total_gt=matched=joint_total=joint_correct=0;errors=[];missed=[];per_joint={}
    for frame in gt_frames:
        key=(frame.get("source_video"),frame.get("frame_index"));candidates=pred_map.get(key,[])
        for gt in frame.get("characters",[]):
            total_gt+=1;best_index=None;best_score=0.0
            for index,pred in enumerate(candidates):
                score=iou(gt.get("bbox",[0,0,0,0]),pred.get("bbox",[0,0,0,0]))
                if score>best_score:best_index,best_score=index,score
            if best_index is None or best_score<match_iou:
                missed.append({"source_video":key[0],"frame_index":key[1],"character_id":gt.get("character_id"),"reason":"no_bbox_match"})
                for name,point in gt.get("landmarks",{}).items():
                    if float(point.get("visibility",1))<=0:continue
                    joint_total+=1
                    stats=per_joint.setdefault(name,{"total":0,"correct":0,"missing":0,"errors":[]})
                    stats["total"]+=1;stats["missing"]+=1;errors.append(None)
                continue
            pred=candidates.pop(best_index);matched+=1
            box=gt.get("bbox",[0,0,0,0]);scale=max(1e-8,math.hypot(box[2],box[3]))
            for name,point in gt.get("landmarks",{}).items():
                if float(point.get("visibility",1))<=0:continue
                joint_total+=1;stats=per_joint.setdefault(name,{"total":0,"correct":0,"missing":0,"errors":[]});stats["total"]+=1
                pp=pred.get("landmarks",{}).get(name)
                if not pp or float(pp.get("visibility",1))<=0:
                    errors.append(None);stats["missing"]+=1;continue
                error=math.hypot(float(point["x"])-float(pp["x"]),float(point["y"])-float(pp["y"]))/scale
                errors.append(error);stats["errors"].append(error)
                if error<=pck_threshold:joint_correct+=1;stats["correct"]+=1
    valid=[e for e in errors if e is not None]
    per_landmark={n:{"visible_ground_truth":s["total"],"pck":s["correct"]/s["total"] if s["total"] else 0.0,
      "mean_normalized_error":sum(s["errors"])/len(s["errors"]) if s["errors"] else None,
      "missing_predictions":s["missing"]} for n,s in sorted(per_joint.items())}
    return {"status":"evaluated","evaluation_split":split_name,"held_out_test_claimed":split_name=="test","ground_truth_instances":total_gt,"predicted_instances":total_predictions,
      "matched_instances":matched,"instance_recall":matched/total_gt if total_gt else 0.0,
      "instance_precision":matched/total_predictions if total_predictions else 0.0,
      "false_positive_instances":max(0,total_predictions-matched),"visible_ground_truth_joints":joint_total,
      "pck_threshold_normalized_by_bbox_diagonal":pck_threshold,"pck":joint_correct/joint_total if joint_total else 0.0,
      "mean_normalized_joint_error":sum(valid)/len(valid) if valid else None,
      "missing_joint_predictions":sum(e is None for e in errors),"per_landmark":per_landmark,
      "unmatched_instances":missed,"limitations":["PCK is geometric, not an artistic-quality score.",
      "Predictions must use the same normalized landmark schema.","Review identity matching and occlusion cases manually."]}

def main():
    p=argparse.ArgumentParser();p.add_argument("--ground-truth",required=True);p.add_argument("--predictions",required=True)
    p.add_argument("--output",default="pose-evaluation.json");p.add_argument("--pck-threshold",type=float,default=.05)
    p.add_argument("--split-name",choices=("train","validation","test","unknown"),default="unknown")
    a=p.parse_args();gt=json.loads(Path(a.ground_truth).read_text(encoding="utf-8"))
    pred=json.loads(Path(a.predictions).read_text(encoding="utf-8"));report=evaluate(gt,pred,a.pck_threshold,split_name=a.split_name)
    Path(a.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
