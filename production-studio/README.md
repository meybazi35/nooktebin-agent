# Noktebin token-free production bundle

This directory contains a self-contained Remotion/Three.js renderer for the
manual Noktebin video workflow. The matching Farid Edge-TTS script is bundled
in `production-voice/`.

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
- The script agent now supplies a complete cautious voiceover draft, but
  topic-specific facts and source claims still require human verification.
- The current renderer is an initial motion-graphics composition, not a
  finished library of bespoke illustrations. Review the MP4 before publishing.
- Publication is never automatic; the workflow only uploads a review artifact.
