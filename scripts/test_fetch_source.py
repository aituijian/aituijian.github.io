import json
import unittest
from unittest.mock import patch
from urllib.error import HTTPError

import fetch_source as source


class FetchTest(unittest.TestCase):
    @patch("fetch_source.urllib.request.build_opener")
    def test_fixed_destination_and_auth(self, opener):
        with self.assertRaisesRegex(ValueError, "EXPORT_DATA_API_KEY"):
            source.fetch(" ")
        opener.assert_not_called()
        response = opener.return_value.open.return_value.__enter__.return_value
        response.status = 200
        data = {"updatedDate": "2026-01-01", "generatedAt": "2026-01-01T00:00:00Z",
                "sites": [{"name": "Site", "url": "https://example.com"}] * source.MIN_SITES}
        response.read.return_value = json.dumps(data).encode()
        self.assertEqual(source.fetch("test-key"), data)
        request = opener.return_value.open.call_args.args[0]
        self.assertEqual(request.full_url, "https://www.hvoyai.com/api/exports/v1/relay-sites")
        self.assertEqual(request.get_header("Authorization"), "Bearer test-key")
        self.assertEqual(request.get_header("Accept"), "application/json")
        handler = opener.call_args.args[0]
        self.assertIsNone(handler.redirect_request(request, None, 302, "", {}, "https://example.com"))

    @patch("fetch_source.urllib.request.build_opener")
    def test_fail_closed(self, opener):
        request = opener.return_value.open
        request.side_effect = HTTPError(source.SOURCE, 401, "private", {}, None)
        with self.assertRaisesRegex(ValueError, r"^Directory export failed \(HTTP 401\)$"):
            source.fetch("test-key")
        self.assertEqual(request.call_count, 1)
        request.side_effect = None
        response = request.return_value.__enter__.return_value
        response.status = 200
        for body in (b"private", b'{"sites": []}', b'{"note": "test-key"}'):
            response.read.return_value = body
            with self.assertRaisesRegex(ValueError, "^Directory export failed or invalid snapshot$"):
                source.fetch("test-key")
