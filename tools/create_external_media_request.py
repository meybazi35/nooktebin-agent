"""Create an offline prompt-and-folder ZIP for external image generation."""
import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.media_gateway import create_request_zip


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("approved_production_json")
    parser.add_argument("output_zip")
    args = parser.parse_args(argv)
    try:
        production = json.loads(Path(args.approved_production_json).read_text(encoding="utf-8"))
        result = create_request_zip(production, args.output_zip)
    except (OSError, ValueError, TypeError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
