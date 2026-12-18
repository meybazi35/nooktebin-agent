"""Timestamp-based lip-sync QC for externally annotated speech and mouth events."""
import math


def analyze_lipsync_timing(speech_onsets, mouth_motion_onsets, tolerance_seconds=0.12):
    """Compare phrase speech onsets with annotated mouth-motion onsets."""
    if tolerance_seconds < 0:
        raise ValueError("tolerance_seconds must be non-negative")
    def clean(values, name):
        result = []
        for value in values:
            number = float(value)
            if not math.isfinite(number) or number < 0:
                raise ValueError(name + " must contain finite non-negative timestamps")
            result.append(number)
        return sorted(result)
    speech = clean(speech_onsets, "speech_onsets")
    mouth = clean(mouth_motion_onsets, "mouth_motion_onsets")
    if not speech:
        return {"status": "insufficient_annotations", "measurements": {},
                "findings": [{"code": "no_speech_onsets", "severity": "uncertain"}],
                "limitations": ["Speech onset annotations are required."]}
    used = set()
    offsets = []
    unmatched = []
    for onset in speech:
        candidates = [(abs(event - onset), index, event) for index, event in enumerate(mouth) if index not in used]
        if not candidates:
            unmatched.append(onset)
            continue
        error, index, event = min(candidates)
        if error > tolerance_seconds:
            unmatched.append(onset)
            continue
        used.add(index)
        offsets.append(event - onset)
    extras = [event for index, event in enumerate(mouth) if index not in used]
    findings = []
    if unmatched:
        findings.append({"code": "speech_onsets_without_matching_mouth_event", "severity": "review",
                         "count": len(unmatched)})
    if extras:
        findings.append({"code": "unmatched_mouth_motion_events", "severity": "review",
                         "count": len(extras)})
    mean_abs = sum(abs(x) for x in offsets) / len(offsets) if offsets else None
    return {
        "status": "review" if findings else "metrics_within_thresholds",
        "measurements": {
            "speech_onsets": len(speech), "mouth_motion_onsets": len(mouth),
            "matched_events": len(offsets), "match_rate_percent": round(len(offsets) / len(speech) * 100, 1),
            "mean_absolute_onset_error_seconds": round(mean_abs, 4) if mean_abs is not None else None,
            "max_absolute_onset_error_seconds": round(max((abs(x) for x in offsets), default=0), 4) if offsets else None,
            "mean_signed_offset_seconds": round(sum(offsets) / len(offsets), 4) if offsets else None,
        },
        "findings": findings,
        "tolerance_seconds": tolerance_seconds,
        "limitations": [
            "Speech and mouth-motion timestamps must be supplied by an external detector or human annotation.",
            "This does not analyze audio waveforms, phonemes, visemes, or video pixels.",
            "A phrase-level onset check cannot verify detailed phoneme-to-mouth-shape alignment.",
            "Human review remains required, especially for expressive or stylized animation.",
        ],
    }
