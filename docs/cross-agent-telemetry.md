# Cross-Agent Telemetry

The shared `record_agent_output` helper applies the deterministic knowledge auditor
to one specialist output and writes the compact result through the append-only JSONL
event store.

The audio director exposes an opt-in `run_with_telemetry(data, event_log_path, run_id=None)`
entry point. Existing `run(data)` remains side-effect-free and backward-compatible.

The event contains agent/project identifiers, decision, stable rule IDs and statuses,
timestamps, and run metadata. It excludes cue sheets, prompts, source dialogue, evidence
text, and complete agent payloads. Semantic compliance is never inferred.

Example:
```python
from audio_director import run_with_telemetry
result = run_with_telemetry({"project": "Noktebin", "scenes": []},
                            "artifacts/knowledge-audit-events.jsonl")
```

The same helper can be reused by future specialist runners without creating a separate
telemetry format for each agent.
