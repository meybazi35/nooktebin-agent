import json
import tempfile
import unittest
from unittest.mock import patch
from io import BytesIO

from core.media_acquisition import (
    MediaAcquisitionError,
    download_candidate,
    is_reusable_license,
    search_commons,
)


class FakeResponse(BytesIO):
    def __init__(self, data, content_type="image/jpeg"):
        super().__init__(data)
        self.headers = {"Content-Type": content_type}
    def __enter__(self):
        return self
    def __exit__(self, *args):
        self.close()


class MediaAcquisitionTests(unittest.TestCase):
    def test_license_allowlist_is_conservative(self):
        for name in ("CC0 1.0", "CC BY 4.0", "CC BY-SA 3.0", "Public domain"):
            self.assertTrue(is_reusable_license(name))
        for name in ("CC BY-NC 4.0", "CC BY-ND 4.0", "All rights reserved", ""):
            self.assertFalse(is_reusable_license(name))

    @patch("core.media_acquisition._request_json")
    def test_search_filters_unapproved_and_missing_urls(self, mock_json):
        mock_json.return_value = {"query": {"pages": [
            {"title": "File:one.jpg", "canonicalurl": "https://commons.wikimedia.org/wiki/File:one.jpg",
             "imageinfo": [{"url": "https://upload.wikimedia.org/one.jpg", "extmetadata": {
                 "LicenseShortName": {"value": "CC BY-SA 4.0"},
                 "Artist": {"value": "Example artist"},
             }}]},
            {"title": "File:two.jpg", "imageinfo": [{"url": "https://upload.wikimedia.org/two.jpg",
             "extmetadata": {"LicenseShortName": {"value": "CC BY-NC 4.0"}}}]},
            {"title": "File:three.jpg", "imageinfo": [{"url": "http://insecure.test/three.jpg",
             "extmetadata": {"LicenseShortName": {"value": "Public domain"}}}]},
        ]}}
        results = search_commons("historic building", 5)
        self.assertEqual(len(results), 1)
        self.assertEqual(results[0]["artist"], "Example artist")
        self.assertTrue(results[0]["human_review_required"])

    def test_search_validates_input(self):
        with self.assertRaises(ValueError):
            search_commons(" ")
        with self.assertRaises(ValueError):
            search_commons("topic", 21)

    def test_download_writes_manifest_and_deduplicates(self):
        candidate = {
            "source": "Wikimedia Commons",
            "source_page": "https://commons.wikimedia.org/wiki/File:sample.jpg",
            "download_url": "https://upload.wikimedia.org/sample.jpg",
            "license": "CC BY 4.0",
            "artist": "Test author",
        }
        with tempfile.TemporaryDirectory() as temp:
            with patch("core.media_acquisition.urlopen", return_value=FakeResponse(b"fake-jpeg-bytes")):
                first = download_candidate(candidate, temp)
            with patch("core.media_acquisition.urlopen", return_value=FakeResponse(b"fake-jpeg-bytes")):
                second = download_candidate(candidate, temp)
            self.assertEqual(first["sha256"], second["sha256"])
            with open(temp + "/media-manifest.json", encoding="utf-8") as handle:
                manifest = json.load(handle)
            self.assertEqual(len(manifest), 1)
            self.assertEqual(manifest[0]["artist"], "Test author")

    def test_download_rejects_non_image(self):
        candidate = {
            "download_url": "https://example.test/not-image",
            "license": "CC0 1.0",
        }
        with tempfile.TemporaryDirectory() as temp:
            with patch("core.media_acquisition.urlopen", return_value=FakeResponse(b"not image", "text/html")):
                with self.assertRaises(MediaAcquisitionError):
                    download_candidate(candidate, temp)


if __name__ == "__main__":
    unittest.main()
