"""Color-assisted baseline tracker for flat 2D sticker characters.

It localizes saturated color clusters and tracks their centers. It does NOT infer
anatomical joints or semantic animation quality.
"""
import argparse
import json
import math
from pathlib import Path

COLOR_RANGES = {
    "red": [((0,105,85),(13,255,255)), ((168,105,85),(179,255,255))],
    "cyan": [((75,75,85),(108,255,255))],
    "purple": [((118,65,75),(166,255,255))],
}
PALETTE = {"red":(40,70,255), "cyan":(255,220,40), "purple":(220,80,230)}


def _gap(a,b):
    ax,ay,aw,ah=a[:4]; bx,by,bw,bh=b[:4]
    dx=max(0,bx-(ax+aw),ax-(bx+bw)); dy=max(0,by-(ay+ah),ay-(by+bh))
    return math.hypot(dx,dy)


def _clusters(mask, cv2, min_component_area=35, join_gap=34):
    count,_,stats,centroids=cv2.connectedComponentsWithStats(mask,8)
    parts=[]
    for i in range(1,count):
        x,y,w,h,area=map(int,stats[i])
        if area>=min_component_area:
            parts.append({"bbox":(x,y,w,h,area),"center":tuple(map(float,centroids[i]))})
    groups=[]
    for part in sorted(parts,key=lambda p:p["bbox"][4],reverse=True):
        matches=[g for g in groups if min(_gap(part["bbox"],q["bbox"]) for q in g)<=join_gap]
        if matches:
            target=matches[0]; target.append(part)
            for other in matches[1:]:
                target.extend(other); groups.remove(other)
        else: groups.append([part])
    found=[]
    for group in groups:
        xs=[p["bbox"][0] for p in group]; ys=[p["bbox"][1] for p in group]
        x2=[p["bbox"][0]+p["bbox"][2] for p in group]
        y2=[p["bbox"][1]+p["bbox"][3] for p in group]
        x,y=min(xs),min(ys); w,h=max(x2)-x,max(y2)-y
        area=sum(p["bbox"][4] for p in group)
        if area<500 or w<18 or h<28 or h>700 or w>600: continue
        cx=sum(p["center"][0]*p["bbox"][4] for p in group)/area
        cy=sum(p["center"][1]*p["bbox"][4] for p in group)/area
        ordered=sorted(group,key=lambda p:p["center"][1])
        left=min(group,key=lambda p:p["center"][0]); right=max(group,key=lambda p:p["center"][0])
        found.append({"bbox":[x,y,w,h],"center":[round(cx,2),round(cy,2)],
          "area":area,"component_count":len(group),"anchors":{
          "top_component":list(map(round,ordered[0]["center"])),
          "bottom_component":list(map(round,ordered[-1]["center"])),
          "left_component":list(map(round,left["center"])),
          "right_component":list(map(round,right["center"]))}})
    return sorted(found,key=lambda d:d["center"][0])


def detect_stickers(frame,cv2,min_component_area=35,join_gap=34):
    hsv=cv2.cvtColor(frame,cv2.COLOR_BGR2HSV)
    kernel=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(3,3)); found=[]
    for color,ranges in COLOR_RANGES.items():
        mask=None
        for lower,upper in ranges:
            piece=cv2.inRange(hsv,lower,upper)
            mask=piece if mask is None else cv2.bitwise_or(mask,piece)
        mask=cv2.morphologyEx(mask,cv2.MORPH_OPEN,kernel)
        for item in _clusters(mask,cv2,min_component_area,join_gap):
            item["color"]=color; found.append(item)
    return sorted(found,key=lambda d:(d["color"],d["center"][0]))


def _assign_ids(detections,previous,next_id,max_match_distance,frame_index=None,max_gap_frames=2):
    """Greedy global-distance association with constant-velocity prediction and short gap tolerance."""
    candidates=[]
    for i,d in enumerate(detections):
        for tid,old in previous.items():
            if old["color"]!=d["color"]: continue
            last_frame=old.get("last_frame",frame_index or 0)
            gap=max(1,(frame_index-last_frame) if frame_index is not None else 1)
            if gap>max_gap_frames: continue
            velocity=old.get("velocity",[0.0,0.0])
            predicted=[old["center"][0]+velocity[0]*gap,old["center"][1]+velocity[1]*gap]
            dist=math.dist(d["center"],predicted)
            old_area=old.get("area",d.get("area",1))
            new_area=d.get("area",old_area)
            scale_ratio=max(old_area,new_area)/max(1,min(old_area,new_area))
            # Penalize implausible size changes, but allow moderate perspective/pose changes.
            score=dist + min(80.0,abs(math.log(max(1.0,scale_ratio)))*18.0)
            if dist<=max_match_distance and scale_ratio<=3.5:
                candidates.append((score,dist,i,tid))
    used_i=set(); used_t=set(); ids={}
    for _,_,i,tid in sorted(candidates):
        if i not in used_i and tid not in used_t:
            ids[i]=tid; used_i.add(i); used_t.add(tid)
    for i,d in enumerate(detections):
        if i not in ids: ids[i]=f'{d["color"]}-{next_id}'; next_id+=1
    return ids,next_id


def analyze_video(video_path,output_path,overlay_path=None,sample_fps=5.0,
                  min_component_area=35,join_gap=34,max_match_distance=220):
    try: import cv2
    except ImportError as exc: raise RuntimeError("Install opencv-python-headless") from exc
    if sample_fps<=0 or min_component_area<=0 or join_gap<0 or max_match_distance<=0:
        raise ValueError("Invalid tracking parameters")
    cap=cv2.VideoCapture(str(video_path))
    if not cap.isOpened(): raise ValueError("Could not open input video")
    fps=float(cap.get(cv2.CAP_PROP_FPS) or 0); width=int(cap.get(cv2.CAP_PROP_FRAME_WIDTH) or 0)
    height=int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT) or 0)
    if fps<=0 or width<=0 or height<=0:
        cap.release(); raise ValueError("Invalid video metadata")
    stride=max(1,round(fps/sample_fps)); writer=None
    if overlay_path:
        Path(overlay_path).parent.mkdir(parents=True,exist_ok=True)
        writer=cv2.VideoWriter(str(overlay_path),cv2.VideoWriter_fourcc(*"mp4v"),fps,(width,height))
        if not writer.isOpened(): cap.release(); raise ValueError("Could not create overlay video")
    tracks={}; previous={}; next_id=1; frame_no=0; last_draw=[]; scale=2.0
    shot_index=1; previous_hist=None; cut_threshold=0.58; max_gap_frames=max(1,round(fps*0.8/stride))
    try:
        while True:
            ok,frame=cap.read()
            if not ok: break
            if frame_no%stride==0:
                small=cv2.resize(frame,(max(1,width//2),max(1,height//2)),interpolation=cv2.INTER_AREA)
                hsv_frame=cv2.cvtColor(small,cv2.COLOR_BGR2HSV)
                hist=cv2.calcHist([hsv_frame],[0,1],None,[24,16],[0,180,0,256])
                cv2.normalize(hist,hist)
                if previous_hist is not None:
                    cut_score=float(cv2.compareHist(previous_hist,hist,cv2.HISTCMP_BHATTACHARYYA))
                    if cut_score>cut_threshold:
                        shot_index+=1
                        previous={}
                        next_id=1
                else: cut_score=0.0
                previous_hist=hist
                detections=detect_stickers(small,cv2,min_component_area,join_gap)
                for d in detections:
                    d["bbox"]=[int(round(v*scale)) for v in d["bbox"]]
                    d["center"]=[round(v*scale,2) for v in d["center"]]
                    for point in d["anchors"].values():
                        point[0]=round(point[0]*scale,2); point[1]=round(point[1]*scale,2)
                ids,next_id=_assign_ids(detections,previous,next_id,max_match_distance,
                    frame_index=frame_no,max_gap_frames=max_gap_frames)
                current={}; last_draw=[]
                for i,d in enumerate(detections):
                    tid=f"shot{shot_index}-{ids[i]}"
                    old=previous.get(ids[i])
                    velocity=[0.0,0.0]
                    if old:
                        dt=max(1,frame_no-old.get("last_frame",frame_no))
                        velocity=[(d["center"][k]-old["center"][k])/dt for k in (0,1)]
                    current[ids[i]]={"color":d["color"],"center":d["center"],
                        "velocity":velocity,"last_frame":frame_no,"area":d["area"]}
                    tracks.setdefault(tid,[]).append({"shot":shot_index,"frame":frame_no,"time_seconds":round(frame_no/fps,3),
                      "center":[round(d["center"][0]/width,6),round(d["center"][1]/height,6)],
                      "bbox":[round(d["bbox"][0]/width,6),round(d["bbox"][1]/height,6),
                              round(d["bbox"][2]/width,6),round(d["bbox"][3]/height,6)],
                      "component_count":d["component_count"],"anchors_px":d["anchors"]})
                    if writer is not None: last_draw.append((tid,d))
                previous=current
            if writer is not None:
                for tid,d in last_draw:
                    x,y,w,h=d["bbox"]; color=PALETTE[d["color"]]; cx,cy=map(int,d["center"])
                    cv2.rectangle(frame,(x,y),(x+w,y+h),color,3); cv2.circle(frame,(cx,cy),7,color,-1)
                    cv2.putText(frame,tid,(x,max(30,y-12)),cv2.FONT_HERSHEY_SIMPLEX,.7,color,2,cv2.LINE_AA)
                    for point in d["anchors"].values():
                        cv2.circle(frame,tuple(map(int,point)),4,color,-1,cv2.LINE_AA)
                cv2.putText(frame,"COLOR + COMPONENT TRACKING (NOT ANATOMICAL POSE)",(18,35),
                            cv2.FONT_HERSHEY_SIMPLEX,.62,(245,245,245),2,cv2.LINE_AA)
                writer.write(frame)
            frame_no+=1
    finally:
        cap.release()
        if writer is not None: writer.release()
    reports={}
    for tid,rows in tracks.items():
        if len(rows)<2: continue
        centers=[r["center"] for r in rows]
        speeds=[math.dist(a,b)/max(1,rows[i+1]["frame"]-rows[i]["frame"])
                for i,(a,b) in enumerate(zip(centers,centers[1:]))]
        path=sum(math.dist(a,b) for a,b in zip(centers,centers[1:])); net=math.dist(centers[0],centers[-1])
        reports[tid]={"observations":len(rows),"start_seconds":rows[0]["time_seconds"],
          "end_seconds":rows[-1]["time_seconds"],"path_length_normalized":round(path,6),
          "net_displacement_normalized":round(net,6),
          "path_to_displacement_ratio":round(path/net,4) if net>1e-8 else None,
          "peak_center_speed_normalized_per_frame":round(max(speeds),7) if speeds else 0,
          "max_component_count":max(r["component_count"] for r in rows),
          "review_note":"Center/bbox motion only; component anchors are not semantic joints."}
    report={"schema_version":"1.0","status":"tracks_found" if reports else "no_reliable_tracks",
      "source":"hsv_color_component_sticker_tracker","video":str(video_path),
      "video_metadata":{"fps":fps,"width":width,"height":height,"frames_processed":frame_no},
      "sampling":{"sample_fps":sample_fps,"stride_frames":stride},"shot_count":shot_index,"track_count":len(reports),
      "tracks":reports,"observations":tracks,"overlay_video":str(overlay_path) if overlay_path else None,
      "method":"HSV masks + connected-component clustering + shot-boundary reset + velocity-predicted, size-penalized center association",
      "limitations":["Requires distinct, saturated character colors.","Props, glow effects, or similar backgrounds may create false detections.",
        "Track IDs are scoped to detected shots; histogram cut detection can miss subtle cuts or over-detect lighting changes.",
        "Within a shot, velocity-predicted association bridges only short gaps; crossings and occlusion can still switch IDs.",
        "Component anchors are image-region centers, not anatomical joints.",
        "Center trajectories cannot establish anticipation, weight transfer, contact, acting quality, or intent.",
        "Human review and per-project calibration are required."],"human_review_required":True}
    Path(output_path).parent.mkdir(parents=True,exist_ok=True)
    Path(output_path).write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding="utf-8")
    return report


def main():
    p=argparse.ArgumentParser(description="Color-assisted sticker character tracking")
    p.add_argument("--video",required=True); p.add_argument("--output",default="sticker-motion-report.json")
    p.add_argument("--overlay-video",default=None); p.add_argument("--sample-fps",type=float,default=5)
    p.add_argument("--min-component-area",type=int,default=35); p.add_argument("--join-gap",type=int,default=34)
    p.add_argument("--max-match-distance",type=float,default=220); a=p.parse_args()
    r=analyze_video(a.video,a.output,a.overlay_video,a.sample_fps,a.min_component_area,a.join_gap,a.max_match_distance)
    print(json.dumps({"status":r["status"],"track_count":r["track_count"],
      "frames_processed":r["video_metadata"]["frames_processed"],"output":a.output,
      "overlay":r["overlay_video"]},ensure_ascii=False))


if __name__=="__main__": main()
