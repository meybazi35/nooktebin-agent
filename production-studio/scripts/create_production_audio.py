"""Generate lightweight, scene-synchronised stereo music and effect beds.

Streaming in short chunks keeps memory bounded for vertical videos up to 180s.
The generated bed is an original synthetic placeholder, not a licensed music track.
"""
import json
import math
import random
import wave
from pathlib import Path

PROPS = Path("production-props.json")
OUT = Path("public/audio")
SAMPLE_RATE = 22050
CHUNK_SECONDS = 1.0

# Gentle consonant-safe ambient harmony; low level by design.
CHORDS = [
    (110.00, 130.81, 164.81),
    (98.00, 123.47, 146.83),
    (130.81, 155.56, 196.00),
    (110.00, 138.59, 164.81),
]


def _write_chunk(writer, samples):
    payload = bytearray()
    for left, right in samples:
        payload.extend(int(max(-1.0, min(1.0, left)) * 32767).to_bytes(2, "little", signed=True))
        payload.extend(int(max(-1.0, min(1.0, right)) * 32767).to_bytes(2, "little", signed=True))
    writer.writeframesraw(payload)


def _music_sample(t, duration):
    chord = CHORDS[int(t // 6) % len(CHORDS)]
    fade_in = min(1.0, t / 1.5)
    fade_out = min(1.0, max(0.0, (duration - t) / 2.0))
    envelope = fade_in * fade_out
    # Slow, subtle harmonic movement with no sharp transients.
    value = 0.0
    for index, frequency in enumerate(chord):
        value += math.sin(2 * math.pi * frequency * t + index * 0.31) * (0.010 / (index + 1))
        value += math.sin(2 * math.pi * (frequency * 2.0) * t + index * 0.17) * (0.0025 / (index + 1))
    return value * envelope


def _effect_sample(t, scene_events, rng):
    value = 0.0
    for event_time, cue in scene_events:
        dt = t - event_time
        if not 0 <= dt < 0.7:
            continue
        envelope = math.exp(-dt * 6.5)
        if "warning" in cue or "pulse" in cue:
            tone = math.sin(2 * math.pi * (420 + 100 * math.sin(dt * 8)) * dt)
            value += tone * 0.035 * envelope
        elif "data" in cue or "tick" in cue:
            tone = math.sin(2 * math.pi * 980 * dt)
            value += tone * 0.025 * envelope
        elif "paper" in cue or "whoosh" in cue or "wipe" in cue:
            noise = rng.uniform(-1.0, 1.0)
            value += noise * 0.018 * envelope
        else:
            tone = math.sin(2 * math.pi * (620 - 250 * dt) * dt)
            value += tone * 0.022 * envelope
    return value


def main():
    props = json.loads(PROPS.read_text(encoding="utf-8"))
    duration = float(props["durationSeconds"])
    total_frames = int(SAMPLE_RATE * duration)
    scenes = props.get("scenes", [])
    events = [
        (float(scene["start"]), str(scene.get("direction", {}).get("soundCue", "soft_transition")))
        for scene in scenes[1:]
        if isinstance(scene, dict) and "start" in scene
    ]
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(17)
    music_path = OUT / "background-music.wav"
    sfx_path = OUT / "scene-sfx.wav"

    with wave.open(str(music_path), "wb") as music, wave.open(str(sfx_path), "wb") as sfx:
        for writer in (music, sfx):
            writer.setnchannels(2)
            writer.setsampwidth(2)
            writer.setframerate(SAMPLE_RATE)

        chunk_frames = int(SAMPLE_RATE * CHUNK_SECONDS)
        for start in range(0, total_frames, chunk_frames):
            end = min(total_frames, start + chunk_frames)
            music_chunk = []
            sfx_chunk = []
            for frame in range(start, end):
                t = frame / SAMPLE_RATE
                bed = _music_sample(t, duration)
                effect = _effect_sample(t, events, rng)
                music_chunk.append((bed, bed * 0.97))
                sfx_chunk.append((effect, effect * 0.92))
            _write_chunk(music, music_chunk)
            _write_chunk(sfx, sfx_chunk)

    print(f"Generated bounded-memory audio beds for {duration:.1f}s ({len(events)} scene cues).")


if __name__ == "__main__":
    main()
