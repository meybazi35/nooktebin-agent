import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


class MediaWorkflowContractTests(unittest.TestCase):
    def test_manual_workflow_is_phone_triggerable_and_bounded(self):
        path = ROOT / ".github" / "workflows" / "free-media-intake.yml"
        workflow = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        self.assertIn("workflow_dispatch", workflow["on"])
        inputs = workflow["on"]["workflow_dispatch"]["inputs"]
        self.assertIn("query", inputs)
        self.assertEqual(inputs["query"]["required"], "true")
        self.assertIn("limit", inputs)
        self.assertEqual(inputs["limit"]["default"], "5")
        self.assertIn("permissions", workflow)
        self.assertEqual(workflow["permissions"]["contents"], "read")

    def test_workflow_does_not_require_secrets_or_paid_api_keys(self):
        text = (ROOT / ".github" / "workflows" / "free-media-intake.yml").read_text(encoding="utf-8")
        self.assertNotIn("secrets.", text)
        self.assertIn("python tools/media_intake.py", text)
        self.assertIn("actions/upload-artifact@v4", text)


if __name__ == "__main__":
    unittest.main()
