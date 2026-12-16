# Verification Before Completion

Evidence before claims. Before reporting any task complete:
1. Define the exact observable claim and evidence needed.
2. Run fresh relevant checks on the current commit and inputs.
3. Read full output, exit codes, warnings, failures, and skipped steps.
4. Inspect the actual artifact for deliverable claims.
5. Compare evidence against every user requirement.
6. Report only what evidence proves; label the rest unverified.

Tests require fresh test output; build claims require a successful build; video duration requires probing the actual MP4; valid media requires decoding and stream checks; audio quality requires listening; visual scene claims require frame/video inspection.
If evidence is inaccessible, say so. Never merge, publish, or spend without approval.
Use precise states: VERIFIED, FAILED, RUNNING, BLOCKED, UNVERIFIED.
