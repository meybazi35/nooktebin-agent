# Offline mobile browser frame extraction

Open `tools/cartoon_pose_browser_frame_extractor.html` in a modern browser on Android (download the HTML file from GitHub first, then open it locally).

1. Choose a source video from the phone.
2. Set the sampling interval (0.5 seconds = 2 frames per second).
3. Set the source video's actual FPS so exported frame indices match the source timeline. If unknown, check the video details in the phone gallery; do not assume the default 30.
4. Set a sensible cap (start with 60–120 frames on a phone).
5. Extract and download the ZIP. It contains `frames/*.jpg` and `frame-manifest.json`.
6. Open `tools/cartoon_pose_annotator.html` and choose the ZIP in **ورودی مستقیم ZIP استخراج‌گر**. The studio reads `frame-manifest.json` and loads the JPGs automatically; no manual ZIP extraction or multi-select is needed. The source video name is filled from the manifest. Alternatively, use the manual image picker.
7. Label the frames, save progress regularly, and export the annotation JSON.

## Privacy and limitations

- Video decoding, frame capture, and ZIP creation happen locally in the browser. The page has no network calls and does not upload the selected video.
- The tool samples at fixed time intervals; it does not yet detect scene changes or remove near-duplicate frames.
- Frame index is estimated as time × the FPS value entered by the user. An incorrect FPS produces incorrect source frame indices, so verify it.
- Large or long videos can use substantial phone memory. Begin with a short clip and a low frame cap.
- The annotation studio accepts the extractor's uncompressed STORE ZIP output and its manifest. Other ZIP compression methods are not supported.
- This is a frame intake helper, not a pose detector. All 15 landmarks remain manually annotated and human-reviewed.

## Existing Python alternative

For desktop/Linux environments, `tools/extract_cartoon_pose_frames.py` remains available and supports perceptual deduplication and scene-cut retention.
