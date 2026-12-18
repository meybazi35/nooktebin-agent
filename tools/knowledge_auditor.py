"""Independent, conservative audit of agent outputs against shared knowledge."""
from datetime import datetime, timezone

AUDITOR_VERSION = "1.0"


def _finding(rule_id, status, severity, evidence, message, confidence="high"):
    return {"rule_id": rule_id, "status": status, "severity": severity,
            "evidence": evidence, "message": message, "confidence": confidence,
            "method": "deterministic"}


def audit_agent_output(output, project="generic", expected=None):
    """Check measurable output constraints; never claim semantic approval."""
    expected = expected or {}
    if not isinstance(output, dict):
        return {"agent": "unknown", "decision": "blocked",
                "findings": [_finding("output.object", "fail", "critical",
                                      "output is not an object", "خروجی ساختار معتبر ندارد.")],
                "semantic_review": "not_performed", "requires_human_review": True}
    agent = output.get("agent", "unknown")
    payload = output.get("payload", {})
    payload = payload if isinstance(payload, dict) else {}
    findings = []

    try:
        from knowledge_governance import audit_agent_output as audit_receipt
        if agent in {"visual-art-director", "visual-storyboard",
                     "visual-prompt-builder", "audio-director"}:
            gate = audit_receipt(agent, output)
            findings.append(_finding("governance.receipt",
                "pass" if gate["passed"] else "fail", "critical",
                gate["errors"] or "required domains and versions acknowledged",
                "رسید و نسخه‌های دانش‌نامه بررسی شد."))
    except (ImportError, KeyError, TypeError) as exc:
        findings.append(_finding("governance.receipt", "uncertain", "high",
                                 str(exc), "بررسی رسید کامل نشد.", "low"))

    if agent == "visual-art-director":
        profile = payload.get("style_profile")
        constraints = payload.get("design_constraints")
        findings.append(_finding("visual.canonical_profile",
            "pass" if isinstance(profile, dict) and profile else "fail",
            "critical", "style_profile present" if isinstance(profile, dict) and profile else "missing",
            "پروفایل هویت بصری باید موجود باشد."))
        required = ("Preserve supplied text exactly",
                    "Respect project-specific character and brand continuity")
        absent = [rule for rule in required
                  if not isinstance(constraints, list) or rule not in constraints]
        findings.append(_finding("visual.locked_constraints",
            "fail" if absent else "pass", "high", {"missing": absent},
            "قواعد ثابت هویت و متن بررسی شد."))

    elif agent == "visual-storyboard":
        panels = payload.get("panels")
        valid = isinstance(panels, list) and len(panels) == 4
        findings.append(_finding("storyboard.panel_count",
            "pass" if valid else "fail", "critical",
            {"actual": len(panels) if isinstance(panels, list) else None, "expected": 4},
            "تعداد قاب‌های استوری‌بورد باید چهار عدد باشد."))
        if valid:
            missing = []
            for index, panel in enumerate(panels, 1):
                for key in ("panel", "time", "visual", "camera", "on_screen_text"):
                    if key not in panel or (key != "on_screen_text" and panel.get(key) in (None, "")):
                        missing.append("panel_%s.%s" % (index, key))
            findings.append(_finding("storyboard.required_fields",
                "fail" if missing else "pass", "high", {"missing": missing},
                "فیلدهای ضروری هر قاب بررسی شد."))
            times = [panel.get("time") for panel in panels]
            findings.append(_finding("storyboard.unique_beats",
                "pass" if len(set(times)) == len(times) else "fail",
                "high", {"times": times}, "زمان‌بندی قاب‌ها باید قابل‌تفکیک باشد."))
        findings.append(_finding("storyboard.layout",
            "pass" if payload.get("layout") == "2x2" else "warn", "medium",
            payload.get("layout"), "چیدمان ۲×۲ بررسی شد."))

    elif agent == "visual-prompt-builder":
        prompt = payload.get("prompt")
        valid = isinstance(prompt, str) and bool(prompt.strip())
        findings.append(_finding("prompt.nonempty", "pass" if valid else "fail",
            "critical", {"characters": len(prompt) if isinstance(prompt, str) else 0},
            "وجود پرامپت نهایی بررسی شد."))
        count = payload.get("panel_count")
        findings.append(_finding("prompt.panel_count",
            "pass" if count == 4 else "fail", "high",
            {"panel_count": count, "expected": 4},
            "تعداد قاب اعلام‌شده بررسی شد."))
        locked = expected.get("required_prompt_phrases", [])
        missing = [phrase for phrase in locked if not isinstance(prompt, str) or phrase not in prompt]
        if locked:
            findings.append(_finding("prompt.approved_phrases",
                "fail" if missing else "pass", "high", {"missing": missing},
                "عبارت‌های الزام‌آور کاربر بررسی شدند."))

    elif agent == "audio-director":
        cue_sheet = payload.get("cue_sheet", [])
        cues = cue_sheet.get("cues") if isinstance(cue_sheet, dict) else cue_sheet
        valid_cues = isinstance(cues, list)
        findings.append(_finding("audio.cue_sheet",
            "pass" if valid_cues else "fail", "high",
            {"cue_count": len(cues) if valid_cues else None},
            "ساختار فهرست نشانه‌های صوتی بررسی شد."))
        if str(project).lower() == "meellitoon":
            profile = payload.get("audio_direction", {}).get("project_profile", {})
            music = profile.get("music", "") if isinstance(profile, dict) else ""
            if isinstance(music, str) and "no generated background music" in music.lower():
                music_cues = [cue for cue in cues
                              if "music" in str(cue).lower() or "soundtrack" in str(cue).lower()]
                findings.append(_finding("audio.meellitoon_no_music",
                    "fail" if music_cues else "pass", "high",
                    {"music_cues": music_cues},
                    "قاعده حذف موسیقی پس‌زمینه MeelliToon بررسی شد."))

    for key, value in expected.items():
        if key.startswith("exact_"):
            field = key[len("exact_"):]
            actual = payload.get(field)
            findings.append(_finding("approved.exact." + field,
                "pass" if actual == value else "fail", "critical",
                {"expected": value, "actual": actual},
                "قید دقیق تأییدشده کاربر بررسی شد."))

    statuses = [item["status"] for item in findings]
    decision = "blocked" if "fail" in statuses else (
        "review" if any(status in ("warn", "uncertain") for status in statuses)
        else "deterministic_checks_passed")
    return {
        "auditor_version": AUDITOR_VERSION, "agent": agent, "project": project,
        "decision": decision, "findings": findings,
        "semantic_review": {
            "status": "not_performed",
            "unverified_dimensions": ["story fidelity", "visual identity", "camera and motion quality",
                                      "audio intelligibility and mix"],
            "note": "عبور از قواعد ساختاری، اثبات رعایت معنایی دانش‌نامه نیست."
        },
        "requires_human_review": True,
    }


def audit_pipeline(outputs, project="generic", expected_by_agent=None):
    expected_by_agent = expected_by_agent or {}
    reports = [audit_agent_output(item, project,
                expected_by_agent.get(item.get("agent"), {}))
               for item in (outputs or [])]
    decisions = [report["decision"] for report in reports]
    overall = "blocked" if "blocked" in decisions else (
        "review" if "review" in decisions else "deterministic_checks_passed")
    return {"auditor_version": AUDITOR_VERSION, "project": project,
            "decision": overall, "reports": reports,
            "requires_human_review": True, "semantic_review_performed": False}


def create_correction_candidate(agent, rule_id, observed_problem, approved_correction,
                                human_approved=False, source_reference=None):
    """Create a reviewable candidate only; never mutate knowledge automatically."""
    if not human_approved:
        raise PermissionError("A human must explicitly approve a correction candidate.")
    values = (agent, rule_id, observed_problem, approved_correction)
    if not all(isinstance(value, str) and value.strip() for value in values):
        raise ValueError("Correction candidate fields must be non-empty strings.")
    return {"candidate_type": "knowledge_revision", "status": "pending_maintainer_review",
            "agent": agent, "rule_id": rule_id, "observed_problem": observed_problem,
            "approved_correction": approved_correction, "source_reference": source_reference,
            "created_at": datetime.now(timezone.utc).isoformat(),
            "automatic_knowledge_mutation": False}
