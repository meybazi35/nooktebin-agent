"""Run a compatible local YOLO pose checkpoint on a video."""
import argparse,json
from pathlib import Path
from cartoon_pose_dataset import CANONICAL_LANDMARKS
from cartoon_pose_model_contract import validate_contract

def _array(value):
    if hasattr(value,"cpu"):value=value.cpu()
    if hasattr(value,"numpy"):value=value.numpy()
    return value.tolist() if hasattr(value,"tolist") else value

def build_prediction_frame(source_video,frame_index,width,height,boxes_xyxy,keypoints_xy,keypoint_conf=None,names=CANONICAL_LANDMARKS,confidence_threshold=.25):
    characters=[];boxes=_array(boxes_xyxy);points=_array(keypoints_xy)
    confs=_array(keypoint_conf) if keypoint_conf is not None else None
    for i,box in enumerate(boxes):
        if i>=len(points):break
        x1,y1,x2,y2=[float(v) for v in box[:4]]
        x1=max(0,min(width,x1));x2=max(0,min(width,x2));y1=max(0,min(height,y1));y2=max(0,min(height,y2))
        if x2<=x1 or y2<=y1:continue
        bbox=[x1/width,y1/height,(x2-x1)/width,(y2-y1)/height];landmarks={}
        for j,name in enumerate(names):
            if j>=len(points[i]):break
            px,py=float(points[i][j][0]),float(points[i][j][1])
            score=float(confs[i][j]) if confs is not None and i<len(confs) and j<len(confs[i]) else 1.0
            visible=score if score>=confidence_threshold else 0.0
            landmarks[name]={"x":max(0,min(1,px/width)),"y":max(0,min(1,py/height)),"visibility":visible}
        characters.append({"character_id":f"detection-{i:03d}","bbox":bbox,"landmarks":landmarks})
    return {"source_video":str(source_video),"frame_index":int(frame_index),"width":int(width),"height":int(height),"characters":characters}

def main():
    p=argparse.ArgumentParser(description="Convert YOLO pose predictions to canonical cartoon pose JSON")
    p.add_argument("--video",required=True);p.add_argument("--weights",required=True);p.add_argument("--checkpoint-contract",required=True)
    p.add_argument("--output",default="cartoon-pose-predictions.json");p.add_argument("--overlay-video")
    p.add_argument("--sample-fps",type=float,default=5.0);p.add_argument("--imgsz",type=int,default=640)
    p.add_argument("--confidence",type=float,default=.25);p.add_argument("--keypoint-confidence",type=float,default=.25);p.add_argument("--device",default="cpu")
    a=p.parse_args();video=Path(a.video);weights=Path(a.weights)
    if not video.is_file():raise SystemExit("Input video does not exist")
    if not weights.is_file():raise SystemExit("Weights must be a local checkpoint; downloads are disabled")
    contract=validate_contract(a.checkpoint_contract,weights)
    if not contract["valid"]:raise SystemExit("Checkpoint contract rejected:\\n- "+"\\n- ".join(contract["errors"]))
    if a.sample_fps<=0:raise SystemExit("sample-fps must be positive")
    try:
        import cv2
        from ultralytics import YOLO
    except ImportError:raise SystemExit("Install optional dependencies: pip install ultralytics opencv-python-headless")
    cap=cv2.VideoCapture(str(video))
    if not cap.isOpened():raise SystemExit("Could not open input video")
    fps=cap.get(cv2.CAP_PROP_FPS) or 30.0;stride=max(1,round(fps/a.sample_fps))
    width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH));height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
    model=YOLO(str(weights));frames=[];writer=None
    if a.overlay_video:
        writer=cv2.VideoWriter(a.overlay_video,cv2.VideoWriter_fourcc(*"mp4v"),fps,(width,height))
    frame_index=0;last=None
    try:
        while True:
            ok,frame=cap.read()
            if not ok:break
            if frame_index%stride==0:
                result=model.predict(frame,conf=a.confidence,imgsz=a.imgsz,device=a.device,verbose=False)[0]
                boxes=result.boxes.xyxy if result.boxes is not None else []
                points=result.keypoints.xy if result.keypoints is not None else []
                confs=result.keypoints.conf if result.keypoints is not None else None
                last=build_prediction_frame(video.name,frame_index,width,height,boxes,points,confs,confidence_threshold=a.keypoint_confidence)
                frames.append(last)
            if writer is not None:
                canvas=frame.copy()
                if last and last["frame_index"]==frame_index:
                    for char in last["characters"]:
                        x,y,w,h=char["bbox"];cv2.rectangle(canvas,(int(x*width),int(y*height)),(int((x+w)*width),int((y+h)*height)),(40,220,80),2)
                        for point in char["landmarks"].values():
                            if point["visibility"]>0:cv2.circle(canvas,(int(point["x"]*width),int(point["y"]*height)),3,(40,220,80),-1)
                writer.write(canvas)
            frame_index+=1
    finally:
        cap.release()
        if writer is not None:writer.release()
    payload={"schema_version":"1.0","model_weights":weights.name,"checkpoint_contract_sha256":contract["contract_sha256"],
             "source_video":video.name,"sample_fps_actual":fps/stride,"frames":frames}
    Path(a.output).write_text(json.dumps(payload,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps({"status":"inference_complete","sampled_frames":len(frames),"video_frames":frame_index,
      "sample_fps_actual":fps/stride,"output":a.output,"overlay":a.overlay_video,"identity_tracking":"not_performed"},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
