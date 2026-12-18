import unittest
from pathlib import Path
import sys
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools" / "visual_agents"))
sys.path.insert(0, str(ROOT / "tools" / "audio_agents"))
from visual_agents.art_direction import run as run_art
from audio_director import run as run_audio
from knowledge_governance import audit_pipeline

class AgentKnowledgeIntegrationTests(unittest.TestCase):
    def test_art_director_receives_and_acknowledges_pack(self):
        result = run_art({"brief":{"project":"Noktebin","topic":"test"}})
        self.assertEqual(result["knowledge_receipt"]["status"], "acknowledged")
        self.assertIn("camera", result["payload"]["knowledge_pack"]["domains"])
        self.assertTrue(result["knowledge_gate"]["passed"])

    def test_audio_director_receives_and_acknowledges_pack(self):
        result = run_audio({"project":"MeelliToon","scenes":[]})
        self.assertEqual(result["knowledge_receipt"]["status"], "acknowledged")
        self.assertIn("audio", result["payload"]["knowledge_pack"]["domains"])
        self.assertTrue(result["knowledge_gate"]["passed"])

    def test_pipeline_audit_passes_integrated_agent_outputs(self):
        outputs = [
            run_art({"brief":{"project":"Noktebin"}}),
            run_audio({"project":"Noktebin","scenes":[]}),
        ]
        audit = audit_pipeline(outputs)
        self.assertTrue(audit["passed"], audit["agent_audits"])

if __name__ == "__main__":
    unittest.main()
