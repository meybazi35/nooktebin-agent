"""QC for manually or externally annotated 2D cartoon landmarks.

This module validates annotations and measures geometric motion. It does not detect
landmarks from pixels or infer artistic quality.
"""
import argparse
import json
import math
from pathlib import Path

LANDMARKS = (
    "head_center", "neck",
    "shoulder_left", "elbow_left", "wrist_left", "hand_left",
    "shoulder_right", "elbow_right", "wrist_right", "hand_right",
    "hip_center", "hip_left", "knee_left", "ankle_left", "foot_left",
    "hip_right", "knee_right", "ankle_right", "foot_right",
)
SKELETON_EDGES = (
    ("head_center","neck"), ("neck","shoulder_left"),
    ("shoulder_left","elbow_left"), ("elbow_left","wrist_left"),
    ("wrist_left","hand_left"), ("neck","shoulder_right"),
    ("shoulder_right","elbow_right"), ("elbow_right","wrist_right"),
    ("wrist_right","hand_right"), ("neck","hip_center"),
    ("hip_center","hip_left"), ("hip_left","knee_left"),
    ("knee_left","ankle_left"), ("ankle_left","foot_left"),
    ("hip_center","hip_right"), ("hip_right","knee_right"),
    ("knee_right","ankle_right"), ("ankle_right","foot_right"),
)
ANGLE_TRIPLETS = {
    "elbow_left": ("shoulder_left","elbow_left","wrist_left"),
    "elbow_right": ("shoulder_right","elbow_right","wrist_right"),
    "knee_left": ("hip_left","knee_left","ankle_left"),
    "knee_right": ("hip_right","knee_right","ankle_right"),
    "shoulder_left": ("neck","shoulder_left","elbow_left"),
    "shoulder_right": ("neck","shoulder_right","elbow_right"),
}


def _point(value):
    if not isinstance(value, (list, tuple)) or len(value) not in (2,3):
        raise ValueError("landmark must be [x,y] or [x,y,confidence]")
    x,y=float(value[0]),float(value[1])
    confidence=float(value[2]) if len(value)==3 else 1.0
    if not all(math.isfinite(v) for v in (x,y,confidence)):
        raise ValueError("landmark values must be finite")
    if not (0 <= x <= 1 and 0 <= y <= 1 and 0 <= confidence <= 1):
        raise ValueError("normalized x/y and confidence must be in [0,1]")
    return (x,y,confidence)


def validate_annotations(data):
    if not isinstance(data,dict) or data.get("schema_version")!="1.0":
        raise ValueError("expected annotation schema_version 1.0")
    fps=float(data.get("fps",0))
    if not math.isfinite(fps) or fps<=0: raise ValueError("fps must be positive")
    frames=data.get("frames")
    if not isinstance(frames,list) or not frames: raise ValueError("frames must be a non-empty list")
    seen=set(); normalized=[]
    for frame in frames:
        index=int(frame["frame"])
        if index<0 or index in seen: raise ValueError("frame indices must be unique and non-negative")
        seen.add(index); chars=frame.get("characters",[])
        if not isinstance(chars,list): raise ValueError("characters must be a list")
        ids=set(); out=[]
        for char in chars:
            tid=str(char.get("track_id","")).strip()
            if not tid or tid in ids: raise ValueError("track_id must be non-empty and unique per frame")
            ids.add(tid); raw=char.get("landmarks",{})
            if not isinstance(raw,dict): raise ValueError("landmarks must be an object")
            unknown=set(raw)-set(LANDMARKS)
            if unknown: raise ValueError("unknown landmarks: "+", ".join(sorted(unknown)))
            points={name:_point(value) for name,value in raw.items()}
            out.append({"track_id":tid,"landmarks":points})
        normalized.append({"frame":index,"characters":out})
    normalized.sort(key=lambda f:f["frame"])
    return fps,normalized


def _angle(a,b,c):
    v1=(a[0]-b[0],a[1]-b[1]); v2=(c[0]-b[0],c[1]-b[1])
    n1=math.hypot(*v1); n2=math.hypot(*v2)
    if n1<1e-8 or n2<1e-8: return None
    cosine=max(-1.0,min(1.0,(v1[0]*v2[0]+v1[1]*v2[1])/(n1*n2)))
    return round(math.degrees(math.acos(cosine)),2)


def analyze_annotations(data, confidence_threshold=0.35):
    fps,frames=validate_annotations(data)
    if not 0<=confidence_threshold<=1: raise ValueError("confidence_threshold must be in [0,1]")
    by_track={}
    for frame in frames:
        for char in frame["characters"]:
            by_track.setdefault(char["track_id"],[]).append((frame["frame"],char["landmarks"]))
    reports={}
    for tid,observations in by_track.items():
        joint_reports={}
        for joint in LANDMARKS:
            rows=[]
            for fi,points in observations:
                p=points.get(joint)
                if p and p[2]>=confidence_threshold: rows.append((fi,p))
            if not rows: continue
            speeds=[]
            for (f1,p1),(f2,p2) in zip(rows,rows[1:]):
                dt=(f2-f1)/fps
                if dt>0: speeds.append(math.dist(p1[:2],p2[:2])/dt)
            joint_reports[joint]={"visible_observations":len(rows),
                "visibility_ratio":round(len(rows)/len(observations),4),
                "path_length_normalized":round(sum(math.dist(a[1][:2],b[1][:2]) for a,b in zip(rows,rows[1:])),6),
                "peak_speed_normalized_per_second":round(max(speeds),6) if speeds else 0}
        angle_reports={}
        for name,(a,b,c) in ANGLE_TRIPLETS.items():
            samples=[]
            for fi,points in observations:
                if all(k in points and points[k][2]>=confidence_threshold for k in (a,b,c)):
                    value=_angle(points[a],points[b],points[c])
                    if value is not None: samples.append({"frame":fi,"degrees":value})
            if samples: angle_reports[name]={"samples":samples,
                "range_degrees":round(max(x["degrees"] for x in samples)-min(x["degrees"] for x in samples),2)}
        reports[tid]={"observations":len(observations),"first_frame":observations[0][0],
            "last_frame":observations[-1][0],"joint_metrics":joint_reports,"joint_angles":angle_reports,
            "review_note":"Geometric measurements only; interpret with the original animation."}
    return {"schema_version":"1.0","status":"analyzed" if reports else "no_tracks",
        "source":"annotated_cartoon_2d_landmarks","fps":fps,"frame_count":len(frames),
        "track_count":len(reports),"tracks":reports,
        "limitations":["Landmarks must be manually annotated or supplied by an external detector.",
          "2D points cannot establish depth, contact forces, true weight transfer, or anatomical correctness.",
          "Missing/occluded points reduce coverage; camera movement can affect apparent trajectories.",
          "Angle and speed values are measurements, not automatic artistic-quality scores."],
        "human_review_required":True}


def draw_overlay(video_path, annotation_data, output_path, confidence_threshold=0.35):
    try: import cv2
    except ImportError as exc: raise RuntimeError("Install opencv-python-headless") from exc
    fps,frames=validate_annotations(annotation_data)
    indexed={f["frame"]:f["characters"] for f in frames}
    cap=cv2.VideoCapture(str(video_path))
    if not cap.isOpened(): raise ValueError("Could not open video")
    source_fps=float(cap.get(cv2.CAP_PROP_FPS) or fps)
    width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH)); height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    Path(output_path).parent.mkdir(parents=True,exist_ok=True)
    writer=cv2.VideoWriter(str(output_path),cv2.VideoWriter_fourcc(*"mp4v"),source_fps,(width,height))
    if not writer.isOpened(): cap.release(); raise ValueError("Could not create overlay")
    frame_index=0
    try:
        while True:
            ok,frame=cap.read()
            if not ok: break
            for char in indexed.get(frame_index,[]):
                points=char["landmarks"]
                for a,b in SKELETON_EDGES:
                    if a in points and b in points and points[a][2]>=confidence_threshold and points[b][2]>=confidence_threshold:
                        p1=(int(points[a][0]*width),int(points[a][1]*height))
                        p2=(int(points[b][0]*width),int(points[b][1]*height))
                        cv2.line(frame,p1,p2,(80,240,100),3,cv2.LINE_AA)
                for name,p in points.items():
                    if p[2]>=confidence_threshold:
                        xy=(int(p[0]*width),int(p[1]*height))
                        cv2.circle(frame,xy,5,(40,220,255),-1,cv2.LINE_AA)
                        cv2.putText(frame,name, (xy[0]+5,xy[1]-5),cv2.FONT_HERSHEY_SIMPLEX,.35,(255,255,255),1,cv2.LINE_AA)
                cv2.putText(frame,char["track_id"],(18,30),cv2.FONT_HERSHEY_SIMPLEX,.65,(255,255,255),2)
            writer.write(frame); frame_index+=1
    finally:
        cap.release(); writer.release()
    return {"frames_rendered":frame_index,"output":str(output_path)}


def main():
    parser=argparse.ArgumentParser(description="Analyze annotated 2D cartoon landmarks")
    parser.add_argument("--annotations",required=True); parser.add_argument("--output",default="cartoon-landmark-report.json")
    parser.add_argument("--video"); parser.add_argument("--overlay-video")
    parser.add_argument("--confidence-threshold",type=float,default=.35)
    args=parser.parse_args()
    data=json.loads(Path(args.annotations).read_text(encoding="utf-8"))
    report=analyze_annotations(data,args.confidence_threshold)
    Path(args.output).parent.mkdir(parents=True,exist_ok=True)
    Path(args.output).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    if args.video and args.overlay_video: draw_overlay(args.video,data,args.overlay_video,args.confidence_threshold)
    print(json.dumps({"status":report["status"],"track_count":report["track_count"],"output":args.output},ensure_ascii=False))


if __name__=="__main__": main()
