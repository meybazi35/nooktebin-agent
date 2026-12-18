"""Evaluate reviewer-supplied rubric JSON and build a quality dashboard."""
import argparse
import json
from pathlib import Path

from agent_quality_evaluator import evaluate_review, build_quality_dashboard


def load(path):
    raw = Path(path).read_text(encoding="utf-8")
    if Path(path).suffix.lower() == ".jsonl":
        return [json.loads(line) for line in raw.splitlines() if line.strip()]
    value = json.loads(raw)
    return value if isinstance(value, list) else [value]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--reviews", required=True, help="JSON or JSONL reviewer assessments")
    parser.add_argument("--out", default="agent-quality-dashboard.json")
    args = parser.parse_args()
    reviews = [evaluate_review(item) for item in load(args.reviews)]
    report = build_quality_dashboard(reviews)
    Path(args.out).write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print("Approved reviews:", report["approved_reviews"])
    print("Dashboard:", args.out)


if __name__ == "__main__":
    main()
