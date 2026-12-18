# Cartoon Sticker Motion Tracker

An optional experimental baseline for flat 2D sticker characters. It is separate from, and does not replace, the MediaPipe human-pose runner.

## Method
- HSV color masks for high-saturation red, cyan, and purple character families (customization is possible in the module).
- Connected-component grouping to combine nearby colored pieces into a character candidate.
- Shot-boundary detection using HSV histograms; track IDs are scoped to detected shots.
- Velocity-predicted nearest-center association with size-change penalties and short-gap tolerance.
- Normalized center and bounding-box tracks, component counts, and geometric path metrics.
- Optional MP4 overlay with colored boxes, center markers, and component-derived anchors.

## Run
```bash
pip install opencv-python-headless numpy
python tools/run_cartoon_sticker_motion.py \
  --video input.mp4 \
  --output sticker-motion-report.json \
  --overlay-video sticker-motion-overlay.mp4 \
  --sample-fps 5
```

Detection runs at half resolution and updates at the requested sample rate. The overlay holds the latest detection between sample frames to preserve the original frame rate.

## Interpretation limits
This is color-assisted localization, not a trained cartoon detector. It can fail when character colors overlap, props/effects share a character's color, the background is similarly saturated, or characters cross. Track IDs are heuristic. Component anchors are image-region centers, not anatomical joints. The output cannot prove anticipation, weight transfer, contact, acting quality, or intent. Inspect the overlay and source video before using the report as a quality verdict.

Use MediaPipe for human-like bodies; use this tracker only as an experimental aid for simple, color-separated sticker characters. More general cartoon styles will need a learned detector or manually annotated landmarks.
