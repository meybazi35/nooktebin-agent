# Shared Production Discovery Room

The Discovery Room is a reusable pre-production capability for every project.
It is not a Noktebin-only or MeelliToon-only feature.

## Specialist seats

1. Hook specialist — proposes opening approaches.
2. Researcher — defines evidence needs and source plan.
3. Scriptwriter — identifies narrative requirements, but does not write the
   final script during discovery.
4. Main director — aligns purpose, audience, and story direction.
5. Art director — proposes visual language and art constraints.
6. Director of Photography — proposes framing, lenses, movement, and coverage.
7. Skeptical viewer — surfaces confusion, weak assumptions, and objections.
8. Session coordinator — consolidates, removes duplicates, preserves known
   user answers, and identifies missing decisions.

## Gate

Specialist contributions are proposals, not verified facts. The coordinator
builds one shared Discovery Brief. Missing required fields keep the brief in
`discovery_incomplete`. A complete brief remains locked until the user
explicitly approves it. Only then may a downstream script-writing stage begin.

## Implementation boundary

`core/discovery.py` currently supplies the data contract, deterministic
deduplication, missing-field detection, and approval gate. It does not yet
run eight independent language models, conduct research, or create a script.
Those capabilities will be connected later through the zero-cost provider
policy and offline/local adapters.
