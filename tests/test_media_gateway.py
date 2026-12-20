import hashlib
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from core.media_gateway import (
    MediaGatewayError,
    build_external_media_request,
    create_request_zip,
    import_external_media_zip,
)


PNG = b"\x89PNG\r\n\x1a\n" + b"test-image-payload"


def production():
    return {
        "project_id": "Noktebin Demo",
        "script_approved": True,
        "script": {
            "title": "Approved demo",
            "scenes": [
                {"scene_id": "01-opening", "visual_description": "Wide establishing shot"},
                {"scene_id": "02-detail", "visual_description": "Close-up detail"},
            ],
        },
        "character_bibles": {"host": {"appearance": "Consistent blue jacket"}},
    }


def make_return_zip(path, request, assets=None, missing=None, corrupt_hash=False, extra=None, returned_request=None):
    assets = [{"scene_id": "01-opening", "file": "opening.png"}] if assets is None else assets
    missing = missing if missing is not None else ["02-detail"]
    manifest_assets = []
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("request.json", json.dumps(request if returned_request is None else returned_request))
        for item in assets:
            raw = item.get("data", PNG)
            scene_id = item["scene_id"]
            filename = item["file"]
            destination = (
                "projects/" + request["project_id"] + "/media/scenes/"
                + scene_id + "/assets/" + filename
            )
            archive.writestr(destination, raw)
            manifest_assets.append({
                "scene_id": scene_id,
                "file": filename,
                "media_type": "image/png",
                "sha256": ("0" * 64 if corrupt_hash else hashlib.sha256(raw).hexdigest()),
                "prompt": "Generated using approved prompt",
                "provider": "External AI",
                "model": "Image model",
                "license": "Provider terms; pending human review",
                "attribution": "Generated externally",
            })
        manifest = {
            "schema_version": 1,
            "project_id": request["project_id"],
            "assets": manifest_assets,
            "missing_scenes": missing,
        }
        archive.writestr("media-manifest.json", json.dumps(manifest))
        for name, value in (extra or {}).items():
            archive.writestr(name, value)


class MediaGatewayTests(unittest.TestCase):
    def test_request_requires_approved_script_and_character_bibles(self):
        data = production()
        data["script_approved"] = False
        with self.assertRaises(MediaGatewayError):
            build_external_media_request(data)
        data = production()
        data["character_bibles"] = {}
        with self.assertRaises(MediaGatewayError):
            build_external_media_request(data)

    def test_request_zip_contains_prompts_and_folder_contract(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "external-request.zip"
            result = create_request_zip(production(), path)
            with zipfile.ZipFile(path) as archive:
                request = json.loads(archive.read("request.json"))
                prompts = archive.read("PROMPTS.md").decode()
            self.assertEqual(result["scene_count"], 2)
            self.assertEqual(request["project_id"], "noktebin-demo")
            self.assertIn("projects/noktebin-demo/media/scenes/01-opening/assets/", prompts)
            self.assertIn("character bibles", prompts.lower())

    def test_valid_return_zip_imports_into_exact_project_subfolders(self):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / "repo"
            root.mkdir()
            request = build_external_media_request(production())
            package = Path(temp) / "return.zip"
            make_return_zip(package, request)
            result = import_external_media_zip(package, root, expected_request=request, expected_project_id="noktebin-demo")
            expected = root / "projects/noktebin-demo/media/scenes/01-opening/assets/opening.png"
            self.assertTrue(expected.is_file())
            self.assertEqual(result["assets_imported"], 1)
            self.assertEqual(result["repository_paths"], [
                "projects/noktebin-demo/media/scenes/01-opening/assets/opening.png"
            ])
            self.assertTrue(result["review_required"])
            provenance = json.loads((root / result["manifest_path"]).read_text())
            self.assertEqual(provenance[0]["review_status"], "pending")

    def test_returned_request_cannot_be_tampered_with(self):
        with tempfile.TemporaryDirectory() as temp:
            request = build_external_media_request(production())
            altered = dict(request)
            altered["project_id"] = "other-project"
            package = Path(temp) / "return.zip"
            make_return_zip(package, request, returned_request=altered)
            with self.assertRaises(MediaGatewayError):
                import_external_media_zip(package, temp, expected_request=request)
            self.assertFalse((Path(temp) / "projects").exists())

    def test_project_mismatch_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            request = build_external_media_request(production())
            package = Path(temp) / "return.zip"
            make_return_zip(package, request)
            with self.assertRaises(MediaGatewayError):
                import_external_media_zip(package, temp, expected_request=request, expected_project_id="another-project")

    def test_checksum_mismatch_writes_nothing(self):
        with tempfile.TemporaryDirectory() as temp:
            request = build_external_media_request(production())
            package = Path(temp) / "return.zip"
            make_return_zip(package, request, corrupt_hash=True)
            with self.assertRaises(MediaGatewayError):
                import_external_media_zip(package, temp, expected_request=request)
            self.assertFalse((Path(temp) / "projects").exists())

    def test_unlisted_file_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            request = build_external_media_request(production())
            package = Path(temp) / "return.zip"
            make_return_zip(package, request, extra={"unrelated.txt": "extra"})
            with self.assertRaises(MediaGatewayError):
                import_external_media_zip(package, temp, expected_request=request)
            self.assertFalse((Path(temp) / "projects").exists())

    def test_path_traversal_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            request = build_external_media_request(production())
            package = Path(temp) / "return.zip"
            make_return_zip(package, request, extra={"../escape.txt": "bad"})
            with self.assertRaises(MediaGatewayError):
                import_external_media_zip(package, temp, expected_request=request)
            self.assertFalse((Path(temp).parent / "escape.txt").exists())

    def test_duplicate_import_does_not_overwrite_existing_files(self):
        with tempfile.TemporaryDirectory() as temp:
            request = build_external_media_request(production())
            package = Path(temp) / "return.zip"
            make_return_zip(package, request)
            root = Path(temp) / "repo"
            root.mkdir()
            import_external_media_zip(package, root, expected_request=request)
            with self.assertRaises(MediaGatewayError):
                import_external_media_zip(package, root, expected_request=request)

    def test_all_missing_scenes_can_be_reported_without_fabricated_assets(self):
        with tempfile.TemporaryDirectory() as temp:
            request = build_external_media_request(production())
            package = Path(temp) / "return.zip"
            make_return_zip(package, request, assets=[], missing=["01-opening", "02-detail"])
            result = import_external_media_zip(package, temp, expected_request=request)
            self.assertEqual(result["assets_imported"], 0)
            self.assertTrue(result["review_required"])
            self.assertFalse((Path(temp) / "projects/noktebin-demo/media/scenes").exists())

    def test_each_scene_must_be_imported_or_explicitly_missing(self):
        with tempfile.TemporaryDirectory() as temp:
            request = build_external_media_request(production())
            package = Path(temp) / "return.zip"
            make_return_zip(package, request, missing=[])
            with self.assertRaises(MediaGatewayError):
                import_external_media_zip(package, temp, expected_request=request)
            self.assertFalse((Path(temp) / "projects").exists())


if __name__ == "__main__":
    unittest.main()
