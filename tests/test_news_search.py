import io
import json
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))

from news_search import NewsSearchError, search_news


class FakeResponse:
    def __init__(self, body):
        self.body = body.encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False

    def read(self):
        return self.body


class NewsSearchTests(unittest.TestCase):
    def test_normalizes_gdelt_articles_as_unverified_news_leads(self):
        payload = {
            "articles": [
                {
                    "url": "https://example.com/news/ai-story",
                    "title": "A sample AI story",
                    "domain": "example.com",
                    "seendate": "20261217T121500Z",
                }
            ]
        }
        with patch("news_search.urlopen", return_value=FakeResponse(json.dumps(payload))):
            sources, metadata = search_news("AI misinformation")
        self.assertEqual(len(sources), 1)
        self.assertEqual(sources[0]["source_id"], "gdelt-001")
        self.assertEqual(sources[0]["verification_status"], "unverified")
        self.assertEqual(sources[0]["publisher"], "example.com")
        self.assertEqual(metadata["provider"], "GDELT DOC 2.0")
        self.assertEqual(metadata["signal_type"], "news_coverage_sample")
        self.assertFalse(metadata["social_trend_verified"])

    def test_rejects_empty_or_invalid_query_parameters(self):
        with self.assertRaises(ValueError):
            search_news("")
        with self.assertRaises(ValueError):
            search_news("AI", timespan="90d")
        with self.assertRaises(ValueError):
            search_news("AI", max_records=300)

    def test_non_json_and_bad_response_fail_closed(self):
        with patch("news_search.urlopen", return_value=FakeResponse("temporarily unavailable")):
            with self.assertRaises(NewsSearchError):
                search_news("AI")
        with patch("news_search.urlopen", return_value=FakeResponse('{"articles": "wrong"}')):
            with self.assertRaises(NewsSearchError):
                search_news("AI")

    def test_rate_limit_is_not_retried(self):
        from urllib.error import HTTPError
        error = HTTPError("https://api.gdeltproject.org", 429, "Too Many Requests", {}, io.BytesIO(b""))
        with patch("news_search.urlopen", side_effect=error) as mocked:
            with self.assertRaisesRegex(NewsSearchError, "no retry"):
                search_news("AI")
        self.assertEqual(mocked.call_count, 1)


if __name__ == "__main__":
    unittest.main()
