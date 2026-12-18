"""Human-governed correction loop for versioned agent knowledge.

This module prepares proposals and regression-test specifications. It never writes
knowledge files or merges changes; a maintainer must review the generated proposal.
"""
from copy import deepcopy
from datetime import datetime, timezone
import re

LOOP_VERSION = "1.0"
ALLOWED_SEVERITIES = {"critical", "high", "medium", "low"}


def _now():
    return datetime.now(timezone.utc).isoformat()


def _required_text(value, field):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("%s must be a non-empty string" % field)
    return value.strip()


def propose_correction(audit_report, rule_id, proposed_change, rationale,
                       source_reference=None):
    """Open a candidate only when the auditor actually recorded this failed rule."""
    if not isinstance(audit_report, dict):
        raise ValueError("audit_report must be an object")
    rule_id = _required_text(rule_id, "rule_id")
    proposed_change = _required_text(proposed_change, "proposed_change")
    rationale = _required_text(rationale, "rationale")
    findings = audit_report.get("findings", [])
    matching = [item for item in findings
                if isinstance(item, dict) and item.get("rule_id") == rule_id]
    if not matching:
        raise ValueError("The requested rule is not present in this audit report")
    if not any(item.get("status") == "fail" for item in matching):
        raise ValueError("Only failed audit rules may open a correction candidate")
    finding = matching[0]
    return {
        "candidate_id": "%s:%s:%s" % (
            audit_report.get("agent", "unknown"), rule_id, _now()),
        "loop_version": LOOP_VERSION,
        "status": "awaiting_human_review",
        "agent": audit_report.get("agent", "unknown"),
        "project": audit_report.get("project", "generic"),
        "rule_id": rule_id,
        "severity": finding.get("severity", "medium"),
        "observed_evidence": deepcopy(finding.get("evidence")),
        "observed_problem": finding.get("message", "Audit rule failed"),
        "proposed_change": proposed_change,
        "rationale": rationale,
        "source_reference": source_reference,
        "created_at": _now(),
        "review": None,
        "knowledge_mutation": "not_performed",
    }


def _bump_patch(version):
    if not isinstance(version, str) or not re.fullmatch(r"\d+\.\d+\.\d+", version):
        raise ValueError("current_version must use semantic version format MAJOR.MINOR.PATCH")
    major, minor, patch = (int(part) for part in version.split("."))
    return "%d.%d.%d" % (major, minor, patch + 1)


def review_correction(candidate, current_version, reviewer, approved,
                      regression_test_description):
    """Record a human decision and prepare a versioned change proposal."""
    if not isinstance(candidate, dict) or candidate.get("status") != "awaiting_human_review":
        raise ValueError("Candidate is invalid or has already been reviewed")
    reviewer = _required_text(reviewer, "reviewer")
    regression_test_description = _required_text(
        regression_test_description, "regression_test_description")
    if not isinstance(approved, bool):
        raise ValueError("approved must be an explicit boolean")

    result = deepcopy(candidate)
    result["review"] = {
        "reviewer": reviewer,
        "approved": approved,
        "reviewed_at": _now(),
        "regression_test_description": regression_test_description,
    }
    if not approved:
        result["status"] = "rejected"
        result["knowledge_mutation"] = "not_performed"
        result["change_proposal"] = None
        return result

    next_version = _bump_patch(current_version)
    result["status"] = "approved_proposal_ready"
    result["knowledge_mutation"] = "not_performed"
    result["change_proposal"] = {
        "from_version": current_version,
        "to_version": next_version,
        "change": candidate["proposed_change"],
        "required_regression_test": regression_test_description,
        "required_checks": [
            "review the exact knowledge-file diff",
            "run the relevant unit and integration tests",
            "confirm no project canon or user-approved constraint was weakened",
            "record the new knowledge version and audit trail"
        ],
        "apply_automatically": False,
        "merge_automatically": False,
    }
    return result


def build_learning_record(reviewed_candidate):
    """Create an append-only style event object suitable for an external audit log."""
    if not isinstance(reviewed_candidate, dict):
        raise ValueError("reviewed_candidate must be an object")
    if reviewed_candidate.get("status") not in {"rejected", "approved_proposal_ready"}:
        raise ValueError("Only reviewed candidates can be recorded")
    review = reviewed_candidate.get("review")
    if not isinstance(review, dict) or not review.get("reviewer"):
        raise ValueError("A named human review is required")
    return {
        "event_type": "knowledge_correction_review",
        "event_version": "1.0",
        "recorded_at": _now(),
        "candidate_id": reviewed_candidate.get("candidate_id"),
        "agent": reviewed_candidate.get("agent"),
        "rule_id": reviewed_candidate.get("rule_id"),
        "decision": reviewed_candidate["status"],
        "reviewer": review["reviewer"],
        "approved": review["approved"],
        "from_version": (reviewed_candidate.get("change_proposal") or {}).get("from_version"),
        "to_version": (reviewed_candidate.get("change_proposal") or {}).get("to_version"),
        "knowledge_mutation": "not_performed",
    }
