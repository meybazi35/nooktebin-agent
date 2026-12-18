# Knowledge Audit Event Store

The visual pipeline appends one compact event to a JSONL file after each run.
Events include timestamp, workflow run ID, commit SHA when available, project,
per-agent deterministic decisions, and stable finding IDs/statuses.

- Prompts, full model outputs, evidence text, credentials, and user content are excluded.
- Existing records are never overwritten.
- This is a workflow artifact, not a tamper-proof centralized database.
- Supply the JSONL file or its directory to the dashboard's --audits argument.
- Semantic compliance is not inferred; human review remains required.
