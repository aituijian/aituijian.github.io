import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import build_pages
import build_stations
import fetch_source
import submit_indexnow


class PublicationTest(unittest.TestCase):
    def setUp(self):
        scratch = tempfile.TemporaryDirectory(dir=build_pages.ROOT)
        self.addCleanup(scratch.cleanup)
        self.directory = Path(scratch.name)

    def test_clean_sync_and_no_regression(self):
        target = self.directory / "data/source-data.json"
        data = {"sites": [{}], "updatedDate": "2026-01-02", "generatedAt": "2026-01-02T00:00:00Z"}
        with patch.object(fetch_source, "OUT", target), patch.object(fetch_source, "fetch", return_value=data):
            fetch_source.main()
            self.assertEqual(json.loads(target.read_text()), data)
            data["updatedDate"] = "2026-01-01"
            with self.assertRaisesRegex(ValueError, "旧快照"):
                fetch_source.main()
            self.assertEqual(json.loads(target.read_text())["updatedDate"], "2026-01-02")

    def test_git_rejects_snapshots(self):
        build_pages.check_tracked()
        for name in ["data/relay", "dist/index.html", "data.json", "old/stations.JSON.tmp", "raw.jsonl"]:
            with self.subTest(name=name), self.assertRaises(ValueError):
                build_pages.check_tracked([name])

    def test_artifact_is_exact_and_contains_no_raw_data_or_links(self):
        def verify():
            build_pages.verify_tree(self.directory, {"index.html"})

        home = self.directory / "index.html"
        with self.assertRaisesRegex(ValueError, "缺少"):
            verify()
        home.write_text("<html></html>")
        verify()
        extra = self.directory / "source-data.json"
        extra.write_text("{}")
        with self.assertRaisesRegex(ValueError, "不允许"):
            verify()
        extra.unlink()
        home.write_text('<script>window.directory = {"sites": []}</script>')
        with self.assertRaisesRegex(ValueError, "快照"):
            verify()
        home.unlink()
        home.symlink_to(build_pages.ROOT / "README.md")
        with self.assertRaisesRegex(ValueError, "不允许"):
            verify()

    def test_incomplete_ranking_cannot_publish(self):
        source = self.directory / "source-data.json"
        source.write_text('{"sites": []}')
        with patch.object(build_stations, "SOURCE", source), self.assertRaisesRegex(ValueError, "不完整榜单"):
            build_stations.build_dataset()

    @patch("submit_indexnow.urllib.request.urlopen")
    def test_indexnow_uses_live_sitemap_and_rejects_other_origins(self, open_url):
        for origin in [submit_indexnow.ORIGIN, "https://example.org"]:
            body = f"<urlset><url><loc>{origin}/stations/</loc></url></urlset>"
            open_url.return_value.__enter__.return_value = io.BytesIO(body.encode())
            if origin == submit_indexnow.ORIGIN:
                self.assertEqual(submit_indexnow.load_sitemap_urls(), [f"{origin}/stations/"])
                open_url.assert_called_once_with(f"{origin}/sitemap.xml", timeout=30)
            else:
                with self.assertRaises(ValueError):
                    submit_indexnow.load_sitemap_urls()
