# Mobile-first cartoon pose annotation workflow

Open `tools/cartoon_pose_annotator.html` in a modern Android browser.

1. Extract frames from one source video with `tools/extract_cartoon_pose_frames.py`.
2. Select all extracted images in the Frames picker and enter the source video filename.
3. Set a stable character ID. Draw the bounding box with a finger; select each landmark and tap its position.
4. Use **Next missing point** to move to a frame where the selected landmark has not yet been labelled.
5. Use **Save progress** regularly. The JSON backup contains annotations and frame filenames, not the image bytes.
6. If the browser is closed, reselect the same frame images, then load the saved progress JSON.
7. Export the final annotation JSON. Keep it with the original frame images.
8. For multiple videos, annotate/export each source video separately, then use `tools/merge_cartoon_pose_annotations.py` to consolidate the batches without filename collisions.

The canvas uses touch pointer events and prevents the page from scrolling while a point or box is being marked. Undo applies to both boxes and landmarks. All processing is local in the browser; there is no upload or remote service.

The annotation set remains a human-labelled dataset. Review left/right orientation from the character's own perspective, and verify all boxes and landmarks in the visual review studio before preparing a training split.
