"""Append-only JSONL event storage for knowledge audit telemetry."""
import json
import os
from datetime import datetime, timezone
from pathlib import Path

def append_audit_event(path, audit_report, project="generic", run_id=None):
    """Persist only compact audit metadata, never prompts or evidence text."""
    if not isinstance(audit_report, dict) or not isinstance(audit_report.get("reports"), list):
        raise ValueError("audit_report must contain a reports list")
    event = {
        "event_type": "knowledge_audit_run",
        "event_version": "1.0",
        "recorded_at": datetime.now(timezone.utc).isoformat(),
        "run_id": str(run_id or os.environ.get("GITHUB_RUN_ID") or "local"),
        "commit_sha": os.environ.get("GITHUB_SHA"),
        "project": str(project or "generic"),
        "decision": audit_report.get("decision", "unknown"),
        "reports": [{
            "agent": r.get("agent", "unknown"),
            "project": r.get("project", project),
            "decision": r.get("decision", "unknown"),
            "findings": [{
                "rule_id": f.get("rule_id", "unknown"),
                "status": f.get("status", "uncertain"),
                "severity": f.get("severity", "unknown"),
                "confidence": f.get("confidence", "unknown"),
            } for f in r.get("findings", []) if isinstance(f, dict)]
        } for r in audit_report["reports"] if isinstance(r, dict)],
        "semantic_review": "not_performed",
        "human_review_required": True,
    }
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")
    return event

def read_audit_events(path):
    target = Path(path)
    if not target.exists():
        return []
    events = []
    for line in target.read_text(encoding="utf-8").splitlines():
        if line.strip():
            event = json.loads(line)
            if event.get("event_type") == "knowledge_audit_run":
                events.append(event)
    return events


def record_agent_output(path, agent_output, project="generic", run_id=None):
    """Audit and persist one specialist output using the shared event schema."""
    if not isinstance(agent_output, dict):
        raise ValueError("agent_output must be an object")
    from knowledge_auditor import audit_agent_output
    report = audit_agent_output(agent_output, project=project)
    return append_audit_event(
        path,
        {"decision": report.get("decision", "unknown"), "reports": [report]},
        project=project,
        run_id=run_id,
    )

def record_quality_review(path, review, recorded_at=None):
    """Persist compact rubric scores; pending model reviews remain explicitly unapproved."""
    from agent_quality_evaluator import evaluate_review
    event = evaluate_review(review, recorded_at=recorded_at)
    event["event_version"] = "1.0"
    event["run_id"] = str(os.environ.get("GITHUB_RUN_ID") or review.get("run_id") or "local")
    event["commit_sha"] = os.environ.get("GITHUB_SHA")
    target = Path(path)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\\n")
    return event
