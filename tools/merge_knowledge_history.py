"""Merge downloaded audit and quality JSONL into cumulative dashboards."""
import argparse
import json
from pathlib import Path

from knowledge_dashboard import build_dashboard, render_markdown
from agent_quality_evaluator import build_quality_dashboard


def merge_history(history_path, incoming_paths):
    target = Path(history_path)
    target.parent.mkdir(parents=True, exist_ok=True)
    records = []
    if target.exists():
        records.extend(json.loads(line) for line in target.read_text(encoding="utf-8").splitlines() if line.strip())
    for source in incoming_paths:
        path = Path(source)
        files = sorted(path.rglob("*.jsonl")) if path.is_dir() else [path]
        for item in files:
            if item.is_file() and item.suffix.lower() == ".jsonl":
                records.extend(json.loads(line) for line in item.read_text(encoding="utf-8").splitlines() if line.strip())

    unique = {}
    allowed = {"knowledge_audit_run", "agent_quality_review"}
    for record in records:
        if not isinstance(record, dict) or record.get("event_type") not in allowed:
            continue
        identity = (
            str(record.get("event_type")),
            str(record.get("run_id", "unknown")),
            str(record.get("project", "unknown")),
            str(record.get("recorded_at", "")),
            json.dumps(record, sort_keys=True, ensure_ascii=False),
        )
        unique[identity] = record
    ordered = sorted(unique.values(), key=lambda item: (
        str(item.get("recorded_at", "")), str(item.get("run_id", ""))
    ))
    target.write_text(
        "".join(json.dumps(item, ensure_ascii=False, sort_keys=True) + "\n" for item in ordered),
        encoding="utf-8",
    )
    return ordered


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--history", required=True)
    parser.add_argument("--incoming", action="append", default=[])
    parser.add_argument("--out", default="artifacts/knowledge-dashboard")
    args = parser.parse_args()
    events = merge_history(args.history, args.incoming)
    dashboard = build_dashboard(events)
    quality = build_quality_dashboard(events)
    prefix = Path(args.out)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    prefix.with_suffix(".json").write_text(json.dumps(dashboard, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prefix.with_suffix(".md").write_text(render_markdown(dashboard), encoding="utf-8")
    prefix.with_name(prefix.name + "-quality.json").write_text(
        json.dumps(quality, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    lines = [
        "# داشبورد کیفیت ایجنت‌ها", "",
        f"- ارزیابی‌های تأییدشده: {quality['approved_reviews']}",
        f"- ارزیابی‌های تأییدنشده: {quality['excluded_unapproved_reviews']}", "",
    ]
    for agent, item in quality["agents"].items():
        if item["status"] == "assessed":
            lines.append(f"- {agent}: میانگین {item['average_score_5']}/5، روند {item['trend']}")
        else:
            lines.append(f"- {agent}: نمونه ناکافی ({item['approved_reviews']}/{item['minimum_reviews']})")
    prefix.with_name(prefix.name + "-quality.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("Merged telemetry events:", len(events))


if __name__ == "__main__":
    main()
