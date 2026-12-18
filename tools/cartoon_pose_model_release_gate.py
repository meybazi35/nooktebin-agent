"""Conservative model release gate based on held-out evaluation metrics."""
from __future__ import annotations
import argparse,json
from pathlib import Path

def assess(report,min_instances=50,min_joints=500,min_per_landmark=5,
           min_precision=.85,min_recall=.85,min_pck=.80,max_mean_error=.08,
           max_missing_rate=.15,min_landmark_pck=.65):
    blockers=[];warnings=[]
    if report.get("status")!="evaluated":blockers.append("evaluation report status is not evaluated")
    if report.get("evaluation_split")!="test" or report.get("held_out_test_claimed") is not True:
        blockers.append("evaluation must explicitly identify the reserved held-out test split")
    instances=int(report.get("ground_truth_instances",0));joints=int(report.get("visible_ground_truth_joints",0))
    if instances<min_instances:blockers.append(f"insufficient held-out instances: {instances} < {min_instances}")
    if joints<min_joints:blockers.append(f"insufficient visible held-out landmarks: {joints} < {min_joints}")
    precision=float(report.get("instance_precision",0));recall=float(report.get("instance_recall",0))
    pck=float(report.get("pck",0));mean_error=report.get("mean_normalized_joint_error")
    missing=int(report.get("missing_joint_predictions",0));missing_rate=missing/joints if joints else 1.0
    checks={"instance_precision":{"value":precision,"minimum":min_precision},
      "instance_recall":{"value":recall,"minimum":min_recall},"pck":{"value":pck,"minimum":min_pck},
      "missing_joint_rate":{"value":missing_rate,"maximum":max_missing_rate},
      "mean_normalized_joint_error":{"value":mean_error,"maximum":max_mean_error}}
    if precision<min_precision:warnings.append("instance precision below threshold")
    if recall<min_recall:warnings.append("instance recall below threshold")
    if pck<min_pck:warnings.append("PCK below threshold")
    if missing_rate>max_missing_rate:warnings.append("missing-joint rate above threshold")
    if mean_error is None or float(mean_error)>max_mean_error:warnings.append("mean normalized joint error above threshold or unavailable")
    per=report.get("per_landmark",{});weak=[]
    for name,stats in sorted(per.items()):
        count=int(stats.get("visible_ground_truth",0));score=float(stats.get("pck",0))
        if count<min_per_landmark or score<min_landmark_pck:
            weak.append({"landmark":name,"observations":count,"pck":score})
    if len(per)<15:weak.append({"landmark":"coverage","observations":len(per),"pck":None})
    if weak:warnings.append("one or more landmarks have insufficient observations or low PCK")
    status="blocked" if blockers else ("review" if warnings else "candidate_for_human_release_review")
    return {"schema_version":"1.0","status":status,"release_authorized":False,
      "eligible_for_human_review":status=="candidate_for_human_release_review","requires_human_review":True,
      "blockers":blockers,"warnings":warnings,"checks":checks,"weak_landmarks":weak,
      "thresholds":{"min_instances":min_instances,"min_visible_joints":min_joints,"min_per_landmark":min_per_landmark,
        "min_precision":min_precision,"min_recall":min_recall,"min_pck":min_pck,"max_mean_error":max_mean_error,
        "max_missing_rate":max_missing_rate,"min_landmark_pck":min_landmark_pck},
      "limitations":["The test-split designation is supplied by the operator and is not independently proven.",
        "Metrics are geometric and do not assess artistic quality, identity continuity or temporal smoothness.",
        "Passing thresholds does not authorize deployment or automatic publishing."]}

def main():
    p=argparse.ArgumentParser();p.add_argument("--evaluation",required=True);p.add_argument("--output",default="model-release-gate.json")
    p.add_argument("--min-instances",type=int,default=50);p.add_argument("--min-joints",type=int,default=500)
    p.add_argument("--min-per-landmark",type=int,default=5);p.add_argument("--min-precision",type=float,default=.85)
    p.add_argument("--min-recall",type=float,default=.85);p.add_argument("--min-pck",type=float,default=.80)
    p.add_argument("--max-mean-error",type=float,default=.08);p.add_argument("--max-missing-rate",type=float,default=.15)
    p.add_argument("--min-landmark-pck",type=float,default=.65)
    a=p.parse_args();report=json.loads(Path(a.evaluation).read_text(encoding="utf-8"))
    result=assess(report,a.min_instances,a.min_joints,a.min_per_landmark,a.min_precision,a.min_recall,
      a.min_pck,a.max_mean_error,a.max_missing_rate,a.min_landmark_pck)
    Path(a.output).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(result,ensure_ascii=False,indent=2))
    if result["status"]=="blocked":raise SystemExit(2)
if __name__=="__main__":main()
