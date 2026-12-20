"""Safely import an externally generated media ZIP into project folders."""
import argparse
import json
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from core.media_gateway import import_external_media_zip


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input_zip", help="ZIP returned by the external image tool")
    parser.add_argument("--request-zip", required=True,
                        help="Original external-media-request.zip created by this repository")
    parser.add_argument("--repository-root", default=str(ROOT))
    parser.add_argument("--project-id", help="Require the ZIP to match this project ID")
    args = parser.parse_args(argv)
    try:
        with zipfile.ZipFile(args.request_zip) as original:
            request = json.loads(original.read("request.json").decode("utf-8"))
        result = import_external_media_zip(
            args.input_zip, args.repository_root, expected_request=request,
            expected_project_id=args.project_id,
        )
    except (OSError, ValueError, TypeError, KeyError, zipfile.BadZipFile,
            UnicodeDecodeError, json.JSONDecodeError) as exc:
        parser.error(str(exc))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
