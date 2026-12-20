import json
import tempfile
import unittest
import sys
from pathlib import Path
from unittest.mock import patch

from tools.media_intake import build_package, main


class MediaIntakeCliTests(unittest.TestCase):
    @patch("tools.media_intake.download_candidate")
    @patch("tools.media_intake.search_commons")
    def test_builds_zip_with_manifest_and_summary(self, search, download):
        search.return_value = [{
            "title": "File:sample.jpg",
            "download_url": "https://upload.wikimedia.org/sample.jpg",
            "license": "CC BY 4.0",
        }]

        def fake_download(candidate, assets_dir):
            assets_dir.mkdir(parents=True, exist_ok=True)
            (assets_dir / "sample.jpg").write_bytes(b"sample")
            (assets_dir / "media-manifest.json").write_text("[]", encoding="utf-8")
            return {"local_file": "sample.jpg"}

        download.side_effect = fake_download
        with tempfile.TemporaryDirectory() as temp:
            summary = build_package("sample subject", Path(temp), limit=1)
            package = Path(temp) / "media-package.zip"
            self.assertTrue(package.exists())
            self.assertEqual(summary["assets_downloaded"], 1)

    @patch("tools.media_intake.download_candidate")
    @patch("tools.media_intake.search_commons")
    def test_reports_download_failures_without_losing_summary(self, search, download):
        from core.media_acquisition import MediaAcquisitionError
        search.return_value = [{"title": "File:bad.jpg"}]
        download.side_effect = MediaAcquisitionError("blocked")
        with tempfile.TemporaryDirectory() as temp:
            summary = build_package("test", Path(temp), limit=1)
            self.assertEqual(summary["assets_downloaded"], 0)
            self.assertEqual(summary["failures"][0]["reason"], "blocked")

    @patch("tools.media_intake.download_candidate")
    @patch("tools.media_intake.search_commons")
    def test_scene_plan_creates_separate_scene_folders(self, search, download):
        search.side_effect = [
            [{"title": "File:opening.jpg"}],
            [{"title": "File:detail.jpg"}],
        ]

        def fake_download(candidate, assets_dir):
            assets_dir.mkdir(parents=True, exist_ok=True)
            name = candidate["title"].split(":")[1]
            (assets_dir / name).write_bytes(b"image")
            return {"local_file": name, "source_page": "https://commons.wikimedia.org/example"}

        download.side_effect = fake_download
        plan = [
            {"scene_id": "01-opening", "query": "opening exterior"},
            {"scene_id": "02-detail", "query": "technical closeup"},
        ]
        with tempfile.TemporaryDirectory() as temp:
            summary = build_package("", Path(temp), limit=1, scene_plan=plan)
            self.assertEqual(summary["mode"], "scene_plan")
            self.assertEqual(summary["scene_count"], 2)
            self.assertEqual(summary["assets_downloaded"], 2)
            self.assertTrue((Path(temp) / "scenes/01-opening/assets/opening.jpg").exists())
            self.assertTrue((Path(temp) / "scenes/02-detail/assets/detail.jpg").exists())
            self.assertTrue((Path(temp) / "media-package.zip").exists())
            self.assertEqual([x["scene_id"] for x in summary["manifest"]],
                             ["01-opening", "02-detail"])


    @patch("tools.media_intake.build_package")
    @patch("tools.media_intake.scene_plan_from_approved_discovery_data")
    def test_cli_accepts_approved_discovery_json(self, convert, package):
        convert.return_value = [{"scene_id": "01", "query": "opening scene"}]
        package.return_value = {"assets_downloaded": 0}
        with tempfile.TemporaryDirectory() as temp:
            brief = Path(temp) / "brief.json"
            brief.write_text(json.dumps({
                "status": "discovery_complete",
                "user_approved": True,
                "scene_media_requirements": [{"scene_id": "01", "query": "opening scene"}],
            }), encoding="utf-8")
            with patch.object(sys, "argv", [
                "media_intake.py", "--approved-discovery", str(brief),
                "--output", str(Path(temp) / "out"),
            ]):
                self.assertEqual(main(), 0)
        convert.assert_called_once()
        package.assert_called_once()

    def test_scene_plan_rejects_empty_plan(self):
        with tempfile.TemporaryDirectory() as temp:
            with self.assertRaises(ValueError):
                build_package("", Path(temp), scene_plan=[])


if __name__ == "__main__":
    unittest.main()
