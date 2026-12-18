"""Convert an existing media QC JSON report into a pending quality event.

This command performs no media upload and makes no model/API calls.
"""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from multimodal_quality_bridge import from_visual_qc, from_structured_media_review
from knowledge_event_store import record_quality_review


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--media-type", choices=("visual", "audio", "video"), required=True)
    parser.add_argument("--agent", required=True)
    parser.add_argument("--report", required=True)
    parser.add_argument("--events", default="artifacts/quality-reviews.jsonl")
    parser.add_argument("--project", default="generic")
    parser.add_argument("--review-id", default="")
    args = parser.parse_args()
    report = json.loads(Path(args.report).read_text(encoding="utf-8"))
    if args.media_type == "visual":
        review = from_visual_qc(args.agent, report, args.project, args.review_id)
    else:
        review = from_structured_media_review(
            args.agent, args.media_type, report, args.project, args.review_id
        )
    event = record_quality_review(args.events, review)
    print(json.dumps({
        "event_type": event["event_type"],
        "agent": event["agent"],
        "source": event["source"],
        "status": event["status"],
        "criteria_coverage": event["criteria_coverage"],
        "events_file": args.events,
        "human_approval_required": True,
    }, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
