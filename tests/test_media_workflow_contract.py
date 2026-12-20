import unittest
from pathlib import Path

import yaml


ROOT = Path(__file__).resolve().parents[1]


class MediaWorkflowContractTests(unittest.TestCase):
    def test_manual_workflow_supports_single_query_and_scene_plan(self):
        path = ROOT / ".github" / "workflows" / "free-media-intake.yml"
        workflow = yaml.load(path.read_text(encoding="utf-8"), Loader=yaml.BaseLoader)
        self.assertIn("workflow_dispatch", workflow["on"])
        inputs = workflow["on"]["workflow_dispatch"]["inputs"]
        self.assertIn("mode", inputs)
        self.assertIn("query", inputs)
        self.assertEqual(inputs["query"]["required"], "false")
        self.assertIn("scene_plan", inputs)
        self.assertEqual(inputs["scene_plan"]["required"], "false")
        self.assertIn("approved_discovery", inputs)
        self.assertEqual(inputs["approved_discovery"]["required"], "false")
        self.assertEqual(inputs["limit"]["default"], "5")
        self.assertEqual(workflow["permissions"]["contents"], "read")

    def test_workflow_does_not_require_secrets_or_paid_api_keys(self):
        text = (ROOT / ".github" / "workflows" / "free-media-intake.yml").read_text(encoding="utf-8")
        self.assertNotIn("secrets.", text)
        self.assertIn("python tools/media_intake.py --scene-plan", text)
        self.assertIn("python tools/media_intake.py --approved-discovery", text)
        self.assertIn("actions/upload-artifact@v4", text)

    def test_user_input_is_passed_through_environment_not_shell_interpolation(self):
        text = (ROOT / ".github" / "workflows" / "free-media-intake.yml").read_text(encoding="utf-8")
        self.assertIn("SCENE_PLAN_JSON: ${{ inputs.scene_plan }}", text)
        self.assertIn('os.environ["SCENE_PLAN_JSON"]', text)


if __name__ == "__main__":
    unittest.main()
