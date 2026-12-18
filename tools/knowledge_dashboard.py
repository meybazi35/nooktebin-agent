"""Deterministic, offline dashboard metrics for knowledge governance artifacts."""
import argparse
import json
from collections import Counter
from pathlib import Path


def _load_records(path):
    path = Path(path)
    files = sorted(path.rglob("*")) if path.is_dir() else [path]
    records = []
    for item in files:
        if not item.is_file() or item.suffix.lower() not in {".json", ".jsonl"}:
            continue
        raw = item.read_text(encoding="utf-8")
        if item.suffix.lower() == ".jsonl":
            records.extend(json.loads(line) for line in raw.splitlines() if line.strip())
        elif raw.strip():
            data = json.loads(raw)
            records.extend(data if isinstance(data, list) else [data])
    return records



def _agent_progress(run_events, minimum_reports=4):
    """Compare chronological early/late samples without scoring tiny samples."""
    observations = {}
    for event in sorted(run_events, key=lambda item: str(item.get("recorded_at", ""))):
        for report in event.get("reports", []):
            if not isinstance(report, dict):
                continue
            agent = str(report.get("agent", "unknown"))
            findings = [f for f in report.get("findings", []) if isinstance(f, dict) and f.get("status") in {"pass", "fail"}]
            if not findings:
                continue
            rate = sum(1 for f in findings if f.get("status") == "pass") / len(findings) * 100
            observations.setdefault(agent, []).append({"pass_rate": rate})
    result = {}
    for agent, rows in sorted(observations.items()):
        count = len(rows)
        if count < minimum_reports:
            result[agent] = {"sample_reports": count, "status": "insufficient_sample", "minimum_reports": minimum_reports, "early_pass_rate_percent": None, "recent_pass_rate_percent": None, "change_percentage_points": None, "trend": "not_assessed"}
            continue
        midpoint = count // 2
        early, recent = rows[:midpoint], rows[midpoint:]
        early_rate = sum(x["pass_rate"] for x in early) / len(early)
        recent_rate = sum(x["pass_rate"] for x in recent) / len(recent)
        change = recent_rate - early_rate
        trend = "improving" if change > 1 else ("declining" if change < -1 else "stable")
        result[agent] = {"sample_reports": count, "status": "assessed", "early_sample_reports": len(early), "recent_sample_reports": len(recent), "early_pass_rate_percent": round(early_rate, 1), "recent_pass_rate_percent": round(recent_rate, 1), "change_percentage_points": round(change, 1), "trend": trend}
    return result


def build_dashboard(audit_records=None, learning_records=None, domain_versions=None):
    """Aggregate only supplied records; absent data remains explicitly unavailable."""
    audit_records = list(audit_records or [])
    learning_records = list(learning_records or [])
    versions = domain_versions or {}
    reports = []
    run_events = [r for r in audit_records if isinstance(r, dict) and r.get('event_type') == 'knowledge_audit_run']
    projects = Counter(str(r.get('project', 'unknown')) for r in run_events)
    for record in audit_records:
        if not isinstance(record, dict):
            continue
        if isinstance(record.get("reports"), list):
            reports.extend(x for x in record["reports"] if isinstance(x, dict))
        elif isinstance(record.get("findings"), list):
            reports.append(record)

    decisions = Counter(str(r.get("decision", "unknown")) for r in reports)
    agents = Counter(str(r.get("agent", "unknown")) for r in reports)
    failures = Counter()
    checks = passed = failed = uncertain = 0
    for report in reports:
        for finding in report.get("findings", []):
            if not isinstance(finding, dict):
                continue
            status = finding.get("status")
            if status not in {"pass", "fail", "warn", "uncertain"}:
                continue
            checks += 1
            if status == "pass":
                passed += 1
            elif status == "fail":
                failed += 1
                failures[str(finding.get("rule_id", "unknown"))] += 1
            elif status == "uncertain":
                uncertain += 1

    reviews = Counter()
    for record in learning_records:
        if not isinstance(record, dict) or record.get("event_type") != "knowledge_correction_review":
            continue
        decision = record.get("decision", "unknown")
        reviews[str(decision)] += 1

    compliance = round((passed / checks) * 100, 1) if checks else None
    return {
        "schema_version": "1.1",
        "source_counts": {"audit_records": len(audit_records), "audit_reports": len(reports),
                          "learning_records": len(learning_records)},
        "runs": {"total": len(run_events), "projects": dict(sorted(projects.items())),
                 "run_ids": [str(r.get("run_id", "unknown")) for r in run_events]},
        "agent_progress": _agent_progress(run_events),
        "audit": {
            "checks": checks, "passed": passed, "failed": failed,
            "uncertain": uncertain, "deterministic_pass_rate_percent": compliance,
            "decisions": dict(sorted(decisions.items())),
            "agents": dict(sorted(agents.items())),
            "most_frequent_failures": [
                {"rule_id": rule, "count": count}
                for rule, count in failures.most_common(10)
            ],
        },
        "corrections": {
            "approved_proposals": reviews.get("approved_proposal_ready", 0),
            "rejected": reviews.get("rejected", 0),
            "pending_review": None,
            "note": "Pending candidates are not counted unless supplied as a separate source in a future schema.",
        },
        "domain_versions": dict(sorted(versions.items())) if isinstance(versions, dict) else {},
        "semantic_compliance": "not_measured",
        "human_review_required": True,
    }


def render_markdown(report):
    audit = report["audit"]
    rate = ("نامشخص" if audit["deterministic_pass_rate_percent"] is None
            else str(audit["deterministic_pass_rate_percent"]) + "%")
    lines = [
        "# داشبورد سلامت دانش‌نامه و عملکرد ایجنت‌ها", "",
        "> این گزارش فقط داده‌های ورودی را خلاصه می‌کند؛ نرخ عبور ساختاری، سنجش معنایی نیست.", "",
        "## نمای کلی",
        f"- تعداد اجراهای ثبت‌شده: {report['runs']['total']}",
        f"- گزارش‌های ممیزی: {report['source_counts']['audit_reports']}",
        f"- آزمون‌های ساختاری: {audit['checks']}",
        f"- موفق: {audit['passed']} | ناموفق: {audit['failed']} | نامطمئن: {audit['uncertain']}",
        f"- نرخ عبور ساختاری: {rate}",
        f"- پیشنهادهای اصلاح تأییدشده: {report['corrections']['approved_proposals']}",
        f"- پیشنهادهای ردشده: {report['corrections']['rejected']}",
        "", "## تصمیم ممیزی",
    ]
    lines.extend([f"- {key}: {value}" for key, value in audit["decisions"].items()] or ["- داده‌ای موجود نیست"])
    lines += ["", "## خطاهای پرتکرار"]
    lines.extend([f"- {item['rule_id']}: {item['count']}" for item in audit["most_frequent_failures"]] or ["- داده‌ای موجود نیست"])
    lines += ["", "## روند عملکرد ایجنت‌ها"]
    for agent, item in report.get("agent_progress", {}).items():
        if item["status"] == "assessed":
            lines.append("- %s: %s (%s واحد درصد)" % (agent, item["trend"], item["change_percentage_points"]))
        else:
            lines.append("- %s: نمونه ناکافی (%s/%s)" % (agent, item["sample_reports"], item["minimum_reports"]))
    if not report.get("agent_progress"):
        lines.append("- داده زمانی کافی وجود ندارد")
    lines += ["", "## نسخه حوزه‌های دانش"]
    lines.extend([f"- {key}: {value}" for key, value in report["domain_versions"].items()] or ["- نسخه‌ای ارائه نشده است"])
    lines += ["", "## محدودیت‌ها",
              "- رعایت معنایی دانش‌نامه در این گزارش اندازه‌گیری نشده است.",
              "- رسید دانش‌نامه، تحویل و اعلام دریافت را نشان می‌دهد؛ نه اجرای بی‌نقص قواعد.",
              "- بازبینی انسانی همچنان الزامی است.", ""]
    return "\n".join(lines)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--audits", help="JSON/JSONL file or directory of audit reports")
    parser.add_argument("--learning", help="JSON/JSONL file or directory of reviewed learning events")
    parser.add_argument("--versions", help="JSON file mapping knowledge domains to versions")
    parser.add_argument("--out", default="knowledge-dashboard", help="Output filename prefix")
    args = parser.parse_args()
    audits = _load_records(args.audits) if args.audits else []
    learning = _load_records(args.learning) if args.learning else []
    versions = json.loads(Path(args.versions).read_text(encoding="utf-8")) if args.versions else {}
    report = build_dashboard(audits, learning, versions)
    prefix = Path(args.out)
    prefix.parent.mkdir(parents=True, exist_ok=True)
    prefix.with_suffix(".json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    prefix.with_suffix(".md").write_text(render_markdown(report), encoding="utf-8")
    print("Dashboard written: %s.json and %s.md" % (prefix, prefix))


if __name__ == "__main__":
    main()
