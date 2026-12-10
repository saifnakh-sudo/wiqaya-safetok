import hashlib
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
import app as module
import import_safetok


class SafetokTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.folder = Path(self.tmp.name)
        self.old_media = module.app.config["SAFETOK_MEDIA_DIR"]
        module.app.config["SAFETOK_MEDIA_DIR"] = str(self.folder)
        module.limits.clear()
        self.client = module.app.test_client()

    def tearDown(self):
        module.app.config["SAFETOK_MEDIA_DIR"] = self.old_media
        self.tmp.cleanup()

    def test_original_content_inventory(self):
        content = self.client.get("/static/data/safetok-content.json").json
        self.assertEqual([len(g["questions"]) for g in content["groups"]], [4, 3, 3, 5, 5, 3])
        self.assertEqual(len(content["videos"]), 11)
        self.assertEqual(len(content["tips"]), 10)
        self.assertEqual(content["source"]["missing"], ["short12.mp4"])
        questions = [q for g in content["groups"] for q in g["questions"]]
        self.assertEqual(len({q["id"] for q in questions}), 23)
        for q in questions:
            self.assertIn(q["answer"], range(len(q["options"])))
            for value in [q["question"], q["explanation"], *q["options"]]:
                self.assertTrue(all(value.get(lang) for lang in ("fr", "ar", "en")))

    def test_new_assets_and_csp(self):
        for path in ("/static/js/safetok.js", "/static/css/safetok.css", "/static/js/academy.js"):
            with self.client.get(path) as response:
                self.assertEqual(response.status_code, 200)
                self.assertIn("script-src 'self';", response.headers["Content-Security-Policy"])

    def test_missing_media_is_explicit_without_paths(self):
        response = self.client.get("/api/safetok/media")
        self.assertEqual(response.headers["Cache-Control"], "no-store")
        self.assertEqual(len(response.json["videos"]), 11)
        self.assertFalse(any(response.json["videos"].values()))
        self.assertNotIn(str(self.folder), response.get_data(as_text=True))
        self.assertEqual(self.client.get("/media/safetok/short1.mp4").status_code, 404)

    def test_private_video_range_requests_and_head(self):
        (self.folder / "short1.mp4").write_bytes(b"0123456789")
        with self.client.get("/media/safetok/short1.mp4", headers={"Range": "bytes=2-5"}) as response:
            self.assertEqual(response.status_code, 206)
            self.assertEqual(response.data, b"2345")
            self.assertEqual(response.headers["Content-Range"], "bytes 2-5/10")
            self.assertEqual(response.mimetype, "video/mp4")
            self.assertIn("private", response.headers["Cache-Control"])
        with self.client.head("/media/safetok/short1.mp4") as response:
            self.assertEqual(response.status_code, 200)
            self.assertEqual(response.data, b"")
        self.assertTrue(self.client.get("/api/safetok/media").json["videos"]["short1.mp4"])

    def test_media_allowlist_blocks_other_files(self):
        (self.folder / "secret.txt").write_text("private", encoding="utf-8")
        for path in ("secret.txt", "short12.mp4", "..%2fapp.py", "%2e%2e/%2e%2e/app.py"):
            self.assertEqual(self.client.get("/media/safetok/" + path).status_code, 404)

    def test_unrecognized_archive_never_extracted(self):
        archive = self.folder / "other.rar"
        archive.write_bytes(b"not the supplied archive")
        with patch.object(import_safetok.subprocess, "run") as run:
            with self.assertRaises(ValueError):
                import_safetok.import_source(archive, self.folder / "destination")
            run.assert_not_called()

    def test_import_validates_all_files_before_copying(self):
        source = self.folder / "source"
        source.mkdir()
        destination = self.folder / "destination"
        fixture = {"videos": [{"filename": name, "bytes": 5, "sha256": hashlib.sha256(b"video").hexdigest()} for name in ("short1.mp4", "short2.mp4")]}
        (source / "short1.mp4").write_bytes(b"video")
        (source / "short2.mp4").write_bytes(b"other")
        with patch.object(import_safetok, "CONTENT", fixture):
            with self.assertRaises(ValueError):
                import_safetok.install_folder(source, destination)
            self.assertFalse(destination.exists())
            (source / "short2.mp4").write_bytes(b"video")
            self.assertEqual(import_safetok.install_folder(source, destination), 2)
            self.assertEqual((destination / "short2.mp4").read_bytes(), b"video")


if __name__ == "__main__":
    unittest.main()
