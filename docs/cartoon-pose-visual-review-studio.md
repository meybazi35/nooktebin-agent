# Cartoon Pose Visual Review Studio

Open `tools/cartoon_pose_review_studio.html` in a modern browser on the device. Select the annotation JSON and the matching extracted frame images, then load the review. The studio draws character boxes and the 15 canonical landmarks over each frame.

Features:
- Frame-by-frame navigation and character filtering.
- Missing-image, missing-landmark, invalid-box and outside-box review findings.
- Downloadable JSON checklist report.
- Local browser processing only; images and annotations are not uploaded.

This is a human review aid, not an automated semantic visual-quality model. The report cannot determine correct left/right labels, identity consistency, or whether a landmark is artistically correct.
