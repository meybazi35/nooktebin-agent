# Noktebin token-free production bundle

This directory contains a self-contained Remotion/Three.js renderer for the
manual Noktebin video workflow. The matching Farid Edge-TTS script is bundled
in `production-voice/`.

## OpenMotion-inspired production direction

The six-agent workflow now hands each scene an actionable direction record:
intent, visual brief, main action event, camera move, depth treatment,
transition, scene sound cue, voice priority and a validation note. This adapts
the useful OpenMotion Director ideas (Action Script, Motion Craft and Sound
Narrative) to the existing Remotion renderer rather than replacing it with a
different engine.

The render props also carry a sound-mix brief and a human QC checklist.
Narration remains the foreground track; music and effects must not mask Persian
speech, especially consonants. The workflow never approves or publishes a video
automatically.

## Run locally

From the repository root:

1. Run the six-agent pipeline to create `output.json`.
2. Run `python tools/build_production.py output.json production-props.json`.
3. Put the generated narration MP3 at `production-studio/public/audio/farid-narration.mp3`.
4. Run `python production-studio/scripts/create_production_audio.py` from
   `production-studio/` after copying `production-props.json` there.
5. Run `npm install && npm run typecheck` and then the Remotion render command
   shown in `.github/workflows/noktebin-full-production.yml`.

The GitHub Actions workflow checks out only this repository. It does not access
the private Studio repository or the separate voice repository, so no
cross-repository token or personal access token is required.

## Important limits

- No paid LLM or search API is configured. The six agents run their local
  deterministic logic unless optional integrations are separately enabled.
- The script agent supplies a cautious Persian voiceover draft, but
  topic-specific facts and source claims still require human verification.
- Scene direction metadata is generated, but the current renderer still needs
  further work to translate every camera/transition cue into unique visual
  behavior; it remains an initial motion-graphics composition, not a bespoke
  illustration library.
- Review the complete MP4 before publishing. Publication is never automatic.
