---
name: independent-video-qa
description: Independently inspect rendered video artifacts, metadata, decoding, visual quality, audio and synchronization before handoff.
---

# Independent Video QA

## Procedure
1. Obtain the exact artifact and expected acceptance criteria; verify its checksum and provenance.
2. Probe the actual file with ffprobe: duration, dimensions, frame rate, codecs, pixel format and audio streams.
3. Fully decode the file; inspect errors and unexpected stream gaps.
4. Extract representative frames across the timeline and inspect the complete video when visual quality is in scope.
5. Compare scene changes, text, visual hierarchy, safe areas and continuity against the approved storyboard.
6. Listen to the actual mixed audio; check narration intelligibility, music/SFX balance and audio/video sync.
7. Compare actual runtime with target; flag drift, black frames, frozen sections, repeated shots and abrupt endings.
8. Produce an evidence report with PASS/FAIL/UNVERIFIED per criterion and exact artifact identity.

## Acceptance criteria
No claim of completion without actual artifact inspection. Metadata checks, frame review and listening review are separate evidence items.

## Failure behavior
Missing artifact or inaccessible audio/visual review means BLOCKED or UNVERIFIED, never PASS. Agent self-report is not independent evidence.
