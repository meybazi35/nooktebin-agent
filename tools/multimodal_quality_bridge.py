"""Normalize existing media QC reports into pending rubric assessments.

This module never calls a model or opens media. It only adapts reports already
produced by an explicitly invoked reviewer and keeps them pending human approval.
"""
from agent_quality_evaluator import evaluate_review, rubric_for

STATUS_SCORE = {"pass": 5, "issue": 2, "uncertain": 3}

ALIASES = {
    "visual-art-director": {
        "style_consistency": ("style", "brand", "profile"),
        "composition": ("composition", "layout", "framing"),
        "creative_fit": ("creative", "concept fit", "story fit"),
        "production_feasibility": ("feasibility", "production"),
        "brief_compliance": ("constraint", "requirement", "brief"),
    },
    "visual-storyboard": {
        "narrative_clarity": ("narrative", "story clarity", "beat clarity"),
        "shot_variety": ("shot", "angle", "camera", "variety"),
        "continuity": ("continuity", "character", "identity"),
        "timing": ("timing", "duration", "sequence"),
        "brief_compliance": ("constraint", "requirement", "brief", "text"),
    },
    "visual-prompt-builder": {
        "visual_specificity": ("specific", "detail", "visual"),
        "character_continuity": ("character", "identity", "continuity"),
        "camera_motion_clarity": ("camera", "motion", "movement"),
        "constraint_preservation": ("constraint", "requirement", "brief"),
        "generator_readiness": ("generator", "readiness", "prompt"),
    },
    "audio-director": {
        "story_support": ("story", "narrative", "scene"),
        "cue_timing": ("timing", "sync", "cue"),
        "mixing_clarity": ("mix", "level", "clarity"),
        "voice_sfx_balance": ("voice", "speech", "sfx", "dialogue"),
        "project_profile_compliance": ("profile", "music", "project", "rule"),
    },
}


def _status_score(status):
    if status not in STATUS_SCORE:
        raise ValueError("media review status must be pass, issue, or uncertain")
    return STATUS_SCORE[status]


def from_visual_qc(agent, qc_result, project="generic", review_id=""):
    """Convert a visual_qc.review_image result into an unapproved assessment."""
    if agent not in {"visual-art-director", "visual-storyboard", "visual-prompt-builder"}:
        raise ValueError("visual QC can only assess visual specialist roles")
    semantic = (qc_result or {}).get("semantic_review")
    if not isinstance(semantic, dict):
        raise ValueError("visual QC has no semantic report to adapt")
    checks = semantic.get("checks")
    if not isinstance(checks, list):
        raise ValueError("visual QC checks must be a list")
    aliases = ALIASES[agent]
    scores = {}
    for check in checks:
        if not isinstance(check, dict) or not isinstance(check.get("name"), str):
            continue
        name = check["name"].lower()
        status = check.get("status")
        matches = [
            criterion for criterion, terms in aliases.items()
            if any(term in name for term in terms)
        ]
        for criterion in matches:
            scores[criterion] = _status_score(status)
    if not scores:
        raise ValueError("visual QC checks did not map to any rubric criteria")
    return evaluate_review({
        "agent": agent,
        "project": project,
        "review_id": review_id,
        "source": "vision_model",
        "human_approved": False,
        "scores": scores,
    })


def from_structured_media_review(agent, media_type, report, project="generic", review_id=""):
    """Adapt an audio/video reviewer's explicit criterion scores, without inventing scores."""
    if media_type not in {"audio", "video"}:
        raise ValueError("media_type must be audio or video")
    if not isinstance(report, dict) or not isinstance(report.get("criterion_scores"), dict):
        raise ValueError("report must provide criterion_scores explicitly")
    expected = set(rubric_for(agent))
    scores = report["criterion_scores"]
    if set(scores) - expected:
        raise ValueError("report contains criteria outside the selected agent rubric")
    source = "audio_model" if media_type == "audio" else "vision_model"
    return evaluate_review({
        "agent": agent,
        "project": project,
        "review_id": review_id,
        "source": source,
        "human_approved": False,
        "scores": scores,
    })
