import json
import os
import tempfile
import unittest
from unittest.mock import patch
from pathlib import Path
import sys
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/"tools"))
from visual_agents.visual_qc import review_image

class VisualQCTests(unittest.TestCase):
    def test_without_provider_returns_pending_not_false_pass(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"board.png"; p.write_bytes(b"fake png bytes")
            with patch.dict(os.environ,{"NOKTEBIN_LLM_API_KEY":"","NOKTEBIN_LLM_MODEL":""},clear=False):
                result=review_image(p,{"panels":[1,2,3,4]})
        self.assertEqual(result["status"],"pending_vision_model")
        self.assertIsNone(result["semantic_review"])
        self.assertTrue(result["requires_human_review"])

    def test_text_model_alone_does_not_trigger_paid_image_review(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"board.png"; p.write_bytes(b"fake png bytes")
            env={"NOKTEBIN_LLM_API_KEY":"test-only","NOKTEBIN_LLM_MODEL":"text-only",
                 "NOKTEBIN_VISION_MODEL":"","NOKTEBIN_LLM_BASE_URL":"https://example.invalid/v1"}
            with patch.dict(os.environ,env),patch("visual_agents.visual_qc.urlopen") as call:
                result=review_image(p,{})
        call.assert_not_called()
        self.assertEqual(result["status"],"pending_vision_model")

    def test_unsupported_format_is_rejected(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"board.gif"; p.write_bytes(b"GIF89a")
            with self.assertRaises(ValueError): review_image(p,{})

    def test_valid_vision_report_is_returned(self):
        report={"score":91,"decision":"pass","checks":[{"name":"layout","status":"pass","evidence":"four panels"}],
                "issues":[],"revision_brief":""}
        response={"choices":[{"message":{"content":json.dumps(report)}}]}
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self,*args): return False
            def read(self): return json.dumps(response).encode()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"board.png"; p.write_bytes(b"fake png bytes")
            env={"NOKTEBIN_LLM_API_KEY":"test-only","NOKTEBIN_LLM_MODEL":"text-test","NOKTEBIN_VISION_MODEL":"vision-test",
                 "NOKTEBIN_LLM_BASE_URL":"https://example.invalid/v1"}
            with patch.dict(os.environ,env),patch("visual_agents.visual_qc.urlopen",return_value=FakeResponse()):
                result=review_image(p,{"panels":[1,2,3,4]})
        self.assertEqual(result["status"],"reviewed")
        self.assertEqual(result["semantic_review"]["score"],91)
        self.assertTrue(result["requires_human_review"])

    def test_pass_with_issues_is_rejected(self):
        report={"score":95,"decision":"pass","checks":[],"issues":["text unclear"],"revision_brief":"fix text"}
        response={"choices":[{"message":{"content":json.dumps(report)}}]}
        class FakeResponse:
            def __enter__(self): return self
            def __exit__(self,*args): return False
            def read(self): return json.dumps(response).encode()
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"board.png"; p.write_bytes(b"x")
            env={"NOKTEBIN_LLM_API_KEY":"test-only","NOKTEBIN_LLM_MODEL":"text-test","NOKTEBIN_VISION_MODEL":"vision-test",
                 "NOKTEBIN_LLM_BASE_URL":"https://example.invalid/v1"}
            with patch.dict(os.environ,env),patch("visual_agents.visual_qc.urlopen",return_value=FakeResponse()):
                with self.assertRaises(RuntimeError): review_image(p,{})
if __name__=="__main__": unittest.main()
