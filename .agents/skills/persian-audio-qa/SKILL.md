---
name: persian-audio-qa
description: Review Persian narration, pronunciation, intelligibility, pacing, voice quality, music and sound effects.
---

# Persian Audio QA

## Procedure
1. Obtain the final Persian script and target runtime before generating speech.
2. Estimate and measure speech duration; fit the script to the available runtime with natural pauses.
3. Inspect pronunciation of Persian consonants, word boundaries, ezafe, names, numbers and loanwords.
4. Listen to the complete rendered narration; waveform or metadata alone cannot prove intelligibility or naturalness.
5. Check clipping, noise, harshness, excessive bass/treble, pumping, abrupt edits and loudness consistency.
6. Mix speech as the priority; duck music under narration and place SFX only where they reinforce a visual event.
7. Verify the final mixed audio against picture timing and inspect the opening/ending for cut-offs.
8. Report measured duration, loudness metrics when available, listening findings and unresolved words.

## Acceptance criteria
Narration fits the approved timeline, is intelligible and naturally paced, no critical word is mispronounced, music does not mask speech, and sync is checked against the actual video.

## Failure behavior
If listening review is unavailable, label audio quality UNVERIFIED. Never claim pronunciation quality from TTS success status alone.
