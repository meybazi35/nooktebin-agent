# Merge per-video cartoon pose annotation exports

The browser annotator labels one source-video batch at a time. Export each batch separately, keeping its extracted frame images together.

```bash
python tools/merge_cartoon_pose_annotations.py \
  --inputs episode-a.json episode-b.json episode-c.json \
  --images-roots frames/episode-a frames/episode-b frames/episode-c \
  --output merged-cartoon-pose-annotations.json \
  --images-output merged-pose-frames
```

The merger copies image files into a consolidated directory and rewrites image paths to collision-safe names, so repeated filenames such as `frame-0000000.jpg` across videos cannot overwrite one another. It rejects duplicate source-video/frame-index pairs and missing images.

Then prepare the dataset:

```bash
python tools/prepare_cartoon_pose_dataset.py \
  --input merged-cartoon-pose-annotations.json \
  --images-root merged-pose-frames \
  --output-dir prepared-cartoon-pose-dataset
```

The merge is local-only; no images are uploaded.
