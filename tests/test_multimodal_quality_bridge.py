import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from multimodal_quality_bridge import from_visual_qc, from_structured_media_review


class MultimodalQualityBridgeTests(unittest.TestCase):
    def test_visual_qc_maps_checks_to_pending_rubric_review(self):
        qc = {
            "status": "reviewed",
            "semantic_review": {
                "score": 92, "decision": "pass", "issues": [],
                "checks": [
                    {"name": "character continuity", "status": "pass"},
                    {"name": "shot variety and camera angles", "status": "issue"},
                    {"name": "panel layout", "status": "pass"},
                    {"name": "story narrative", "status": "uncertain"},
                ],
            },
        }
        review = from_visual_qc("visual-storyboard", qc, "Noktebin", "img-1")
        self.assertEqual(review["source"], "vision_model")
        self.assertFalse(review["human_approved"])
        self.assertEqual(review["status"], "pending_human_review")
        self.assertEqual(review["scores"]["continuity"], 5)
        self.assertEqual(review["scores"]["shot_variety"], 2)
        self.assertEqual(review["scores"]["narrative_clarity"], 3)

    def test_pending_visual_result_cannot_be_mistaken_for_semantic_pass(self):
        with self.assertRaises(ValueError):
            from_visual_qc("visual-storyboard", {
                "status": "pending_vision_model", "semantic_review": None
            })

    def test_audio_report_requires_explicit_criterion_scores(self):
        with self.assertRaises(ValueError):
            from_structured_media_review("audio-director", "audio", {"score": 99})
        review = from_structured_media_review(
            "audio-director", "audio",
            {"criterion_scores": {"cue_timing": 4, "mixing_clarity": 3}},
            "MeelliToon", "audio-2",
        )
        self.assertEqual(review["source"], "audio_model")
        self.assertEqual(review["status"], "pending_human_review")
        self.assertEqual(review["scores"]["cue_timing"], 4.0)

    def test_video_review_rejects_unknown_criteria(self):
        with self.assertRaises(ValueError):
            from_structured_media_review(
                "visual-storyboard", "video",
                {"criterion_scores": {"frame_rate": 5}},
            )


if __name__ == "__main__":
    unittest.main()
