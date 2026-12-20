import unittest

from core.discovery import (
    SPECIALIST_ROLES,
    approve_discovery,
    build_discovery_brief,
)


class DiscoveryTests(unittest.TestCase):
    def complete_answers(self):
        return {
            "purpose": "Explain a topic accurately",
            "audience": "General viewers",
            "hook": "A clear opening question",
            "central_question": "What does the evidence show?",
            "tone": "Calm documentary",
            "visual_style": "Realistic editorial",
        }

    def test_all_eight_roles_are_registered(self):
        self.assertEqual(len(SPECIALIST_ROLES), 8)

    def test_incomplete_brief_keeps_script_locked(self):
        brief = build_discovery_brief("project-a", "topic", [])
        self.assertEqual(brief.status, "discovery_incomplete")
        self.assertFalse(brief.script_unlocked)
        with self.assertRaises(ValueError):
            approve_discovery(brief, True)

    def test_complete_brief_requires_explicit_approval(self):
        brief = build_discovery_brief(
            "project-a", "topic",
            [{"role": "researcher", "source_plan": ["Official documentation"]}],
            known_answers=self.complete_answers(),
        )
        self.assertEqual(brief.status, "discovery_complete")
        self.assertFalse(brief.script_unlocked)
        approve_discovery(brief, True)
        self.assertTrue(brief.script_unlocked)

    def test_contributions_are_deduplicated(self):
        brief = build_discovery_brief(
            "project-a", "topic",
            [
                {"role": "researcher", "research_scope": ["Verify claim", "Compare models"]},
                {"role": "skeptical_viewer", "research_scope": ["verify claim", "Check counterexamples"]},
            ],
            known_answers=self.complete_answers(),
        )
        self.assertEqual(
            brief.research_scope,
            ["Verify claim", "Compare models", "Check counterexamples"],
        )

    def test_user_constraints_are_preserved(self):
        brief = build_discovery_brief(
            "meellitoon", "story",
            [], known_answers=self.complete_answers(),
            user_constraints=["Do not change the story", "No background music"],
        )
        self.assertIn("Do not change the story", brief.user_constraints)
        self.assertIn("No background music", brief.user_constraints)


    def test_scene_media_requirements_are_preserved_and_deduplicated(self):
        requirements = [
            {"scene_id": "01-opening", "query": "city skyline", "visual_purpose": "Establish location"}
        ]
        brief = build_discovery_brief(
            "project-a", "topic",
            [
                {"role": "art_director", "scene_media_requirements": requirements},
                {"role": "director_of_photography", "scene_media_requirements": requirements},
            ],
            known_answers=self.complete_answers(),
        )
        self.assertEqual(len(brief.scene_media_requirements), 1)
        self.assertEqual(brief.scene_media_requirements[0]["query"], "city skyline")


    def test_researcher_findings_keep_source_provenance_and_review_gate(self):
        brief = build_discovery_brief(
            "project-a", "topic",
            [
                {
                    "role": "researcher",
                    "research_findings": [
                        {
                            "claim": "Claim requiring verification",
                            "source_url": "https://example.org/source",
                            "source_title": "Primary source",
                        },
                        {"claim": "Unsupported claim"},
                    ],
                },
                {
                    "role": "scriptwriter",
                    "research_findings": [
                        {"claim": "Must not be treated as researcher evidence"}
                    ],
                },
            ],
            known_answers=self.complete_answers(),
        )
        self.assertEqual(len(brief.research_findings), 2)
        self.assertEqual(brief.research_findings[0]["review_status"], "pending_human_review")
        self.assertEqual(brief.research_findings[1]["review_status"], "needs_source")

    def test_invalid_identity_is_rejected(self):
        with self.assertRaises(ValueError):
            build_discovery_brief("", "topic", [])
        with self.assertRaises(ValueError):
            build_discovery_brief("project-a", " ", [])


if __name__ == "__main__":
    unittest.main()
