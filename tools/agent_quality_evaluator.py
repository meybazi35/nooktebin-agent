"""Rubric-based quality evaluation with explicit human approval and data minimization."""
from collections import defaultdict
from datetime import datetime, timezone

RUBRICS = {
    "visual-art-director": {
        "creative_fit": 1.0, "style_consistency": 1.2, "composition": 1.0,
        "production_feasibility": 1.0, "brief_compliance": 1.2,
    },
    "visual-storyboard": {
        "narrative_clarity": 1.2, "shot_variety": 1.0, "continuity": 1.2,
        "timing": 1.0, "brief_compliance": 1.2,
    },
    "visual-prompt-builder": {
        "visual_specificity": 1.0, "character_continuity": 1.2,
        "camera_motion_clarity": 1.0, "constraint_preservation": 1.2,
        "generator_readiness": 1.0,
    },
    "audio-director": {
        "story_support": 1.0, "cue_timing": 1.2, "mixing_clarity": 1.0,
        "voice_sfx_balance": 1.0, "project_profile_compliance": 1.2,
    },
    "editorial": {
        "task_fit": 1.0, "structure": 1.0, "clarity": 1.2,
        "accuracy_support": 1.2, "audience_fit": 1.0,
    },
    "generic": {
        "task_fit": 1.0, "completeness": 1.0, "clarity": 1.0,
        "consistency": 1.0, "constraint_compliance": 1.0,
    },
}
VALID_SOURCES = {"human", "vision_model", "audio_model", "text_model"}


def rubric_for(agent):
    return dict(RUBRICS.get(agent, RUBRICS["generic"]))


def evaluate_review(review, recorded_at=None):
    """Validate a reviewer/model assessment; only human-approved records are reportable."""
    if not isinstance(review, dict):
        raise ValueError("review must be an object")
    agent = str(review.get("agent", "")).strip()
    if not agent:
        raise ValueError("agent is required")
    rubric = rubric_for(agent)
    scores = review.get("scores")
    if not isinstance(scores, dict):
        raise ValueError("scores must be an object keyed by rubric criterion")
    unknown = set(scores) - set(rubric)
    if unknown:
        raise ValueError("unknown rubric criteria: " + ", ".join(sorted(unknown)))
    normalized = {}
    for criterion, score in scores.items():
        if isinstance(score, bool) or not isinstance(score, (int, float)) or not 1 <= score <= 5:
            raise ValueError("scores must be numeric values from 1 to 5")
        normalized[criterion] = float(score)
    if not normalized:
        raise ValueError("at least one criterion score is required")
    source = review.get("source", "human")
    if source not in VALID_SOURCES:
        raise ValueError("unsupported review source")
    approved = review.get("human_approved", False) is True
    reviewer = str(review.get("reviewer", "")).strip()
    if approved and not reviewer:
        raise ValueError("human reviewer is required for approved reviews")
    weights = rubric
    denominator = sum(weights[key] for key in normalized)
    weighted = sum(normalized[key] * weights[key] for key in normalized) / denominator
    return {
        "event_type": "agent_quality_review",
        "agent": agent,
        "project": str(review.get("project", "generic")),
        "review_id": str(review.get("review_id", "")),
        "recorded_at": recorded_at or review.get("recorded_at") or datetime.now(timezone.utc).isoformat(),
        "source": source,
        "human_approved": approved,
        "reviewer": reviewer if approved else None,
        "scores": normalized,
        "weighted_score_5": round(weighted, 2),
        "criteria_coverage": round(len(normalized) / len(rubric), 3),
        "rubric_criteria": len(rubric),
        "status": "approved" if approved else "pending_human_review",
        "limitations": [
            "Scores are reviewer judgments, not objective ground truth.",
            "Unapproved model assessments are excluded from quality trends.",
            "Missing criteria are not imputed.",
        ],
    }


def build_quality_dashboard(records, minimum_reviews=4):
    """Aggregate only human-approved reviews; report sample insufficiency explicitly."""
    approved = [
        item for item in records
        if isinstance(item, dict)
        and item.get("event_type") == "agent_quality_review"
        and item.get("human_approved") is True
        and item.get("status") == "approved"
    ]
    grouped = defaultdict(list)
    for item in sorted(approved, key=lambda x: str(x.get("recorded_at", ""))):
        grouped[str(item.get("agent", "unknown"))].append(item)
    result = {}
    for agent, rows in sorted(grouped.items()):
        scores = [float(row["weighted_score_5"]) for row in rows]
        if len(scores) < minimum_reviews:
            result[agent] = {
                "status": "insufficient_sample", "approved_reviews": len(scores),
                "minimum_reviews": minimum_reviews, "average_score_5": None,
                "trend": "not_assessed",
            }
            continue
        mid = len(scores) // 2
        early = sum(scores[:mid]) / mid
        recent = sum(scores[mid:]) / len(scores[mid:])
        delta = recent - early
        result[agent] = {
            "status": "assessed", "approved_reviews": len(scores),
            "average_score_5": round(sum(scores) / len(scores), 2),
            "early_average_5": round(early, 2),
            "recent_average_5": round(recent, 2),
            "change_points": round(delta, 2),
            "trend": "improving" if delta > 0.1 else ("declining" if delta < -0.1 else "stable"),
        }
    return {
        "schema_version": "1.0",
        "approved_reviews": len(approved),
        "excluded_unapproved_reviews": sum(
            1 for item in records
            if isinstance(item, dict) and item.get("event_type") == "agent_quality_review"
            and not item.get("human_approved", False)
        ),
        "agents": result,
        "semantic_quality_source": "human-approved rubric reviews",
        "not_a_proof_of_learning": True,
    }
