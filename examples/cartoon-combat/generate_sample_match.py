"""Generate a deterministic four-character sample match package."""
import argparse
import json
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[2]
if str(REPO_ROOT) not in sys.path:
    sys.path.insert(0, str(REPO_ROOT))

from tools.cartoon_combat_prompt_builder import build_match_prompt_plan
from tools.cartoon_combat_plan_auditor import audit_shot_plan
from tools.cartoon_combat_shot_exporter import export_shot_package


def build_sample_package():
    prompt_plan = build_match_prompt_plan(
        team_a=["fire", "shadow"],
        team_b=["ice", "lightning"],
        duration_seconds=28,
        winner="fire",
        project="noktebin",
        character_bible={
            "fire": {"display_name": "Ember", "design_lock": "rounded ember-red hood, orange scarf tails, gold trim; Sunflare Orb is a floating non-contact light ornament"},
            "shadow": {"display_name": "Violet", "design_lock": "rounded deep-violet hood, magenta sash; Echo Ribbon is a non-contact afterimage trail"},
            "ice": {"display_name": "Glacier", "design_lock": "rounded ice-blue hood, white collar, silver-blue trim; Frost Prism is a soft-edged floating ornament"},
            "lightning": {"display_name": "Spark", "design_lock": "rounded teal-and-lime hood with soft zigzag crest; Glow Loop is a light-only decorative halo"},
        },
    )
    audit = audit_shot_plan(prompt_plan)
    if audit["status"] != "structurally_valid":
        raise RuntimeError("sample match failed structural audit: " + json.dumps(audit))
    package = export_shot_package(
        prompt_plan,
        project_overrides={
            "aspect_ratio": "16:9",
            "frame_rate": 24,
            "resolution": "1920x1080",
            "audio_policy": "sound_effects_only_no_background_music",
        },
    )
    package["sample_metadata"] = {
        "sample_name": "four-character-elemental-match",
        "teams": {"team_a": ["fire", "shadow"], "team_b": ["ice", "lightning"]},
        "camera_coverage": sorted({shot["visual"]["camera"] for shot in package["shots"]}),
        "human_review_required": True,
    }
    return package


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="artifacts/cartoon-combat/sample-match-package.json")
    args = parser.parse_args()
    package = build_sample_package()
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(json.dumps(package, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "output": str(target),
        "shot_count": package["timeline"]["shot_count"],
        "duration_seconds": package["timeline"]["total_duration_seconds"],
        "audit_status": package["structural_audit"]["status"],
        "cameras": package["sample_metadata"]["camera_coverage"],
        "rendering_status": package["rendering_status"],
    }, ensure_ascii=False))


if __name__ == "__main__":
    main()
