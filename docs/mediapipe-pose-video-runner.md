# MediaPipe Pose Video Runner

Optional, free, local video-to-pose extraction using MediaPipe Pose Landmarker Lite.

## Install
`python -m pip install -r requirements-pose-qc.txt`

## Run
`python tools/run_pose_video_qc.py --video input.mp4 --output pose-report.json --sample-fps 5 --max-frames 300 --overlay-video pose-overlay.mp4`

On first run the 5.78 MB Lite model is downloaded to the user's cache and SHA-256 verified. The model is not committed to the repository. No paid API or upload is used.

## Output
The runner samples frames, detects up to the configured number of people, and sends the first detected person's 33 normalized landmarks and confidence estimates into `tools/pose_motion_qc.py`. The JSON report also includes geometric animation review signals from `tools/animation_intelligence.py`. When `--overlay-video` is provided, it writes an MP4 with the detected skeleton drawn on every frame; this performs inference on every frame and therefore takes longer than sampled QC alone.

## Important limitations
- The current QC pass follows only the first detected person; it is not multi-character identity tracking.
- MediaPipe is designed for human pose estimation. It may fail on sticker characters, stylized cartoon proportions, extreme poses, or heavy occlusion. Do not treat missed cartoon landmarks as a character failure.
- Sampling at 5 FPS can miss short actions. Increase sample FPS for short/fast scenes while keeping compute limits in mind. The sampler uses source-frame timestamps so MediaPipe VIDEO mode receives strictly increasing timestamps.
- Anticipation, follow-through, settle, curved-path and abrupt-peak outputs are geometric review prompts only. They do not prove artistic intent or quality.
- True 3D weight transfer, center of mass, contact forces, acting, and untracked secondary motion are not measured.
- This is signal analysis, not a semantic animation-quality score. Human review is required.
- The model is an external dependency and must be re-downloaded in each fresh environment unless cached.
