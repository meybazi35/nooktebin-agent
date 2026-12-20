# Scene-to-media handoff

The scene-media planner accepts a JSON array with one object per scene:

```json
[
  {
    "scene_id": "01-opening",
    "query": "industrial water heater exterior",
    "visual_purpose": "Establish the subject",
    "must_verify": "Do not imply this is a specific model unless verified"
  }
]
```

Each scene becomes a separate bounded search task. The query is preserved;
the planner does not invent facts or silently turn illustrative imagery into
evidence. The media intake layer stores downloaded files under a scene-specific
directory and records provenance in a manifest.

Limits: up to 20 scenes per run, query length up to 300 characters, and a
maximum of 5 Commons results per scene by default. A human must review source
pages, license conditions, relevance, and whether an image is genuinely
evidence for the intended claim.


## Discovery Room integration

The Discovery Brief now carries structured `scene_media_requirements` supplied
by specialist contributions (normally art direction / cinematography). Each
entry must include an explicit `scene_id` and `query`; the system does not
invent missing search phrases.

Media planning from a Discovery Brief is approval-gated:
- the brief must be `discovery_complete`;
- `user_approved` must be exactly true;
- at least one explicit scene media requirement must exist.

A serialized approved brief can be passed to the intake CLI:

```bash
python tools/media_intake.py --approved-discovery approved-brief.json --limit 5
```

The raw `--scene-plan` option remains available for standalone media-intake
testing and manual workflows. It is not a substitute for the Discovery Room
approval gate in an integrated production flow.
