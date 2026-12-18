# Animation Intelligence: 2D Motion Review Signals

This module adds deterministic geometric review prompts to MediaPipe-derived pose tracks. It does not claim to understand animation intent or grade artistic quality.

## Signals
- **Possible anticipation:** the first tracked movement points against the overall displacement. Review whether this is an intentional preparation pose or tracking noise.
- **Possible follow-through / settle:** motion continues after the peak and decelerates toward the end. Review overlap and final hold.
- **Curved-path signal:** traveled path is materially longer than direct start-to-end displacement. Review whether the arc is intentional and readable.
- **Abrupt peak:** a sharp speed peak appears relative to the median. Review timing and spacing.

## Not measured
True 3D weight transfer, center of mass, contact forces, character intent, facial acting, or untracked secondary motion are not inferred. A 2D landmark sequence cannot reliably prove these properties.

## Recommended review order
1. Inspect the overlay video for landmark drift and missed joints.
2. Check each signal against the actual animation and camera movement.
3. Review anticipation, action, follow-through, and settle as a complete phrase.
4. For landings, inspect the torso/hip path and foot contact manually; this runner does not calculate true weight transfer.
5. Reject signals caused by camera moves, occlusion, or tracking jitter rather than altering the animation automatically.

All reports remain review-only and require human approval.
