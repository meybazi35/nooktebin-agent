import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
from video_qc_gate import CATEGORIES, REQUIRED_PACKS, evaluate

def good_manifest():
    return {
        "reviewer": "human-reviewer",
        "evidence": {
            "full_video_reviewed": True,
            "all_shots_and_transitions_reviewed": True,
            "critical_motion_frames_reviewed": True,
            "full_audio_track_reviewed": True,
            "knowledge_packs_checked": True,
        },
        "knowledge_packs_checked": sorted(REQUIRED_PACKS),
        "category_scores": {key: value for key, value in CATEGORIES.items()},
        "critical_issues": 0,
        "unresolved_major_issues": 0,
        "audio_expected": True,
    }

MEDIA = {"audio_stream_present": True}

class VideoQCGateTests(unittest.TestCase):
    def test_missing_manifest_stays_pending(self):
        status, gaps, _ = evaluate(None, MEDIA)
        self.assertEqual(status, "REVIEW_PENDING")
        self.assertTrue(gaps)

    def test_missing_evidence_stays_pending(self):
        manifest = good_manifest()
        manifest["evidence"]["full_audio_track_reviewed"] = False
        status, gaps, _ = evaluate(manifest, MEDIA)
        self.assertEqual(status, "REVIEW_PENDING")
        self.assertTrue(gaps)

    def test_subthreshold_score_requires_revision(self):
        manifest = good_manifest()
        manifest["category_scores"]["sound"] = 8
        status, _, issues = evaluate(manifest, MEDIA)
        self.assertEqual(status, "REVISION_REQUIRED")
        self.assertTrue(issues)

    def test_only_complete_review_can_approve(self):
        self.assertEqual(evaluate(good_manifest(), MEDIA)[0], "APPROVED_FOR_DELIVERY")

    def test_critical_issue_blocks_approval(self):
        manifest = good_manifest()
        manifest["critical_issues"] = 1
        self.assertEqual(evaluate(manifest, MEDIA)[0], "REVISION_REQUIRED")

    def test_duplicate_or_unknown_knowledge_packs_stay_pending(self):
        manifest = good_manifest()
        manifest["knowledge_packs_checked"] = ["animation_principles"] * 15
        status, gaps, _ = evaluate(manifest, MEDIA)
        self.assertEqual(status, "REVIEW_PENDING")
        self.assertTrue(gaps)

    def test_boolean_score_is_not_numeric_evidence(self):
        manifest = good_manifest()
        manifest["category_scores"]["sound"] = True
        status, gaps, _ = evaluate(manifest, MEDIA)
        self.assertEqual(status, "REVIEW_PENDING")
        self.assertTrue(gaps)

    def test_invalid_issue_count_stays_pending(self):
        manifest = good_manifest()
        manifest["critical_issues"] = False
        status, gaps, _ = evaluate(manifest, MEDIA)
        self.assertEqual(status, "REVIEW_PENDING")
        self.assertTrue(gaps)

    def test_missing_required_audio_blocks_approval(self):
        status, _, issues = evaluate(good_manifest(), {"audio_stream_present": False})
        self.assertEqual(status, "REVISION_REQUIRED")
        self.assertTrue(issues)

if __name__ == "__main__":
    unittest.main()
