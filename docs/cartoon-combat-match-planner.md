# Multi-character match planner

`tools/cartoon_combat_match_planner.py` extends the core cartoon combat planner to 1v1, 1v2, 2v2, 2v3 and 3v3 arrangements (up to six distinct archetypes total).

## Match structure
- Team entrances and identity poses.
- Alternating character flourishes.
- A readable group energy-wave moment.
- Comedic reaction and team recovery.
- Optional finale reveal.

The caller must explicitly supply the winning archetype to include a finisher. Without a winner, the plan ends without one. A finisher is a harmless signature visual effect; the finale brings every character back unharmed for a group pose.

The planner produces a timed storyboard-like JSON plan only. It does not render animation, decide who wins, or provide real-world fighting choreography.

## Validation
- Each team contains 1–3 distinct archetypes.
- No archetype can appear on both teams.
- Winner must be a declared participant.
- Runtime is limited to 12–120 seconds.
- Dedicated unit tests cover team composition, winner selection and safety-oriented finale behavior.
