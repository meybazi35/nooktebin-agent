"""Run a dynamic Noktebin studio session.

Usage: python tools/run_studio.py "موضوع ویدئو" [duration_seconds]
Set NOKTEBIN_LLM_API_KEY and NOKTEBIN_LLM_MODEL to enable model-backed discussion.
"""
import json
import sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from studio import StudioEngine


def main():
    if len(sys.argv) not in (2, 3):
        raise SystemExit('Usage: python tools/run_studio.py "topic" [duration_seconds]')
    topic = sys.argv[1]
    duration = int(sys.argv[2]) if len(sys.argv) == 3 else 15
    engine = StudioEngine()
    try:
        from studio.langgraph_runtime import run_with_langgraph
        result = run_with_langgraph(engine, topic, duration)
        result = result.get("result", result)
        runtime = "langgraph"
    except RuntimeError as exc:
        if "Install requirements-agent-runtime" not in str(exc):
            raise
        project_id = engine.create_project(topic, duration)
        result = engine.deliberate(project_id)
        runtime = "native-fallback"
    result["runtime"] = runtime
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
