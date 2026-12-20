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
