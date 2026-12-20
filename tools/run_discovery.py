"""Run the shared Discovery Room against a loopback model server.

Usage: python tools/run_discovery.py brief-input.json discovery-output.json
"""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.discovery_runner import run_discovery_round
from core.local_model_client import LocalModelClient


def main(argv=None, client_factory=LocalModelClient):
    parser = argparse.ArgumentParser(description="Run local eight-seat production discovery")
    parser.add_argument("input_json", help="JSON file with project_id, topic, and optional known_answers/user_constraints")
    parser.add_argument("output_json", help="Destination JSON file for the unapproved Discovery Brief")
    args = parser.parse_args(argv)

    try:
        source = json.loads(Path(args.input_json).read_text(encoding="utf-8"))
        if not isinstance(source, dict):
            raise ValueError("input file must contain a JSON object")
        client = client_factory(
            base_url=os.getenv("NOKTEBIN_LLM_BASE_URL", "http://127.0.0.1:1234/v1"),
            model=os.getenv("NOKTEBIN_LLM_MODEL", ""),
        )
        result = run_discovery_round(
            client,
            project_id=source.get("project_id", ""),
            topic=source.get("topic", ""),
            known_answers=source.get("known_answers"),
            user_constraints=source.get("user_constraints", []),
        )
        destination = Path(args.output_json)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        print("Discovery failed: " + str(exc), file=sys.stderr)
        return 2

    print(json.dumps({
        "status": result["brief"]["status"],
        "completed_roles": len(result["completed_roles"]),
        "failed_roles": result["failed_roles"],
        "script_unlocked": result["script_unlocked"],
        "output_json": str(destination),
    }, ensure_ascii=False))
    return 0 if not result["failed_roles"] else 2


if __name__ == "__main__":
    raise SystemExit(main())
