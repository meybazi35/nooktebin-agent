"""Optional YOLO-pose adapter for cartoon landmark extraction.

A custom pose checkpoint trained on cartoon annotations is strongly recommended.
The stock human checkpoint is only a smoke-test baseline and is not expected to
reliably detect sticker/cartoon anatomy.
"""
import argparse
import json
from pathlib import Path

COCO17_NAMES = ["nose","left_eye","right_eye","left_ear","right_ear",
    "left_shoulder","right_shoulder","left_elbow","right_elbow","left_wrist",
    "right_wrist","left_hip","right_hip","left_knee","right_knee","left_ankle","right_ankle"]
COCO17_TO_CARTOON = {
    "head_center": "nose",
    "shoulder_left": "left_shoulder", "elbow_left": "left_elbow",
    "wrist_left": "left_wrist", "shoulder_right": "right_shoulder",
    "elbow_right": "right_elbow", "wrist_right": "right_wrist",
    "hip_left": "left_hip", "knee_left": "left_knee",
    "ankle_left": "left_ankle", "hip_right": "right_hip",
    "knee_right": "right_knee", "ankle_right": "right_ankle",
}
DERIVED = {
    "neck": ("shoulder_left", "shoulder_right"),
    "hip_center": ("hip_left", "hip_right"),
    "hand_left": ("wrist_left",), "hand_right": ("wrist_right",),
    "foot_left": ("ankle_left",), "foot_right": ("ankle_right",),
}


def _midpoint(points, names):
    valid=[points[n] for n in names if n in points]
    if len(valid)!=len(names): return None
    return [sum(p[i] for p in valid)/len(valid) for i in range(3)]


def map_keypoints(keypoints, source_names, confidence_threshold=0.25, custom_map=None):
    """Map one detector instance to the canonical cartoon landmark vocabulary."""
    mapping=custom_map or {target:source for target,source in COCO17_TO_CARTOON.items()}
    result={}
    for target,source in mapping.items():
        if source not in source_names: continue
        idx=source_names.index(source)
        if idx>=len(keypoints): continue
        row=keypoints[idx]
        if len(row)<3: continue
        x,y,conf=float(row[0]),float(row[1]),float(row[2])
        if conf<confidence_threshold: continue
        result[target]=[max(0.0,min(1.0,x)),max(0.0,min(1.0,y)),max(0.0,min(1.0,conf))]
    for target,sources in DERIVED.items():
        point=_midpoint(result,sources)
        if point is not None: result[target]=point
    return result


def _iou(a,b):
    ax,ay,aw,ah=a; bx,by,bw,bh=b
    x1=max(ax,bx); y1=max(ay,by); x2=min(ax+aw,bx+bw); y2=min(ay+ah,by+bh)
    inter=max(0,x2-x1)*max(0,y2-y1)
    union=aw*ah+bw*bh-inter
    return inter/union if union>0 else 0.0


def _track_instances(instances, previous, next_id, frame_index, iou_threshold=.15):
    pairs=[]
    for i,item in enumerate(instances):
        for tid,old in previous.items():
            overlap=_iou(item["bbox"],old["bbox"])
            if overlap>=iou_threshold: pairs.append((overlap,i,tid))
    assigned={}; used=set()
    for overlap,i,tid in sorted(pairs,reverse=True):
        if i not in assigned and tid not in used:
            assigned[i]=tid; used.add(tid)
    current={}
    for i,item in enumerate(instances):
        tid=assigned.get(i)
        if tid is None: tid=f"cartoon-{next_id}"; next_id+=1
        item["track_id"]=tid
        current[tid]={"bbox":item["bbox"],"last_frame":frame_index}
    return current,next_id


def detect_video(video_path,weights,output_path,confidence=.25,keypoint_confidence=.25,
                 sample_fps=5.0,imgsz=640,device=None,keypoint_map_path=None, source_keypoint_names_path=None,
                 overlay_path=None):
    try:
        import cv2
        from ultralytics import YOLO
    except ImportError as exc:
        raise RuntimeError("Install optional dependencies: ultralytics and opencv-python-headless") from exc
    if sample_fps<=0 or not 0<=confidence<=1 or not 0<=keypoint_confidence<=1:
        raise ValueError("Invalid confidence or sample rate")
    custom_map=None
    if keypoint_map_path:
        custom_map=json.loads(Path(keypoint_map_path).read_text(encoding="utf-8"))
        if not isinstance(custom_map,dict): raise ValueError("keypoint map must be a JSON object")
    names=COCO17_NAMES
    if source_keypoint_names_path:
        names=json.loads(Path(source_keypoint_names_path).read_text(encoding="utf-8"))
        if not isinstance(names,list) or not all(isinstance(x,str) for x in names):
            raise ValueError("source keypoint names must be a JSON string array")
    model=YOLO(str(weights))
    cap=cv2.VideoCapture(str(video_path))
    if not cap.isOpened(): raise ValueError("Could not open video")
    fps=float(cap.get(cv2.CAP_PROP_FPS) or 0); width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
    height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    if fps<=0 or width<=0 or height<=0: cap.release(); raise ValueError("Invalid video metadata")
    stride=max(1,round(fps/sample_fps)); frame_index=0; next_id=1; previous={}
    frames=[]; writer=None
    if overlay_path:
        Path(overlay_path).parent.mkdir(parents=True,exist_ok=True)
        writer=cv2.VideoWriter(str(overlay_path),cv2.VideoWriter_fourcc(*"mp4v"),fps,(width,height))
        if not writer.isOpened(): cap.release(); raise ValueError("Could not create overlay")
    try:
        while True:
            ok,frame=cap.read()
            if not ok: break
            if frame_index%stride==0:
                kwargs={"source":frame,"conf":confidence,"imgsz":imgsz,"verbose":False}
                if device is not None: kwargs["device"]=device
                result=model.predict(**kwargs)[0]
                instances=[]
                if result.keypoints is not None and result.boxes is not None:
                    xyxy=result.boxes.xyxy.cpu().numpy()
                    kdata=result.keypoints.data.cpu().numpy()
                    for box,points in zip(xyxy,kdata):
                        x1,y1,x2,y2=map(float,box)
                        norm=[]
                        for p in points:
                            norm.append([float(p[0])/width,float(p[1])/height,float(p[2]) if len(p)>2 else 1.0])
                        landmarks=map_keypoints(norm,names,keypoint_confidence,custom_map)
                        if not landmarks: continue
                        instances.append({"bbox":[max(0,x1/width),max(0,y1/height),
                          min(1,(x2-x1)/width),min(1,(y2-y1)/height)],"landmarks":landmarks})
                previous,next_id=_track_instances(instances,previous,next_id,frame_index)
                frames.append({"frame":frame_index,"characters":[
                  {"track_id":x["track_id"],"landmarks":x["landmarks"]} for x in instances]})
                if writer is not None:
                    for item in instances:
                        x,y,w,h=item["bbox"]; x1,y1=int(x*width),int(y*height)
                        cv2.rectangle(frame,(x1,y1),(int((x+w)*width),int((y+h)*height)),(50,230,90),2)
                        for name,p in item["landmarks"].items():
                            px,py=int(p[0]*width),int(p[1]*height)
                            cv2.circle(frame,(px,py),4,(0,220,255),-1)
                            cv2.putText(frame,name,(px+4,py-4),cv2.FONT_HERSHEY_SIMPLEX,.3,(255,255,255),1)
                        cv2.putText(frame,item["track_id"],(x1,max(20,y1-6)),cv2.FONT_HERSHEY_SIMPLEX,.5,(50,230,90),1)
            if writer is not None: writer.write(frame)
            frame_index+=1
    finally:
        cap.release()
        if writer is not None: writer.release()
    payload={"schema_version":"1.0","fps":fps,"frames":frames}
    Path(output_path).parent.mkdir(parents=True,exist_ok=True)
    Path(output_path).write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
    return {"frames_processed":frame_index,"sampled_frames":len(frames),
      "detected_character_instances":sum(len(f["characters"]) for f in frames),
      "annotations":str(output_path),"overlay":str(overlay_path) if overlay_path else None,
      "weights":str(weights),"detector":"ultralytics_yolo_pose",
      "warning":"Detection quality depends on checkpoint training data. Stock human pose weights are not validated for cartoons."}


def main():
    p=argparse.ArgumentParser(description="Extract cartoon landmarks with a YOLO pose checkpoint")
    p.add_argument("--video",required=True); p.add_argument("--weights",required=True)
    p.add_argument("--output",default="cartoon-landmarks.json"); p.add_argument("--overlay-video")
    p.add_argument("--keypoint-map"); p.add_argument("--source-keypoint-names")
    p.add_argument("--confidence",type=float,default=.25)
    p.add_argument("--keypoint-confidence",type=float,default=.25); p.add_argument("--sample-fps",type=float,default=5)
    p.add_argument("--imgsz",type=int,default=640); p.add_argument("--device")
    a=p.parse_args()
    result=detect_video(a.video,a.weights,a.output,a.confidence,a.keypoint_confidence,
      a.sample_fps,a.imgsz,a.device,a.keypoint_map,a.source_keypoint_names,a.overlay_video)
    print(json.dumps(result,ensure_ascii=False))


if __name__=="__main__": main()
