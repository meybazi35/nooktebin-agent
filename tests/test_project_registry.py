import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from project_registry import (
    UnknownProjectError,
    list_projects,
    require_implemented_pipeline,
    resolve_project,
)


class ProjectRegistryTests(unittest.TestCase):
    def test_persian_and_english_aliases_resolve_to_same_project(self):
        self.assertEqual(resolve_project("نکته‌بین")["project_id"], "noktebin")
        self.assertEqual(resolve_project("Nooktebin")["project_id"], "noktebin")
        self.assertEqual(resolve_project("میلی‌تون")["project_id"], "meellitoon")
        self.assertEqual(resolve_project("MeelliToon")["project_id"], "meellitoon")

    def test_projects_keep_separate_asset_and_data_roots(self):
        profiles = {item["project_id"]: item for item in list_projects()}
        self.assertEqual(profiles["noktebin"]["assets_root"], "assets/noktebin/")
        self.assertEqual(profiles["meellitoon"]["assets_root"], "assets/meellitoon/")
        self.assertNotEqual(profiles["noktebin"]["data_root"], profiles["meellitoon"]["data_root"])

    def test_meellitoon_does_not_fall_through_to_noktebin_pipeline(self):
        with self.assertRaises(NotImplementedError):
            require_implemented_pipeline("MeelliToon")
        self.assertEqual(require_implemented_pipeline("Noktebin")["project_id"], "noktebin")

    def test_unknown_and_empty_projects_fail_closed(self):
        for value in ("", "other-brand", None):
            with self.subTest(value=value), self.assertRaises(UnknownProjectError):
                resolve_project(value)


if __name__ == "__main__":
    unittest.main()
