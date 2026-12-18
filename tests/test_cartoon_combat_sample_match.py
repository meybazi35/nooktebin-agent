import importlib.util
import unittest
from pathlib import Path

SCRIPT = Path(__file__).resolve().parents[1] / "examples" / "cartoon-combat" / "generate_sample_match.py"
SPEC = importlib.util.spec_from_file_location("sample_match_generator", SCRIPT)
MODULE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(MODULE)
build_sample_package = MODULE.build_sample_package


class CartoonCombatSampleMatchTests(unittest.TestCase):
    def test_four_character_sample_passes_audit_and_export(self):
        package = build_sample_package()
        self.assertEqual(package["structural_audit"]["status"], "structurally_valid")
        self.assertEqual(package["timeline"]["shot_count"], 7)
        self.assertEqual(package["timeline"]["total_duration_seconds"], 28.0)
        self.assertEqual(package["sample_metadata"]["teams"]["team_a"], ["fire", "shadow"])
        self.assertEqual(package["sample_metadata"]["teams"]["team_b"], ["ice", "lightning"])
        self.assertGreaterEqual(len(package["sample_metadata"]["camera_coverage"]), 4)
        self.assertEqual(package["shots"][-1]["finale"]["selected_finisher"]["character"], "fire")
        self.assertTrue(all(shot["finale"]["all_characters_unharmed"] for shot in package["shots"]))
        self.assertTrue(all(shot["review"]["human_review_required"] for shot in package["shots"]))
        expected_props = {"fire": "sunflare_orb", "shadow": "echo_ribbon", "ice": "frost_prism", "lightning": "glow_loop"}
        for shot in package["shots"]:
            for character in shot["cast"]:
                self.assertEqual(character["signature_prop"]["id"], expected_props[character["archetype"]])
                self.assertTrue(character["signature_prop"]["safety"])
                self.assertTrue(character["continuity_locks"])

    def test_shots_keep_team_staging_and_continuity_chain(self):
        package = build_sample_package()
        shots = package["shots"]
        self.assertIsNone(shots[0]["continuity"]["previous_shot_id"])
        for previous, current in zip(shots, shots[1:]):
            self.assertEqual(current["continuity"]["previous_shot_id"], previous["shot_id"])
        for shot in shots:
            for character in shot["cast"]:
                expected = "left" if character["team"] == "team_a" else "right"
                self.assertEqual(character["screen_side"], expected)


if __name__ == "__main__":
    unittest.main()
