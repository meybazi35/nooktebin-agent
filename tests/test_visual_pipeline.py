import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from pipeline import run_pipeline
from visual_pipeline import run_visual_pipeline

class VisualPipelineTests(unittest.TestCase):
    def test_visual_agents_consume_central_script_and_produce_prompt(self):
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
        self.assertEqual(visual["outputs"][1]["payload"]["panel_count"] if "panel_count" in visual["outputs"][1]["payload"] else len(visual["outputs"][1]["payload"]["panels"]), 4)
        self.assertFalse(visual["generation"]["submitted"])

if __name__ == "__main__":
    unittest.main()
