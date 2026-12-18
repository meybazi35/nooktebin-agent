# MediaPipe Pose Video Runner

Optional, free, local video-to-pose extraction using MediaPipe Pose Landmarker Lite.

## Install
`python -m pip install -r requirements-pose-qc.txt`

## Run
`python tools/run_pose_video_qc.py --video input.mp4 --output pose-report.json --sample-fps 5 --max-frames 300`

On first run the 5.78 MB Lite model is downloaded to the user's cache and SHA-256 verified. The model is not committed to the repository. No paid API or upload is used.

## Output
The runner samples frames, detects up to the configured number of people, and currently sends the first detected person's 33 normalized landmarks and confidence estimates into `tools/pose_motion_qc.py`. The resulting JSON includes movement metrics, findings, model checksum, sampling details, and limitations.

## Important limitations
- The current QC pass follows only the first detected person; it is not multi-character identity tracking.
- MediaPipe is designed for human pose estimation. It may fail on sticker characters, stylized cartoon proportions, extreme poses, or heavy occlusion. Do not treat missed cartoon landmarks as a character failure.
- Sampling at 5 FPS can miss short actions. Increase sample FPS for short/fast scenes while keeping compute limits in mind. The sampler uses source-frame timestamps so MediaPipe VIDEO mode receives strictly increasing timestamps.
- This is signal analysis, not a semantic animation-quality score. Human review is required.
- The model is an external dependency and must be re-downloaded in each fresh environment unless cached.
