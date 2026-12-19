import tempfile, unittest
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/"tools"))
from video_qc_gate import CATEGORIES, evaluate

def good_manifest():
    return {"reviewer":"human-reviewer","evidence":{
        "full_video_reviewed":True,"all_shots_and_transitions_reviewed":True,
        "critical_motion_frames_reviewed":True,"full_audio_track_reviewed":True,
        "knowledge_packs_checked":True},
        "knowledge_packs_checked":[str(i) for i in range(15)],
        "category_scores":{k:v for k,v in CATEGORIES.items()},
        "critical_issues":0,"unresolved_major_issues":0}

MEDIA={"audio_stream_present":True}
class VideoQCGateTests(unittest.TestCase):
    def test_missing_manifest_stays_pending(self):
        status,gaps,issues=evaluate(None,MEDIA)
        self.assertEqual(status,"REVIEW_PENDING")
        self.assertTrue(gaps)
    def test_missing_evidence_stays_pending(self):
        m=good_manifest(); m["evidence"]["full_audio_track_reviewed"]=False
        status,gaps,_=evaluate(m,MEDIA)
        self.assertEqual(status,"REVIEW_PENDING")
        self.assertTrue(gaps)
    def test_subthreshold_score_requires_revision(self):
        m=good_manifest(); m["category_scores"]["sound"]=8
        status,_,issues=evaluate(m,MEDIA)
        self.assertEqual(status,"REVISION_REQUIRED")
        self.assertTrue(issues)
    def test_only_complete_review_can_approve(self):
        self.assertEqual(evaluate(good_manifest(),MEDIA)[0],"APPROVED_FOR_DELIVERY")
    def test_critical_issue_blocks_approval(self):
        m=good_manifest(); m["critical_issues"]=1
        self.assertEqual(evaluate(m,MEDIA)[0],"REVISION_REQUIRED")
if __name__=="__main__": unittest.main()
