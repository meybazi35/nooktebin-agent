"""CLI: python tools/run_pipeline.py brief.json [output.json]"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from pipeline import run_pipeline

def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit("Usage: python tools/run_pipeline.py brief.json [output.json]")
    brief_path = Path(sys.argv[1])
    brief = json.loads(brief_path.read_text(encoding="utf-8"))
    result = run_pipeline(brief)
    rendered = json.dumps(result, ensure_ascii=False, indent=2)
    if len(sys.argv) == 3:
        Path(sys.argv[2]).write_text(rendered + "\n", encoding="utf-8")
    else:
        print(rendered)

if __name__ == "__main__":
    main()
