# Systematic Debugging

Use for defects, failed tests, broken renders, audio/video mismatches, and unexpected outputs.

1. Record expected and observed behavior separately.
2. Capture complete errors, run ID, commit SHA, environment, inputs, and relevant logs. Never reveal secrets.
3. Reproduce before editing; compare with the nearest known-good case.
4. State one falsifiable root-cause hypothesis and a plausible alternative. Run the smallest probe that distinguishes them.
5. Make one minimal fix and add a regression test.
6. Re-run reproduction, regression, and relevant suite; inspect the actual artifact.
7. Stop after three unsuccessful root-cause attempts and request an architecture review.
8. Stop before paid services, new credentials, destructive operations, publishing, or merging without approval.

For media, probe actual duration, dimensions, frame rate, decodability, audio presence, representative frames, and synchronization where possible. Never infer success from configured values.
Report expected/observed, evidence, tested cause, fix, tests, artifact checks, and unknowns.
