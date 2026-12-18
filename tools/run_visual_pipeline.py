"""CLI: python tools/run_visual_pipeline.py editorial.json visual.json prompt.txt [audit-events.jsonl]"""
import sys
from visual_pipeline import write_visual_artifacts
def main():
    if len(sys.argv) not in (4, 5):
        raise SystemExit("Usage: python tools/run_visual_pipeline.py editorial.json visual.json prompt.txt [audit-events.jsonl]")
    event_log = sys.argv[4] if len(sys.argv) == 5 else None
    result = write_visual_artifacts(sys.argv[1], sys.argv[2], sys.argv[3], event_log)
    print("Visual agents completed:", ", ".join(result["visual_agent_order"]))
if __name__ == "__main__":
    main()
