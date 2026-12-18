# Lip-Sync Timing QC

Phrase-level timing checker for speech onsets and externally annotated mouth-motion onsets.

The checker performs nearest one-to-one matching within a configurable tolerance and reports match rate, mean absolute timing error, signed offset, unmatched speech events, and extra mouth events.

It does not detect speech, analyze waveforms, identify phonemes/visemes, inspect video frames, or verify exact mouth shapes. Both timestamp lists must come from an external detector or human annotation. Treat the result as a timing signal, not semantic lip-sync approval.
