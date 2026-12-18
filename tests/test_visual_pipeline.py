import unittest
from unittest.mock import patch
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pipeline import run_pipeline
from visual_pipeline import run_visual_pipeline
from visual_intelligence import get_style_profile, normalize_project

class VisualPipelineTests(unittest.TestCase):
    def test_project_profiles_are_selected_from_shared_vie(self):
        self.assertEqual(normalize_project("MeelliToon"), "meellitoon")
        self.assertEqual(get_style_profile("MeelliToon")["project"], "MeelliToon")
        self.assertEqual(get_style_profile("Noktebin")["project"], "Noktebin")

    def test_visual_pipeline_consumes_editorial_script_and_vie_profile(self):
        editorial = {
            "project": "MeelliToon",
            "topic": "A short educational cartoon",
            "outputs": [{
                "agent": "yt-script",
                "payload": {
                    "shot_list": [
                        {"time":"0-3s","visual":"A curious fox looks up","camera":"wide"},
                        {"time":"3-6s","visual":"The fox asks a question","camera":"medium"},
                        {"time":"6-9s","visual":"An owl explains","camera":"close"},
                        {"time":"9-12s","visual":"Friends celebrate","camera":"wide"}
                    ],
                    "script_text": []
                }
            }]
        }
        result = run_visual_pipeline(editorial)
        art = result["outputs"][0]["payload"]
        self.assertEqual(art["style_profile"]["project"], "MeelliToon")
        self.assertEqual(art["vie"]["schema_version"], "1.0")
        self.assertIn("meellitoon", art["vie"]["available_profiles"])
        self.assertEqual(len(result["outputs"][1]["payload"]["panels"]), 4)
        self.assertIn("official MeelliToon logo", art["style_profile"]["continuity"][1])

    def test_custom_profile_override_is_validated(self):
        with self.assertRaises(ValueError):
            get_style_profile("Noktebin", {"identity":"incomplete"})

    def test_visual_pipeline_uses_constrained_model_refinement_when_enabled(self):
        editorial = {
            "project": "MeelliToon", "topic": "Test",
            "outputs": [{"agent": "yt-script", "payload": {
                "shot_list": [
                    {"time": f"{i*3}-{(i+1)*3}s", "visual": f"Beat {i+1}", "camera": "wide"}
                    for i in range(4)
                ], "script_text": []
            }}]
        }

        def fake_model(agent, topic, inputs, draft):
            revised = dict(draft)
            if agent == "visual-art-director":
                revised["creative_direction"] = "Warm storybook lighting"
            elif agent == "visual-storyboard":
                revised["panels"] = [dict(p, visual_notes="Keep character silhouette clear")
                                     for p in draft["panels"]]
            elif agent == "visual-prompt-builder":
                revised["prompt"] = draft["prompt"] + "\n\nAdditional production note: stable character proportions."
            return revised

        with patch("visual_pipeline.is_enabled", return_value=True), \
             patch("visual_pipeline.enhance_visual_draft", side_effect=fake_model):
            result = run_visual_pipeline(editorial)
        self.assertEqual(result["visual_execution"]["model_assisted_agents"], 3)
        self.assertEqual(result["outputs"][0]["payload"]["creative_direction"], "Warm storybook lighting")
        self.assertIn("visual_notes", result["outputs"][1]["payload"]["panels"][0])
        self.assertIn("Additional production note", result["outputs"][2]["payload"]["prompt"])

    def test_invalid_model_storyboard_is_rejected_and_baseline_survives(self):
        editorial = {
            "project": "Noktebin", "topic": "Test",
            "outputs": [{"agent": "yt-script", "payload": {
                "shot_list": [
                    {"time": f"{i*3}-{(i+1)*3}s", "visual": f"Beat {i+1}", "camera": "wide"}
                    for i in range(4)
                ], "script_text": []
            }}]
        }

        def fake_model(agent, topic, inputs, draft):
            if agent == "visual-storyboard":
                return dict(draft, panels=draft["panels"][:-1])
            return draft

        with patch("visual_pipeline.is_enabled", return_value=True), \
             patch("visual_pipeline.enhance_visual_draft", side_effect=fake_model):
            result = run_visual_pipeline(editorial)
        storyboard = result["outputs"][1]
        self.assertEqual(len(storyboard["payload"]["panels"]), 4)
        self.assertEqual(storyboard["execution"]["mode"], "deterministic_fallback")
        self.assertTrue(any("four-panel" in warning for warning in storyboard["warnings"]))

    def test_visual_pipeline_marks_no_key_as_deterministic_fallback(self):
        editorial = {
            "project": "Noktebin", "topic": "Test",
            "outputs": [{"agent": "yt-script", "payload": {
                "shot_list": [
                    {"time": f"{i*3}-{(i+1)*3}s", "visual": f"Beat {i+1}", "camera": "wide"}
                    for i in range(4)
                ], "script_text": []
            }}]
        }
        with patch("visual_pipeline.is_enabled", return_value=False):
            result = run_visual_pipeline(editorial)
        self.assertEqual(result["visual_execution"]["model_assisted_agents"], 0)
        self.assertTrue(all(x["execution"]["mode"] == "deterministic_fallback"
                            for x in result["outputs"]))

    def test_existing_noktebin_editorial_handoff_still_works(self):
        brief = {"project":"Noktebin","topic":"ساخت ویدئوی تبلیغاتی ۱۲ ثانیه‌ای برای معرفی صفحه نکته‌بین و ترغیب مخاطب به دنبال‌کردن آن",
                 "duration_seconds":12,"takeaway":"قبل از باور، بررسی کن.","sources":[],"keywords":[],"metrics":{}}
        editorial = run_pipeline(brief)
        visual = run_visual_pipeline(editorial)
        self.assertEqual(len(visual["outputs"]), 3)
        self.assertEqual(visual["visual_agent_order"], ["visual-art-director","visual-storyboard","visual-prompt-builder"])
        prompt = visual["outputs"][-1]["payload"]["prompt"]
        self.assertIn("هرچی وایرال شد، حتماً درسته؟", prompt)
        self.assertIn("قبل از باورش، مکث کن و بررسی کن.", prompt)
        self.assertIn("نکته‌بین رو دنبال کن.", prompt)
        self.assertEqual(len(visual["outputs"][1]["payload"]["panels"]), 4)
        self.assertFalse(visual["generation"]["submitted"])

if __name__ == "__main__":
    unittest.main()
