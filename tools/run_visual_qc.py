"""Usage: python tools/run_visual_qc.py IMAGE STORYBOARD_JSON [STYLE_PROFILE_JSON]"""
import json,sys
from pathlib import Path
from visual_agents.visual_qc import review_image

def main():
    if len(sys.argv) not in (3,4):
        raise SystemExit(__doc__)
    storyboard=json.loads(Path(sys.argv[2]).read_text(encoding="utf-8"))
    style=json.loads(Path(sys.argv[3]).read_text(encoding="utf-8")) if len(sys.argv)==4 else None
    report=review_image(sys.argv[1],storyboard,style)
    print(json.dumps(report,ensure_ascii=False,indent=2))
    if report["status"]=="reviewed" and report["semantic_review"]["decision"]=="revise":
        raise SystemExit(2)
if __name__=="__main__": main()
