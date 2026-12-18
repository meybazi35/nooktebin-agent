import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from knowledge_governance import (
    build_knowledge_pack, create_knowledge_receipt,
    validate_knowledge_receipt, attach_knowledge_receipt,
    audit_pipeline,
)

class KnowledgeGovernanceTests(unittest.TestCase):
    def test_visual_agent_gets_all_required_domains(self):
        pack = build_knowledge_pack("visual-art-director", "Noktebin")
        self.assertEqual(set(pack["domains"]), {"visual_style","camera","action_motion","character_performance"})
        self.assertTrue(all(pack["domain_versions"].values()))

    def test_audio_agent_gets_project_specific_audio_profile(self):
        pack = build_knowledge_pack("audio-director", "MeelliToon")
        self.assertIn("audio", pack["domains"])
        self.assertIn("no generated background music", pack["domains"]["audio"]["project_profile"]["music"])

    def test_missing_domain_blocks_receipt(self):
        pack = {"domains": {"camera": {}}, "domain_versions": {"camera": "1.0"}}
        receipt = create_knowledge_receipt("visual-storyboard", pack)
        self.assertEqual(receipt["status"], "blocked")
        self.assertFalse(validate_knowledge_receipt("visual-storyboard", receipt)["passed"])

    def test_valid_receipt_passes_structural_gate(self):
        pack = build_knowledge_pack("audio-director", "Noktebin")
        receipt = create_knowledge_receipt("audio-director", pack, ["voice", "sfx", "mixing"])
        self.assertTrue(validate_knowledge_receipt("audio-director", receipt)["passed"])

    def test_pipeline_audit_blocks_unreceipted_agent(self):
        result = audit_pipeline([{"agent":"audio-director","payload":{}}])
        self.assertEqual(result["status"], "blocked")

    def test_attach_receipt_marks_output_reviewable(self):
        pack = build_knowledge_pack("audio-director", "Noktebin")
        result = attach_knowledge_receipt("audio-director", {"agent":"audio-director","payload":{}}, pack)
        self.assertTrue(result["knowledge_gate"]["passed"])
        self.assertTrue(result["requires_human_review"])

if __name__ == "__main__":
    unittest.main()
