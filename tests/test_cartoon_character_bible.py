import unittest

from tools.cartoon_character_bible import (
    CHARACTERS, MAGIC_PROPS, GLOBAL_VISUAL_LOCKS,
    get_character_bible, build_character_sheet_prompts,
)


class CartoonCharacterBibleTests(unittest.TestCase):
    def test_four_original_characters_have_unique_safe_props(self):
        self.assertEqual(set(CHARACTERS), {"fire", "ice", "shadow", "lightning"})
        prop_ids = [item["signature_prop"] for item in CHARACTERS.values()]
        self.assertEqual(len(set(prop_ids)), 4)
        for key, character in CHARACTERS.items():
            prop = MAGIC_PROPS[character["signature_prop"]]
            self.assertEqual(prop["owner"], key)
            self.assertTrue(prop["safety"])
        self.assertTrue(any("no blades" in rule for rule in GLOBAL_VISUAL_LOCKS))

    def test_character_sheet_prompts_are_complete_and_locked(self):
        prompts = build_character_sheet_prompts("noktebin")
        self.assertEqual(len(prompts), 4)
        for key, prompt in prompts.items():
            self.assertIn(CHARACTERS[key]["name"], prompt["positive_prompt"])
            self.assertTrue(prompt["negative_prompt"])
            self.assertTrue(prompt["continuity_locks"])
            self.assertTrue(prompt["human_review_required"])

    def test_bible_is_returned_as_copy(self):
        bible = get_character_bible()
        bible["characters"]["fire"]["name"] = "changed"
        self.assertEqual(CHARACTERS["fire"]["name"], "Ember")

    def test_invalid_project_rejected(self):
        with self.assertRaises(ValueError):
            build_character_sheet_prompts("unknown")


if __name__ == "__main__":
    unittest.main()
