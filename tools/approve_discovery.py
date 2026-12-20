"""Record an explicit human approval for a completed Discovery Room brief.

Usage: python tools/approve_discovery.py --approve discovery-output.json approved.json
"""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.discovery import SPECIALIST_ROLES


def approve_document(data):
    if not isinstance(data, dict) or not isinstance(data.get("brief"), dict):
        raise ValueError("input must be a Discovery Room CLI output object")
    if data.get("failed_roles"):
        raise ValueError("cannot approve while any specialist role has failed")
    completed = data.get("completed_roles")
    if not isinstance(completed, list) or set(completed) != set(SPECIALIST_ROLES):
        raise ValueError("all eight specialist roles must complete before approval")
    brief = data["brief"]
    if brief.get("status") != "discovery_complete":
        raise ValueError("cannot approve an incomplete Discovery Brief")
    if brief.get("user_approved") is True:
        raise ValueError("brief is already approved")
    brief["user_approved"] = True
    data["script_unlocked"] = True
    data["approval_record"] = {"method": "explicit_cli_flag"}
    return data


def main(argv=None):
    parser = argparse.ArgumentParser(description="Explicitly approve a completed Discovery Room brief")
    parser.add_argument("--approve", action="store_true", required=True,
                        help="record the user's explicit approval")
    parser.add_argument("input_json")
    parser.add_argument("output_json")
    args = parser.parse_args(argv)
    try:
        data = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
        approved = approve_document(data)
        destination = Path(args.output_json)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(approved, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print("Approved Discovery Brief written to " + str(destination))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
