"""Draft a script from an explicitly approved Discovery Room JSON file."""
import argparse
import json
import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.local_model_client import LocalModelClient
from core.script_stage import draft_script_from_approved_discovery


def main(argv=None, client_factory=LocalModelClient):
    parser = argparse.ArgumentParser(description="Create an unapproved script draft from approved discovery")
    parser.add_argument("approved_discovery_json")
    parser.add_argument("output_json")
    args = parser.parse_args(argv)
    try:
        discovery = json.loads(Path(args.approved_discovery_json).read_text(encoding="utf-8"))
        client = client_factory(
            base_url=os.getenv("NOKTEBIN_LLM_BASE_URL", "http://127.0.0.1:1234/v1"),
            model=os.getenv("NOKTEBIN_LLM_MODEL", ""),
        )
        result = draft_script_from_approved_discovery(client, discovery)
        destination = Path(args.output_json)
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            json.dumps(result, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps({
        "status": result["status"],
        "script_approved": result["script_approved"],
        "scene_count": len(result["script"]["scenes"]),
        "output_json": str(destination),
    }, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
