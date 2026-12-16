import json
import sys
import unittest
from pathlib import Path
from unittest.mock import Mock, patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
import search


class SearchTests(unittest.TestCase):
    def test_disabled_without_key(self):
        with patch.dict("os.environ", {}, clear=True):
            self.assertFalse(search.is_enabled())
            sources, meta = search.search_topic("موضوع")
        self.assertEqual(sources, [])
        self.assertFalse(meta["enabled"])

    def test_configuration_rejects_bad_count_and_provider(self):
        with patch.dict("os.environ", {"NOKTEBIN_SEARCH_API_KEY": "x", "NOKTEBIN_SEARCH_COUNT": "99"}, clear=True):
            with self.assertRaises(search.SearchConfigurationError):
                search.search_topic("موضوع")
        with patch.dict("os.environ", {"NOKTEBIN_SEARCH_API_KEY": "x", "NOKTEBIN_SEARCH_PROVIDER": "unknown"}, clear=True):
            with self.assertRaises(search.SearchConfigurationError):
                search.search_topic("موضوع")

    def test_brave_results_are_normalized_as_unverified(self):
        payload = {"web": {"results": [
            {"title": "عنوان اول", "url": "https://example.com/a",
             "description": "خلاصه", "page_age": "2026-12-10"},
            {"title": "عنوان دوم", "url": "https://news.example/b",
             "description": "خلاصه دوم"}
        ]}}
        response = Mock()
        response.__enter__ = Mock(return_value=response)
        response.__exit__ = Mock(return_value=False)
        response.read.return_value = json.dumps(payload).encode("utf-8")
        env = {"NOKTEBIN_SEARCH_API_KEY": "test-key", "NOKTEBIN_SEARCH_COUNT": "2"}
        with patch.dict("os.environ", env, clear=True), patch("search.urlopen", return_value=response) as mocked:
            sources, meta = search.search_topic("موضوع")
        self.assertEqual(len(sources), 2)
        self.assertEqual(sources[0]["verification_status"], "unverified")
        self.assertEqual(sources[0]["published_at"], "2026-12-10")
        self.assertEqual(sources[0]["publisher"], "example.com")
        self.assertEqual(meta["result_count"], 2)
        request = mocked.call_args.args[0]
        self.assertEqual(request.get_header("X-subscription-token"), "test-key")

    def test_search_http_error_does_not_return_fake_results(self):
        from urllib.error import HTTPError
        with patch.dict("os.environ", {"NOKTEBIN_SEARCH_API_KEY": "test-key"}, clear=True), \
             patch("search.urlopen", side_effect=HTTPError("url", 429, "rate", {}, None)):
            with self.assertRaises(search.SearchRequestError):
                search.search_topic("موضوع")


if __name__ == "__main__":
    unittest.main()
