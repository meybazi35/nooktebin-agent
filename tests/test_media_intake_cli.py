import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.media_intake import build_package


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


if __name__ == "__main__":
    unittest.main()
