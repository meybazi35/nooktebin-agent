import unittest

from core.media_delivery import (
    media_delivery_after_central_failure,
    media_delivery_choices,
    select_media_delivery,
)
from core.media_gateway import MediaGatewayError


def approved_production():
    return {
        "project_id": "project-alpha",
        "script_approved": True,
        "script": {
            "title": "Approved production",
            "scenes": [
                {"scene_id": "opening", "visual_description": "Wide establishing shot"},
            ],
        },
        "character_bibles": {"lead": {"appearance": "Green jacket"}},
        "scene_media_requirements": [
            {"scene_id": "opening", "query": "wide establishing image", "visual_purpose": "Opening"}
        ],
    }


class MediaDeliveryChoiceTests(unittest.TestCase):
    def test_choice_is_not_available_before_script_and_bibles_are_approved(self):
        data = approved_production()
        data["script_approved"] = False
        with self.assertRaises(MediaGatewayError):
            media_delivery_choices(data)
        data = approved_production()
        data["character_bibles"] = {}
        with self.assertRaises(MediaGatewayError):
            media_delivery_choices(data)

    def test_both_paths_are_present_and_no_default_is_selected(self):
        result = media_delivery_choices(approved_production())
        self.assertEqual(result["status"], "awaiting_user_media_source_choice")
        self.assertEqual(
            [item["id"] for item in result["choices"]],
            ["central_internet", "external_zip"],
        )
        self.assertIsNone(result["default_choice"])
        self.assertTrue(result["user_choice_required"])
        self.assertTrue(all(item["eligible"] for item in result["choices"]))

    def test_external_path_works_without_central_internet_plan(self):
        data = approved_production()
        data["scene_media_requirements"] = []
        result = media_delivery_choices(data)
        self.assertFalse(result["choices"][0]["eligible"])
        self.assertTrue(result["choices"][1]["eligible"])
        selected = select_media_delivery(data, "external_zip")
        self.assertEqual(selected["status"], "external_zip_selected")

    def test_central_choice_returns_only_explicit_scene_queries(self):
        result = select_media_delivery(approved_production(), "central_internet")
        self.assertEqual(result["status"], "central_intake_selected")
        self.assertEqual(result["scene_plan"][0]["query"], "wide establishing image")

    def test_central_failure_offers_external_zip_without_auto_switching(self):
        result = media_delivery_after_central_failure(
            approved_production(),
            {"reason": "network_unavailable", "downloaded": 0},
        )
        self.assertEqual(result["status"], "central_intake_failed")
        self.assertTrue(result["fallback_choice"]["eligible"])
        self.assertTrue(result["user_choice_required"])
        self.assertFalse(result["automatic_fallback"])
        self.assertEqual(result["fallback_choice"]["id"], "external_zip")

    def test_invalid_or_unavailable_choice_is_rejected(self):
        data = approved_production()
        data["scene_media_requirements"] = []
        with self.assertRaises(MediaGatewayError):
            select_media_delivery(data, "central_internet")
        with self.assertRaises(MediaGatewayError):
            select_media_delivery(approved_production(), "automatic")


if __name__ == "__main__":
    unittest.main()
