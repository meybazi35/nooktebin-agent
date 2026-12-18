"""Multi-character cartoon match planner built on the safe combat archetype registry."""
from copy import deepcopy

from tools.cartoon_combat_engine import ARCHETYPES

MATCH_BEATS = (
    "team_entrance",
    "team_identity_pose",
    "alternating_flourish",
    "group_energy_wave",
    "comedic_reaction",
    "team_recovery",
    "finale_reveal",
)
CAMERAS = ("wide", "medium", "tracking", "orbit", "close_up")


def build_match(team_a, team_b, duration_seconds=30, winner=None):
    """Plan a reversible, non-graphic team match for 2–6 original characters.

    Each team is a list of archetype keys. A finisher is emitted only when the
    caller explicitly supplies a winning archetype; it remains a harmless reveal.
    """
    for label, team in (("team_a", team_a), ("team_b", team_b)):
        if not isinstance(team, list) or not 1 <= len(team) <= 3:
            raise ValueError(f"{label} must contain one to three archetypes")
        unknown = [key for key in team if key not in ARCHETYPES]
        if unknown:
            raise ValueError(f"unknown {label} archetype: " + ", ".join(unknown))
    if set(team_a) & set(team_b):
        raise ValueError("a character archetype cannot appear on both teams")
    if not isinstance(duration_seconds, (int, float)) or not 12 <= duration_seconds <= 120:
        raise ValueError("duration_seconds must be between 12 and 120")
    participants = team_a + team_b
    if winner is not None and winner not in participants:
        raise ValueError("winner must be one of the declared participants")

    beats = list(MATCH_BEATS)
    step = round(float(duration_seconds) / len(beats), 3)
    timeline, cursor = [], 0.0
    for index, beat in enumerate(beats):
        item = {
            "index": index + 1,
            "beat": beat,
            "start_seconds": round(cursor, 3),
            "duration_seconds": step,
            "camera": CAMERAS[index % len(CAMERAS)],
            "participants": participants if beat in ("alternating_flourish", "group_energy_wave") else [],
            "direction": "Keep all character interactions readable, playful and reversible.",
        }
        if beat == "finale_reveal" and winner:
            item["finisher"] = {
                "character": winner,
                "effect": ARCHETYPES[winner]["finisher"],
                "resolution": "all characters reappear unharmed for a group closing pose",
            }
        timeline.append(item)
        cursor += step

    return {
        "schema_version": "1.0",
        "planner": "cartoon_combat_match_planner",
        "rendering_status": "plan_only",
        "duration_seconds": float(duration_seconds),
        "teams": {
            "team_a": [{"archetype": key, **deepcopy(ARCHETYPES[key])} for key in team_a],
            "team_b": [{"archetype": key, **deepcopy(ARCHETYPES[key])} for key in team_b],
        },
        "winner": winner,
        "timeline": timeline,
        "constraints": [
            "original cartoon characters and visual effects only",
            "no gore, injury detail, fatalities, executions or realistic fighting instructions",
            "finishers are harmless visual reveals and never depict harm",
            "preserve character identity, team color separation, screen direction and spatial continuity",
            "end with every character visible and unharmed",
        ],
    }
