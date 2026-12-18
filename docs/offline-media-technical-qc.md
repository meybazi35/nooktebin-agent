# Offline Media Technical QC

This module adds a no-API, no-paid-provider technical pass over local audio/video files. It requires `ffprobe` and `ffmpeg` to be installed on the machine or runner.

## Run

```bash
python tools/run_media_technical_qc.py path/to/draft.mp4 --out media-technical-qc.json
python tools/run_media_technical_qc.py path/to/voice.wav --out voice-technical-qc.json
```

For video it reports stream codec, duration, dimensions, frame rate, pixel format, and candidate black/frozen segments. For audio it reports codec, sample rate, channel layout, peak and RMS level where ffmpeg exposes them.

## What this can catch

- Missing audio/video streams.
- Unexpected or low frame rate.
- Missing dimensions or duration metadata.
- Potential black segments and long frozen frames.
- Potentially clipped peaks, very low RMS levels, and long silence segments.
- Basic format/stream metadata issues.

## What this cannot determine

- Whether Persian consonants are pronounced clearly.
- Whether narration is intelligible, natural, emotionally appropriate, or synchronized to lip movement.
- Whether music masks speech or the mix sounds good to a listener.
- Whether character animation is fluid, expressive, or physically convincing.
- Whether a shot, camera move, or scene makes narrative sense.

Black frames and freeze segments may be intentional creative choices. They are reported as candidates, not automatic failures. Peak/RMS are signal measurements, not loudness normalization or quality grades.

## Separation from semantic quality

Technical measurements are deliberately not converted into 1–5 semantic quality scores. They remain a separate QC report, so a technically valid MP4 cannot be mistaken for a good story or animation.
