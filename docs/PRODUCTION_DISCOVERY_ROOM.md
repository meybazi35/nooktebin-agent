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


## Research evidence ledger

The researcher may attach structured `research_findings` to its contribution.
Each finding can carry a claim, source URL/title, publisher, publication date,
short excerpt, claim type, and researcher note. The coordinator retains these
records in the serialized Discovery Brief.

The ledger deliberately does not mark a claim as verified:
- a valid-looking HTTP(S) URL is marked `pending_human_review`;
- a missing or invalid source is marked `needs_source`;
- duplicate claim/source pairs are removed;
- claims from roles other than `researcher` are not accepted as research
  evidence.

This is metadata validation, not live source verification. The system does
not fetch the page, prove that the source supports the claim, or establish
that the source is authoritative. A human review step remains necessary
before research findings are used as established facts in a final script.
