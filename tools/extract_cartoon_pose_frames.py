"""Extract representative frames for cartoon pose annotation."""
import argparse, json
from pathlib import Path

def dhash(gray):
    """Return a 64-bit difference hash from a 9x8 grayscale matrix."""
    if len(gray) != 8 or any(len(row) != 9 for row in gray):
        raise ValueError("dHash input must be an 8x9 grayscale matrix")
    bits = 0
    for row in gray:
        for x in range(8):
            bits = (bits << 1) | int(row[x] > row[x + 1])
    return bits

def hamming(a, b):
    return (int(a) ^ int(b)).bit_count()

def should_keep_hash(candidate, kept_hashes, threshold=5):
    return all(hamming(candidate, old) > threshold for old in kept_hashes)

def extract(video_path, output_dir, sample_fps=2.0, duplicate_threshold=5, scene_threshold=0.42, max_frames=500):
    try:
        import cv2
    except ImportError as exc:
        raise RuntimeError("Install opencv-python-headless to extract video frames") from exc
    if sample_fps <= 0 or duplicate_threshold < 0 or not 0 <= scene_threshold <= 1 or max_frames < 1:
        raise ValueError("Invalid sampling or deduplication settings")
    cap = cv2.VideoCapture(str(video_path))
    if not cap.isOpened(): raise ValueError("Could not open input video")
    fps = float(cap.get(cv2.CAP_PROP_FPS) or 0)
    if fps <= 0: cap.release(); raise ValueError("Invalid video FPS")
    stride = max(1, round(fps / sample_fps))
    out = Path(output_dir); out.mkdir(parents=True, exist_ok=True)
    kept_hashes, records = [], []
    previous_hist = None
    frame_index = 0
    try:
        while len(records) < max_frames:
            ok, frame = cap.read()
            if not ok: break
            if frame_index % stride == 0:
                height, width = frame.shape[:2]
                small = cv2.resize(frame, (9, 8), interpolation=cv2.INTER_AREA)
                gray = cv2.cvtColor(small, cv2.COLOR_BGR2GRAY)
                hash_value = dhash(gray.tolist())
                hsv = cv2.cvtColor(frame, cv2.COLOR_BGR2HSV)
                hist = cv2.calcHist([hsv], [0, 1], None, [24, 16], [0, 180, 0, 256])
                cv2.normalize(hist, hist)
                scene_cut = previous_hist is not None and cv2.compareHist(previous_hist, hist, cv2.HISTCMP_BHATTACHARYYA) >= scene_threshold
                previous_hist = hist
                if scene_cut or should_keep_hash(hash_value, kept_hashes, duplicate_threshold):
                    name = f"frame-{frame_index:07d}.jpg"
                    target = out / name
                    if not cv2.imwrite(str(target), frame): raise RuntimeError(f"Could not write {target}")
                    kept_hashes.append(hash_value)
                    records.append({"source_video": Path(video_path).name, "frame_index": frame_index,
                                    "image": name, "width": width, "height": height,
                                    "perceptual_hash": f"{hash_value:016x}", "scene_cut_before": bool(scene_cut)})
            frame_index += 1
    finally:
        cap.release()
    manifest = {"schema_version": "1.0", "source_video": Path(video_path).name,
                "source_fps": fps, "sample_fps": sample_fps, "frames": records}
    (out / "frame-manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"frames_read": frame_index, "frames_kept": len(records), "output": str(out / "frame-manifest.json")}

def main():
    p=argparse.ArgumentParser(description="Extract representative cartoon frames for pose annotation")
    p.add_argument("--video", required=True); p.add_argument("--output-dir", default="pose-frames")
    p.add_argument("--sample-fps", type=float, default=2); p.add_argument("--duplicate-threshold", type=int, default=5)
    p.add_argument("--scene-threshold", type=float, default=.42); p.add_argument("--max-frames", type=int, default=500)
    a=p.parse_args()
    print(json.dumps(extract(a.video,a.output_dir,a.sample_fps,a.duplicate_threshold,a.scene_threshold,a.max_frames),ensure_ascii=False))
if __name__ == "__main__": main()
