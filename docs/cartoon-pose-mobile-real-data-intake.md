# Mobile-first real cartoon-pose data intake

This intake pack prepares real cartoon/sticker footage for the existing 15-landmark experiment. It does not train a model by itself.

## 1. Source clips

Use at least **three distinct source video files** of the same broad character domain/style:
- `clip_train.mp4`: training source(s)
- `clip_validation.mp4`: validation source(s)
- `clip_test.mp4`: held-out test source(s)

Keep the test video separate from all training and validation material. Do not cut one original video into three files and treat those cuts as independent sources. Different clips should contain meaningful pose variation, different screen positions/scales, and some partial occlusion if naturally present. Avoid rapid flashes or unreadable frames.

The current splitter requires at least three distinct `source_video` groups and at least one group in each split. The default preparation thresholds are 30 character instances per split and 5 training observations per landmark; the quality audit separately recommends at least 8 instances per character track and 65% landmark coverage. These are project guardrails, not universal scientific standards.

## 2. Frame sampling

For a first pilot, sample roughly 2 frames per second from each clip. Prefer frames that add a new pose or viewpoint rather than many near-identical consecutive frames. Keep the original video files unchanged.

Each annotation frame must include:
- `source_video`: exact source filename, unique across the three videos
- `frame_index`: zero-based frame number in the source video
- `image`: relative path to the extracted frame image
- `characters`: one entry per visible character

## 3. Annotation convention

Coordinates are normalized to the image: top-left is (0,0), bottom-right is (1,1). Bounding box is `[x,y,width,height]`. Mark the 15 landmarks in the template. Use visibility 1.0 for clearly visible, 0.5 for partly occluded/uncertain, and 0.0 only when the point cannot be located; never invent a hidden point. Keep left/right consistent from the character's own perspective. Reuse the same `character_id` for the same character within a source clip.

The JSON template is a format example only. Replace every sample coordinate and filename with annotations from the actual frames before running preparation.

## 4. File layout

```
real-cartoon-pose/
  clip_train.mp4
  clip_validation.mp4
  clip_test.mp4
  annotations/
    train.json
    validation.json
    test.json
  frames/
    clip_train/
    clip_validation/
    clip_test/
```

Per-video annotation batches can be merged by the existing batch runner. Each annotation batch must be paired with its matching image root.

## 5. Quality and leakage checks

Before any training:
1. Run the dataset structure audit.
2. Run the annotation quality audit and visually inspect warnings.
3. Confirm the split report assigns entire source videos, not individual frames.
4. Confirm the held-out test annotation file references only the designated test video.
5. Review left/right labels, identity consistency, bounding boxes, and all 15 points manually.

## 6. Training safety

Preparation-only is the default safe first step. Training requires an explicit `--confirm-training`, a local compatible checkpoint, a checkpoint contract, and a validated held-out test set. No automatic publishing or deployment is permitted by this workflow. A successful CI run is not evidence of model accuracy on real cartoons.

## 7. Expected first real-test result

The first real experiment should answer a narrow question: can the detector locate the 15 annotated landmarks on unseen frames from a separate source video? It is not a test of animation generation, artistic quality, character acting, or production readiness.
