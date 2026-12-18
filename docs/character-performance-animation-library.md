# Character Performance & Animation Library

**Version:** 1.0  
**Purpose:** Shared character-performance knowledge for every visual project and agent.

This library complements, rather than replaces, the camera-language and action-motion libraries.

## 1. Body mechanics
- Walk cycles: contact, down, passing, up.
- Run cycles: contact, compression, flight, recovery.
- Jump: anticipation, takeoff, apex, descent, landing, settle.
- Sit/stand: weight shift, preparation, transition, balance recovery.
- Turns: eyes lead, then head, torso and hips follow, then settle.
- Prioritize foot contact, center of gravity, counterbalance, readable silhouettes and consistent proportions.

## 2. Facial expression and acting
Use brows, eyelids, gaze, cheeks, mouth, jaw and head tilt as coordinated channels.
- Joy: bright eyes, raised cheeks and a readable smile.
- Sadness: softened gaze, inner-brow tension and restrained mouth change.
- Surprise: raised brows, widened eyes and a short held pose.
- Curiosity: focused gaze and a slight head tilt.
- Confusion: asymmetric brows and a small gaze/head shift.
- Match intensity to the scene and preserve the approved face design.

## 3. Gesture and body acting
Gesture families include explaining, thinking, greeting, celebrating, hesitating, listening and pointing.
Coordinate hands, head, gaze and torso with the character's intention. Keep clear negative space around hands and avoid repetitive, unmotivated gestures.

## 4. Secondary motion
Hair, cloth, ears, tails, wings, capes and accessories follow primary body motion with delayed overlap.
- Secondary motion follows the main action; it does not lead without motivation.
- Preserve attachment points and silhouette.
- Use restrained amplitude and allow elements to settle.
- Avoid perpetual motion when the character is at rest.

## 5. Lip sync and dialogue acting
Broad viseme groups: closed (M/B/P), teeth-lip (F/V), wide-open vowels, rounded vowels and neutral/rest.
Synchronize meaningful mouth changes to syllable timing, coordinate jaw and mouth, and use readable broad shapes at small sizes. For Persian, natural syllable timing is more useful than over-animating every phoneme. Keep a natural resting mouth during silence.

## 6. Timing and spacing
Use anticipation, ease-in, ease-out, holds, overlap, follow-through and settle. Vary pose spacing according to speed, weight and emotion. Avoid uniform speed and instant pose swaps.

## 7. Character continuity
Preserve approved face, proportions, costume, colors, markings, accessories, eye direction and attachment points. The model sheet/reference is canonical; agents must not silently redesign characters.

## 8. Production quality checklist
- Does the pose read as a silhouette?
- Are contact, balance and weight believable for the chosen style?
- Does the face convey the intended emotion without identity drift?
- Do gaze, head, gesture and dialogue share one intention?
- Does secondary motion follow and settle?
- Is lip sync aligned to dialogue and silence?
- Are proportions, costume and attachment points stable?
- Are timing, spacing, holds and easing intentional?
- Is the result readable at the final size and frame rate?

## Agent integration
- Art director defines acting style and character motion identity.
- Storyboard annotates body action, emotion, gesture, dialogue and secondary motion per shot.
- Prompt builder turns annotations into production instructions.
- Model-assisted roles may add notes but cannot alter locked character designs, story beats or exact text.
- QC should assess continuity, facial acting, body mechanics, gesture, secondary motion and lip sync. Semantic vision QC remains opt-in when it can incur provider costs.
