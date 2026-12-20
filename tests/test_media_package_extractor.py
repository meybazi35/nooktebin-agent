import json
import tempfile
import unittest
import zipfile
from pathlib import Path
from unittest.mock import patch

from core.media_gateway import MediaGatewayError
from core.media_package_extractor import extract_media_package, load_trusted_request


class MediaPackageExtractorTests(unittest.TestCase):
    def test_loads_trusted_request_from_original_request_zip(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "request.zip"
            request = {"schema_version": 1, "project_id": "demo", "required_files": []}
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("request.json", json.dumps(request))
            self.assertEqual(load_trusted_request(path), request)

    def test_rejects_request_zip_without_root_request_json(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "request.zip"
            with zipfile.ZipFile(path, "w") as archive:
                archive.writestr("nested/request.json", "{}")
            with self.assertRaises(MediaGatewayError):
                load_trusted_request(path)

    def test_extract_delegates_to_canonical_validating_importer(self):
        with tempfile.TemporaryDirectory() as temp:
            request_zip = Path(temp) / "request.zip"
            returned_zip = Path(temp) / "returned.zip"
            request = {"schema_version": 1, "project_id": "demo"}
            with zipfile.ZipFile(request_zip, "w") as archive:
                archive.writestr("request.json", json.dumps(request))
            returned_zip.write_bytes(b"placeholder")
            expected = {"project_id": "demo", "assets_imported": 1,
                        "repository_paths": ["projects/demo/media/scenes/a/assets/a.png"],
                        "manifest_path": "projects/demo/media/media-manifest.json",
                        "review_required": True}
            with patch("core.media_package_extractor.import_external_media_zip",
                       return_value=expected) as importer:
                result = extract_media_package(returned_zip, request_zip, temp, "demo")
            importer.assert_called_once()
            self.assertEqual(result["status"], "imported_pending_review")
            self.assertTrue(result["human_review_required"])
            self.assertEqual(result["repository_paths"], expected["repository_paths"])


if __name__ == "__main__":
    unittest.main()
