"""Export validated cartoon pose annotations to COCO keypoints or YOLO pose labels."""
import argparse, json, shutil
from pathlib import Path
from cartoon_pose_dataset import CANONICAL_LANDMARKS, validate_dataset

def _xyv(landmarks, names):
    result=[]
    for name in names:
        p=landmarks.get(name)
        if p is None: result.extend([0.0,0.0,0]); continue
        v=float(p.get("visibility",1.0))
        result.extend([float(p["x"]),float(p["y"]),2 if v >= .5 else 1 if v > 0 else 0])
    return result

def export_coco(split_payload, output_dir, image_root=None, names=CANONICAL_LANDMARKS):
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    categories=[{"id":1,"name":"cartoon_character","keypoints":list(names),
                 "skeleton":[[1,2],[2,3],[3,4],[4,5],[2,6],[6,7],[7,8],[2,9],[9,10],[10,11],[9,12],[12,13],[13,14],[9,15]]}]
    all_images=[]; all_annotations=[]; next_image=1; next_ann=1
    for partition, frames in split_payload["splits"].items():
        images=[]; annotations=[]
        for frame in frames:
            filename=frame.get("image")
            if not filename: continue
            image_id=next_image; next_image+=1
            images.append({"id":image_id,"file_name":filename,"frame_index":frame["frame_index"],
                           "source_video":frame["source_video"],"width":frame.get("width"),"height":frame.get("height")})
            for character in frame["characters"]:
                bbox=character["bbox"]; x,y,w,h=bbox
                keypoints=_xyv(character["landmarks"],names)
                width,height=frame.get("width"),frame.get("height")
                if width and height:
                    for ki in range(0,len(keypoints),3):
                        keypoints[ki] *= width; keypoints[ki+1] *= height
                    bbox=[x*width,y*height,w*width,h*height]
                else:
                    raise ValueError("COCO export requires width and height on every frame")
                visible=sum(1 for i in range(2,len(keypoints),3) if keypoints[i]>0)
                annotations.append({"id":next_ann,"image_id":image_id,"category_id":1,
                    "character_id":character["character_id"],"bbox":bbox,"area":bbox[2]*bbox[3],
                    "keypoints":keypoints,"num_keypoints":visible,"iscrowd":0})
                next_ann+=1
            if image_root:
                src=Path(image_root)/filename
                if src.exists():
                    dest=out/partition/"images"/Path(filename).name; dest.parent.mkdir(parents=True,exist_ok=True)
                    shutil.copy2(src,dest)
        doc={"info":{"description":"Cartoon pose dataset","format":"COCO keypoints pixel xy coordinates"},
             "images":images,"annotations":annotations,"categories":categories}
        target=out/partition; target.mkdir(parents=True,exist_ok=True)
        (target/"annotations.json").write_text(json.dumps(doc,ensure_ascii=False,indent=2),encoding="utf-8")
        all_images.extend(images); all_annotations.extend(annotations)
    return {"format":"coco-keypoints","partitions":list(split_payload["splits"]),"images":len(all_images),"annotations":len(all_annotations),"keypoints":list(names)}

def export_yolo(split_payload, output_dir, image_root=None, names=CANONICAL_LANDMARKS):
    out=Path(output_dir); out.mkdir(parents=True,exist_ok=True)
    counts={}
    for partition,frames in split_payload["splits"].items():
        label_dir=out/partition/"labels"; label_dir.mkdir(parents=True,exist_ok=True)
        image_dir=out/partition/"images"; image_dir.mkdir(parents=True,exist_ok=True)
        count=0
        for frame in frames:
            stem=Path(frame.get("image",f"frame-{frame['frame_index']}")).stem
            lines=[]
            for character in frame["characters"]:
                x,y,w,h=character["bbox"]
                cx,cy=x+w/2,y+h/2
                values=[0,cx,cy,w,h]+_xyv(character["landmarks"],names)
                lines.append(" ".join(str(v) for v in values))
                count+=1
            (label_dir/(stem+".txt")).write_text("\n".join(lines)+("\n" if lines else ""),encoding="utf-8")
            if image_root:
                src=Path(image_root)/frame["image"]
                if src.exists(): shutil.copy2(src,image_dir/src.name)
        counts[partition]=count
    config={"path":str(out.resolve()),"train":"train/images","val":"validation/images","test":"test/images",
            "kpt_shape":[len(names),3],"flip_idx":list(range(len(names))),"names":{"0":"cartoon_character"},
            "landmark_names":list(names),"note":"Review flip_idx for left/right landmark swaps before training."}
    (out/"dataset.yaml").write_text("\n".join([f"path: {config['path']}",f"train: {config['train']}",f"val: {config['val']}",f"test: {config['test']}",f"kpt_shape: [{len(names)}, 3]","flip_idx: [0, 1, 5, 6, 7, 2, 3, 4, 8, 12, 13, 14, 9, 10, 11]","names:","  0: cartoon_character","landmark_names:"]+[f"  - {n}" for n in names]),encoding="utf-8")
    return {"format":"yolo-pose","instances_by_partition":counts,"keypoints":list(names),"yaml":str(out/"dataset.yaml")}

def main():
    p=argparse.ArgumentParser();p.add_argument("--input",required=True);p.add_argument("--output",required=True)
    p.add_argument("--format",choices=["coco","yolo"],default="coco");p.add_argument("--image-root")
    a=p.parse_args(); payload=json.loads(Path(a.input).read_text(encoding="utf-8"))
    if "splits" not in payload: raise SystemExit("Input must be split JSON from cartoon_pose_dataset.py")
    frames=[f for part in payload["splits"].values() for f in part]
    audit=validate_dataset({"frames":frames})
    if not audit["valid"]: raise SystemExit("Invalid annotations: "+"; ".join(audit["errors"][:8]))
    result=export_coco(payload,a.output,a.image_root) if a.format=="coco" else export_yolo(payload,a.output,a.image_root)
    print(json.dumps(result,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
