# Gemini motion-graphics reference for Noktebin test 3

This is a design/engineering reference distilled from the user-supplied standalone Gemini HTML motion graphic. It is not a new script and must not alter the approved narration or timing.

## Fixed creative brief
- Duration: exactly 12 seconds; vertical 9:16; render 1080x1920 at 30 fps.
- Persian RTL; preserve these exact narration/caption beats:
  - 0–3s: «هرچی وایرال شد، حتماً درسته؟»
  - 3–7s: «قبل از باورش، مکث کن و بررسی کن.»
  - 7–10s: «نکته‌بین؛ جایی برای نگاه دقیق‌تر.»
  - 10–12s: «نکته‌بین رو دنبال کن.»
- Do not invent a fact-check result or show a green verified tick: the visual only communicates that the claim is being examined.
- Keep existing Farid narration and audio tracks. No script rewrite, no additional spoken words.

## Visual language to borrow
- Persian font: Vazirmatn (local font file if available), with sensible sans-serif fallback.
- Palette: deep navy #0b1120 / #131d33, cyan #38bdf8, emerald #10b981, amber #f59e0b, alert red #ef4444, off-white #f8fafc.
- Soft radial background, faint technical grid, restrained cyan/emerald glow orbs.
- Rounded dark glass-like cards, subtle borders, controlled shadows, crisp high-contrast Persian text.
- Scene 1: a believable smartphone frame with a moving feed of sensational but clearly generic claims, small restrained viral badges. Make the motion continuous and keep the phone as the visual focus.
- Scene 2: visibly pause the feed; dim it; bring forward one readable claim card labelled «ادعای نیازمند بررسی» or similar; animate a cyan magnifying glass/scanner over the claim. Do not mark the claim true or false.
- Scene 3: visually organize scattered information cards into a clean 2x2 grid, then transition into a distinctive Noktebin brand mark and wordmark. The cards must visibly converge rather than simply disappear.
- Scene 4: clean branded end card with readable «نکته‌بین» and a strong follow CTA «دنبال کنید» / approved narration text. Avoid a mouse cursor; use a tasteful touch/ripple cue if useful.

## Motion and quality constraints
- Motion should feel polished and intentional: eased entrances, short stagger, subtle parallax, no random floating 3D objects.
- Use scene-specific composition and controlled pacing; avoid repeating the same layout for every scene.
- Keep all important text inside safe margins for 9:16 mobile viewing; prevent captions from colliding with the phone, magnifier, or CTA.
- RTL alignment and punctuation must be correct.
- Avoid emoji clutter, fake metrics presented as factual, progress bars/counters in the recorded frame, and excessive empty space.
- Seeking/rendering any frame must be deterministic: derive visuals from Remotion frame/time, not timers or mutable DOM state.
- Maintain accessibility/readability; ensure all text has adequate contrast.
- Preserve the existing Remotion component contract and audio layers unless a change is required for compilation.

Gemini is invited to act as a senior motion-graphics engineer: inspect the current Remotion renderer and return a minimal, robust code patch implementing the strongest feasible version of this design. Preserve the approved script and all timing constraints.