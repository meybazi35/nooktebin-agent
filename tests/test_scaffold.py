import unittest
from pathlib import Path


class ScaffoldTests(unittest.TestCase):
    def test_all_eleven_skill_guides_exist(self):
        root = Path(__file__).resolve().parents[1]
        names = [
            "yt-script", "yt-package", "yt-edit", "yt-comment", "yt-plan",
            "yt-viral", "yt-retention", "yt-shorts", "yt-seo",
            "yt-chapters", "yt-audit",
        ]
        for name in names:
            with self.subTest(skill=name):
                self.assertTrue((root / "skills" / name / "SKILL.md").is_file())


if __name__ == "__main__":
    unittest.main()
