# Cartoon Combat Animation Engine

## Purpose
A reusable, project-independent planner for multi-character, game-inspired cartoon action. It borrows the broad *presentation language* of versus games—distinct character identities, readable action beats, dramatic camera coverage, signature visual effects and a closing finisher reveal—without copying Mortal Kombat characters, assets, names, signature moves, dialogue, or fatality sequences.

## Safety and originality boundary
- All action is fictional, non-graphic, reversible and suitable for stylized animation.
- No blood, gore, injury detail, fatality, execution, realistic fighting instruction, or real-weapon choreography.
- A “finisher” means a character-specific visual reveal or harmless comedy reset (light, crystals, smoke, confetti, silhouette); the opponent returns unharmed.
- Use original character designs, silhouettes, names, palettes, effects and timing.

## Character archetypes
| Archetype | Motion personality | Signature finish |
|---|---|---|
| Fire | Bold, energetic, broad readable arcs | Phoenix light reveal |
| Ice | Calm, precise, smooth gliding poses | Crystal confetti release |
| Shadow | Quick, elusive, playful silhouette changes | Vanish-and-reappear gag |
| Lightning | Springy, rhythmic, snappy pose accents | Glowing silhouette reset |

## Scene grammar
1. Entrance and identity pose.
2. Establish screen direction, spacing and opponent awareness.
3. Alternate feint / evade / flourish / energy-wave beats.
4. Give each character a readable reaction and recovery.
5. Reveal a signature finisher as a harmless visual transformation.
6. End on a victory pose or playful reset.

## Per-beat metadata
Every timeline beat carries an index, start time, duration, camera shot and animation note. Finisher beats expose character-specific effect options. The planner evenly distributes beats; a downstream animator may refine timing and keyframes.

## Shared animation knowledge
- Silhouette readability and clear pose-to-pose intent.
- Anticipation before large stylized motion; follow-through after it.
- Curved paths and controlled speed changes rather than mechanical motion.
- Opponent reaction is synchronized but not physically instructional.
- Maintain screen direction, character scale, costume, palette and spatial continuity.
- Camera changes must clarify action, not obscure it.
- Audio cues: stylized whooshes, chimes, pops, energy textures and short musical accents; synchronize to visible beats.

## Implementation
`tools/cartoon_combat_engine.py` is a deterministic scene-plan generator. It validates character keys, beat allowlists, camera vocabulary and duration. It does **not** render images or video, generate audio, simulate real combat, or claim semantic animation QC. Actual rendering and visual review remain separate stages.

## Next integration points
- Load the shared visual style profile for the selected downstream project.
- Feed timeline and character bible to storyboard and prompt-builder agents.
- Reuse character-continuity, pose/motion and audio QC reports.
- Require human review before accepting a new character, finisher or style variant.
