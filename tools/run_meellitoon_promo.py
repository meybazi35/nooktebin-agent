"""Run the dedicated MeelliToon 15-second promo brief through editorial and visual specialists.

This prepares a reviewed draft, storyboard and generation prompt. It does not render media
or publish anything.
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from pipeline import run_pipeline
from visual_pipeline import write_visual_artifacts


EXPECTED = {"Ember", "Glacier", "Violet", "Spark"}


def build_style_override():
    from visual_intelligence import get_style_profile
    profile = get_style_profile("MeelliToon")
    profile["identity"] = "bold elemental adventure, mystery, teamwork and discovery for teens and young adults"
    profile["visual_language"] = (
        "premium stylized 2D/2.5D elemental fantasy adventure animation; "
        "cinematic framing, confident silhouettes, expressive character acting, "
        "layered depth and energetic but readable motion; teen-and-young-adult appeal, not preschool styling"
    )
    profile["typography"] = "modern, high-contrast Persian RTL typography; concise labels; preserve exact character names and spelling"
    profile["continuity"] = [
        "preserve the four user-approved character identities: Ember, Glacier, Violet and Spark",
        "preserve each character's approved face, proportions, costume, palette, markings and signature prop",
        "do not redesign characters or invent additional characters",
        "keep the official MeelliToon logo visible in the final brand frame",
        "the audience is Persian-speaking teens and young adults, not children aged 3–9",
        "vertical 9:16 composition with safe margins for social platforms"
    ]
    profile["motion_principles"] = [
        "one clear character feature and one dominant readable action per shot",
        "cinematic anticipation, accent, follow-through and settle",
        "elemental effects enhance the character silhouette and never obscure the face",
        "finish with a clear four-character team reveal and MeelliToon brand lockup"
    ]
    profile["avoid"] = [
        "preschool visual language or babyish pacing",
        "unapproved costume, face or prop changes",
        "unreadable Persian text, clutter, excessive particle effects",
        "violent or realistic combat staging"
    ]
    return profile


def build_meellitoon_script(brief):
    names = {item.get("name") for item in brief.get("visual_notes", {}).get("characters", [])}
    if names != EXPECTED:
        raise ValueError("The approved MeelliToon character set must be exactly Ember, Glacier, Violet and Spark.")
    return {
        "duration_seconds": 15,
        "hook": "چهار نیرو؛ یک ماجراجویی تازه.",
        "takeaway": brief.get("takeaway", ""),
        "script_text": [
            {"time": "0-3.5s", "dialogue": "Ember؛ شعله‌ی آغاز.", "purpose": "معرفی Ember"},
            {"time": "3.5-7s", "dialogue": "Glacier؛ قدرت یخ.", "purpose": "معرفی Glacier"},
            {"time": "7-10.5s", "dialogue": "Violet؛ سایه‌ای در حرکت.", "purpose": "معرفی Violet"},
            {"time": "10.5-15s", "dialogue": "Spark؛ نیروی رعد. چهار نیرو، یک ماجراجویی؛ به دنیای MeelliToon خوش اومدی.", "purpose": "معرفی Spark و رونمایی گروهی"}
        ],
        "shot_list": [
            {"time": "0-3.5s", "visual": "Ember enters alone into a dark, elegant elemental arena; the Sunflare Orb ignites with a controlled warm flare. No other character is visible.", "camera": "low-angle medium-wide push-in"},
            {"time": "3.5-7s", "visual": "Glacier appears alone; the Frost Prism forms a clean crystalline arc around the character, catching cool highlights. No other character is visible.", "camera": "smooth lateral track into close-up"},
            {"time": "7-10.5s", "visual": "Violet appears alone; the Echo Ribbon traces a graceful shadow arc, then settles into a crisp silhouette. No other character is visible.", "camera": "measured orbit with a clear face reveal"},
            {"time": "10.5-15s", "visual": "Spark enters alone with the Glow Loop pulsing around the character; in the final reveal, the already introduced Ember, Glacier and Violet join Spark as a four-character team, with the official MeelliToon logo and title.", "camera": "energetic pull-back to a balanced vertical hero composition"}
        ],
        "creative_notes": [
            "The intended audience is teens and young adults; avoid preschool styling.",
            "Keep each character's supplied design and signature prop unchanged.",
            "The first three character entrances are strictly solo; the four-character group appears only in the final reveal.",
            "Dialogue is synchronized to the character shown in each shot; no character is named over another character's introduction.",
            "This is a visual/script draft. The production workflow must generate and validate a separate Persian voice track before muxing."
        ],
        "cta": "به دنیای MeelliToon خوش اومدی.",
        "voice_style": "Persian, confident, youthful and cinematic; clear diction, energetic but not childish; moderate pace with crisp consonants",
        "fact_check_queue": []
    }

def main():
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python tools/run_meellitoon_promo.py brief.json editorial.json visual.json")
    brief_path, editorial_path, visual_path = map(Path, sys.argv[1:])
    brief = json.loads(brief_path.read_text(encoding="utf-8"))
    if brief.get("project") != "MeelliToon":
        raise ValueError("Brief project must be MeelliToon.")
    if brief.get("duration_seconds") != 15:
        raise ValueError("This test workflow is locked to the approved 15-second brief.")
    if "9:16" not in str(brief.get("visual_notes", {}).get("format", "")):
        raise ValueError("The MeelliToon promo must use vertical 9:16 format.")

    editorial = run_pipeline(brief)
    editorial["project"] = "MeelliToon"
    editorial["brief"] = brief
    script = next(item for item in editorial["outputs"] if item.get("agent") == "yt-script")
    script["generic_engine_draft_payload"] = script.get("payload", {})
    script["payload"] = build_meellitoon_script(brief)
    script["warnings"] = list(script.get("warnings", [])) + [
        "The project-specific MeelliToon creative direction replaces the generic script draft for this promo."
    ]
    editorial["topic"] = brief["topic"]
    editorial_path.write_text(json.dumps(editorial, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    visual = write_visual_artifacts(
        str(editorial_path), str(visual_path),
        str(visual_path.with_name("meellitoon-visual-prompt.txt")),
        str(visual_path.with_name("meellitoon-knowledge-audit-events.jsonl")),
        style_profile=build_style_override()
    )
    if visual["pipeline_status"] != "visual_prompt_ready_for_generation":
        raise RuntimeError("Visual knowledge audit did not pass; inspect visual-production.json.")
    board = visual["outputs"][1]["payload"]
    if board["duration_seconds"] != 15 or board["aspect_ratio"] != "9:16":
        raise RuntimeError("Storyboard duration or aspect ratio did not match the approved brief.")
    print("Editorial agents:", len(editorial.get("outputs", [])))
    print("Visual specialists:", ", ".join(visual["visual_agent_order"]))
    print("Audience:", brief["audience"])
    print("Storyboard:", board["duration_seconds"], "seconds,", board["aspect_ratio"])
    print("Media rendered: no (prompt and storyboard only)")


if __name__ == "__main__":
    main()
