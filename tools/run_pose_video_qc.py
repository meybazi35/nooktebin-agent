"""Run free local MediaPipe Pose Landmarker inference on a video.

The model is downloaded on first use and SHA-256 verified. Video frames are
sampled at a configurable rate, converted into normalized keypoints, and
passed to the existing deterministic pose-motion QC engine.
"""
import argparse
import hashlib
import json
import math
import os
import urllib.request
from pathlib import Path

MODEL_URL = "https://huggingface.co/litert-community/MediaPipe-PoseLandmarker-Lite/resolve/main/pose_landmarker_lite.task"
MODEL_SHA256 = "59929e1d1ee95287735ddd833b19cf4ac46d29bc7afddbbf6753c459690d574a"
JOINT_NAMES = [
    "nose", "left_eye_inner", "left_eye", "left_eye_outer",
    "right_eye_inner", "right_eye", "right_eye_outer", "left_ear",
    "right_ear", "mouth_left", "mouth_right", "left_shoulder",
    "right_shoulder", "left_elbow", "right_elbow", "left_wrist",
    "right_wrist", "left_pinky", "right_pinky", "left_index",
    "right_index", "left_thumb", "right_thumb", "left_hip",
    "right_hip", "left_knee", "right_knee", "left_ankle",
    "right_ankle", "left_heel", "right_heel", "left_foot_index",
    "right_foot_index",
]


def ensure_model(model_path):
    path = Path(model_path)
    if path.exists():
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        if digest != MODEL_SHA256:
            raise ValueError("Existing pose model has an unexpected SHA-256; refusing to use it.")
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = path.with_suffix(path.suffix + ".download")
    try:
        urllib.request.urlretrieve(MODEL_URL, temporary)
        digest = hashlib.sha256(temporary.read_bytes()).hexdigest()
        if digest != MODEL_SHA256:
            raise ValueError("Downloaded pose model failed SHA-256 verification.")
        temporary.replace(path)
    finally:
        if temporary.exists():
            temporary.unlink()
    return path


def landmarks_to_observation(frame_index, landmarks):
    keypoints = {}
    for index, landmark in enumerate(landmarks[:len(JOINT_NAMES)]):
        visibility = getattr(landmark, "visibility", None)
        presence = getattr(landmark, "presence", None)
        confidence_values = [float(v) for v in (visibility, presence) if v is not None]
        confidence = min(confidence_values) if confidence_values else 1.0
        x, y = float(landmark.x), float(landmark.y)
        if not (math.isfinite(x) and math.isfinite(y) and math.isfinite(confidence)):
            continue
        keypoints[JOINT_NAMES[index]] = {
            "x": min(1.0, max(0.0, x)),
            "y": min(1.0, max(0.0, y)),
            "confidence": min(1.0, max(0.0, confidence)),
        }
    return {"frame": int(frame_index), "keypoints": keypoints}


def analyze_video(video_path, output_path, model_path=None, sample_fps=5.0,
                  max_frames=300, num_poses=1):
    if sample_fps <= 0 or max_frames <= 0 or num_poses <= 0:
        raise ValueError("sample_fps, max_frames and num_poses must be positive")
    try:
        import cv2
        import mediapipe as mp
    except ImportError as exc:
        raise RuntimeError(
            "Install optional dependencies: pip install -r requirements-pose-qc.txt"
        ) from exc

    from pose_motion_qc import analyze_pose_sequence

    resolved_model = ensure_model(model_path or Path.home() / ".cache" / "nooktebin" / "pose_landmarker_lite.task")
    capture = cv2.VideoCapture(str(video_path))
    if not capture.isOpened():
        raise ValueError("Could not open input video.")
    source_fps = float(capture.get(cv2.CAP_PROP_FPS) or 0)
    if not math.isfinite(source_fps) or source_fps <= 0:
        capture.release()
        raise ValueError("Input video has invalid or unavailable FPS.")
    frame_count = int(capture.get(cv2.CAP_PROP_FRAME_COUNT) or 0)
    stride = max(1, int(round(source_fps / sample_fps)))
    sampled = []
    options = mp.tasks.vision.PoseLandmarkerOptions(
        base_options=mp.tasks.BaseOptions(model_asset_path=str(resolved_model)),
        running_mode=mp.tasks.vision.RunningMode.VIDEO,
        num_poses=num_poses,
        min_pose_detection_confidence=0.35,
        min_pose_presence_confidence=0.35,
        min_tracking_confidence=0.35,
    )
    try:
        with mp.tasks.vision.PoseLandmarker.create_from_options(options) as landmarker:
            frame_index = 0
            while len(sampled) < max_frames:
                ok, frame = capture.read()
                if not ok:
                    break
                if frame_index % stride == 0:
                    rgb = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    image = mp.Image(image_format=mp.ImageFormat.SRGB, data=rgb)
                    timestamp_ms = int(round(frame_index * 1000.0 / source_fps))
                    result = landmarker.detect_for_video(image, timestamp_ms)
                    if result.pose_landmarks:
                        # The first detected person is used for this single-track QC pass.
                        sampled.append(landmarks_to_observation(frame_index, result.pose_landmarks[0]))
                    else:
                        sampled.append({"frame": frame_index, "keypoints": {}})
                frame_index += 1
    finally:
        capture.release()

    report = analyze_pose_sequence(sampled)
    report.update({
        "source": "mediapipe_pose_landmarker_lite",
        "video": str(video_path),
        "source_fps": source_fps,
        "source_frame_count": frame_count,
        "sample_stride_frames": stride,
        "sampled_frames": len(sampled),
        "model_sha256": MODEL_SHA256,
        "human_review_required": True,
        "limitations": report.get("limitations", []) + [
            "The first detected person is analyzed; multi-character identity tracking is not performed.",
            "Pose estimation can be unreliable on stickers, highly stylized cartoons, occluded limbs, and unusual proportions.",
            "Sampling may miss brief movements between analyzed frames.",
            "This is technical pose-signal QC, not a judgment of acting, appeal, anatomy, or intended choreography.",
        ],
    })
    output = Path(output_path)
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    return report


def main():
    parser = argparse.ArgumentParser(description="Offline MediaPipe pose analysis for a video.")
    parser.add_argument("--video", required=True, help="Local input video path")
    parser.add_argument("--output", default="pose-motion-report.json")
    parser.add_argument("--model", default=None, help="Optional model file path; downloaded and verified if absent")
    parser.add_argument("--sample-fps", type=float, default=5.0)
    parser.add_argument("--max-frames", type=int, default=300)
    parser.add_argument("--num-poses", type=int, default=1)
    args = parser.parse_args()
    report = analyze_video(args.video, args.output, args.model, args.sample_fps, args.max_frames, args.num_poses)
    print(json.dumps({"status": report["status"], "frames_used": report["frames_used"],
                      "findings": len(report["findings"]), "output": args.output}, ensure_ascii=False))


if __name__ == "__main__":
    main()
