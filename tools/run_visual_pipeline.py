"""CLI: python tools/run_visual_pipeline.py editorial.json visual.json prompt.txt"""
import sys
from visual_pipeline import write_visual_artifacts
def main():
    if len(sys.argv) != 4:
        raise SystemExit("Usage: python tools/run_visual_pipeline.py editorial.json visual.json prompt.txt")
    result = write_visual_artifacts(sys.argv[1], sys.argv[2], sys.argv[3])
    print("Visual agents completed:", ", ".join(result["visual_agent_order"]))
if __name__ == "__main__":
    main()
