# Sound Design & Audio Intelligence Library

**Version:** 1.0 · Shared production knowledge  
**Status:** deterministic reference + cue planner; not a trained audio model or audio generator.

## 1. Voice & voice acting
Direct performances through tone, pitch range, pace, energy, emotion, articulation, breath, pauses and emphasis. Dialogue intelligibility takes priority over theatrical delivery. Keep recurring character voices consistent.

Profiles include narration, child-friendly, serious warning, curious, comic and dramatic delivery.

## 2. Persian speech and pronunciation
- Normalize Persian ی/ک and punctuation without damaging meaning.
- Maintain a pronunciation lexicon for names, uncommon terms and ambiguous spellings.
- Test short samples before full narration.
- Listen specifically for consonant clarity, phrase boundaries, natural stress and ezafe.
- Keep caption spelling separate from pronunciation hints. Text normalization alone does not guarantee correct TTS pronunciation.
- Human listening review remains important for Persian output.

## 3. Sound effects
Families: movement, cartoon, fictional fantasy/magic, interface, transitions, environment and object foley.
Every effect needs a visual or narrative reason. Time accents to visible contact; avoid excessive stacking and startling peaks, especially in child-directed work.

## 4. Foley and ambience
Choose foley by material, scale, distance and visible contact. Ambience establishes location and time but should remain unobtrusive. Maintain acoustic perspective and consistent reverberation across cuts.

## 5. Music direction
Choose mood and structure to support the emotional arc: intro, build, theme, transition, accent and outro. Leave dynamic and frequency space for dialogue. Use original or properly licensed music; do not copy copyrighted melodies or imitate a named living artist.

## 6. Mixing and mastering
Priority: dialogue, important effects, ambience, then music. Check clipping, masking, phone-speaker intelligibility, mono compatibility, scene-to-scene loudness, fades and tails. A -1 dBTP ceiling is a useful conservative delivery check, not a substitute for listening. Choose loudness targets for the destination platform rather than imposing one value on every project.

## 7. Synchronization
Cue effects to visible action, align lip sync to syllables, use pre-lap and tails intentionally, and align musical changes to story beats.

## 8. Audio QC checklist
- Complete, intelligible and naturally paced words.
- Clear Persian consonants and names.
- No clipping, crackle, dropouts, unintended silence or abrupt endings.
- Dialogue not masked by music or effects.
- Effects align to picture and acoustic perspective.
- Music fits emotion and has valid rights.
- Consistent levels and space across scenes.
- Works on headphones and phone speakers.
- Export matches duration, channels, sample rate and format.

## 9. Project profiles
- **MeelliToon:** warm character voices, age-appropriate delivery, soft colorful cartoon effects. Default: no generated background music unless requested.
- **Noktebin:** clear Persian narration, restrained topic-appropriate music and precise motion-graphic accents.
- **Generic:** select voice, music and effects according to audience and story.

## 10. Agent and pipeline use
- Audio director selects voice, music, ambience and SFX strategy.
- Cue planner proposes timestamped cues from scenes and dialogue.
- TTS preparation applies Persian normalization and pronunciation notes.
- Mixer balances voice, music and effects.
- Audio QC evaluates the final render.
- Cue plans are suggestions; they require human review. The library itself does not generate audio.
