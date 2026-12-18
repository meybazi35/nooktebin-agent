"""Merge per-video annotation exports and copy images into a collision-safe folder."""
from __future__ import annotations
import argparse, hashlib, json, re, shutil
from pathlib import Path

def merge_exports(input_files, image_roots, output_json, output_images):
    if len(input_files)!=len(image_roots):
        raise ValueError("provide exactly one images root for each annotation JSON")
    output_images=Path(output_images).resolve();output_images.mkdir(parents=True,exist_ok=True)
    merged=[];seen=set();copied={}
    for input_file,images_root in zip(input_files,image_roots):
        source=Path(input_file)
        payload=json.loads(source.read_text(encoding="utf-8"))
        if not isinstance(payload,dict) or not isinstance(payload.get("frames"),list):
            raise ValueError(f"{source} must contain a frames array")
        root=Path(images_root).resolve()
        for fi,raw_frame in enumerate(payload["frames"]):
            if not isinstance(raw_frame,dict): raise ValueError(f"{source}: frame {fi} is invalid")
            frame=dict(raw_frame)
            video=frame.get("source_video");idx=frame.get("frame_index")
            if not isinstance(video,str) or not video.strip() or not isinstance(idx,int) or idx<0:
                raise ValueError(f"{source}: frame {fi} needs source_video and non-negative frame_index")
            key=(video,idx)
            if key in seen: raise ValueError(f"duplicate annotation frame: {video}#{idx}")
            seen.add(key)
            image=frame.get("image")
            if not isinstance(image,str) or not image: raise ValueError(f"{video}#{idx}: image path missing")
            src=(Path(image) if Path(image).is_absolute() else root/image).resolve()
            if not src.is_file(): raise FileNotFoundError(f"missing image for {video}#{idx}: {src}")
            slug=re.sub(r"[^A-Za-z0-9_-]+","-",Path(video).stem).strip("-") or "video"
            digest=hashlib.sha1(f"{video}/{image}".encode("utf-8")).hexdigest()[:10]
            dest_name=f"{slug}-{digest}{src.suffix.lower()}"
            dest=output_images/dest_name
            if dest_name not in copied:
                shutil.copy2(src,dest);copied[dest_name]=src
            frame["image"]=dest_name
            merged.append(frame)
    merged.sort(key=lambda f:(f["source_video"],f["frame_index"]))
    result={"schema_version":"1.0","frames":merged}
    Path(output_json).parent.mkdir(parents=True,exist_ok=True)
    Path(output_json).write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return {"frames":len(merged),"source_videos":len({f["source_video"] for f in merged}),
            "images_copied":len(copied),"annotations_json":str(Path(output_json).resolve()),
            "images_dir":str(output_images)}

def main():
    p=argparse.ArgumentParser(description="Merge per-video cartoon pose annotation JSON files")
    p.add_argument("--inputs",nargs="+",required=True)
    p.add_argument("--images-roots",nargs="+",required=True)
    p.add_argument("--output",default="merged-cartoon-pose-annotations.json")
    p.add_argument("--images-output",default="merged-pose-frames")
    a=p.parse_args()
    try: result=merge_exports(a.inputs,a.images_roots,a.output,a.images_output)
    except (ValueError,FileNotFoundError) as exc:
        print(json.dumps({"status":"blocked","reason":str(exc)},ensure_ascii=False));raise SystemExit(2)
    print(json.dumps({"status":"merged",**result},ensure_ascii=False,indent=2))
if __name__=="__main__":main()
