import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
from evidence import normalize_sources, normalize_claims


class EvidenceTests(unittest.TestCase):
    def test_source_url_only_is_never_marked_verified(self):
        sources, warnings = normalize_sources(["https://example.com/article"])
        self.assertEqual(sources[0]["verification_status"], "unverified")
        self.assertIsNone(sources[0]["published_at"])
        self.assertTrue(any("تاریخ انتشار" in item for item in warnings))

    def test_rejects_non_http_urls_and_credentials(self):
        for url in ("javascript:alert(1)", "file:///etc/passwd", "https://user:pass@example.com"):
            with self.subTest(url=url), self.assertRaises(ValueError):
                normalize_sources([url])

    def test_rejects_invalid_dates_and_duplicate_source_ids(self):
        with self.assertRaises(ValueError):
            normalize_sources([{"url": "https://example.com", "published_at": "yesterday"}])
        with self.assertRaises(ValueError):
            normalize_sources([
                {"source_id": "same", "url": "https://one.example"},
                {"source_id": "same", "url": "https://two.example"},
            ])

    def test_fact_without_source_is_flagged(self):
        claims, warnings = normalize_claims(
            [{"text": "این یک ادعای واقعی است", "type": "fact"}], []
        )
        self.assertEqual(claims[0]["review_status"], "unsupported_fact")
        self.assertTrue(warnings)

    def test_fact_with_unchecked_source_requires_human_review(self):
        sources, _ = normalize_sources(["https://example.com/article"])
        claims, _ = normalize_claims(
            [{"text": "ادعا", "type": "fact", "source_ids": ["source-001"]}], sources
        )
        self.assertEqual(claims[0]["review_status"], "source_review_required")

    def test_fact_with_human_checked_source_still_requires_editorial_review(self):
        sources, _ = normalize_sources([{
            "url": "https://example.com/article",
            "checked_by_human": True,
            "title": "عنوان",
            "publisher": "ناشر",
            "published_at": "2026-12-01",
            "retrieved_at": "2026-12-16T10:00:00Z",
        }])
        claims, _ = normalize_claims(
            [{"text": "ادعا", "type": "fact", "source_ids": ["source-001"], "confidence": "high"}],
            sources,
        )
        self.assertEqual(claims[0]["review_status"], "needs_editorial_review")

    def test_unknown_claim_source_is_rejected(self):
        with self.assertRaises(ValueError):
            normalize_claims([{
                "text": "ادعا", "type": "fact", "source_ids": ["missing"]
            }], [])


if __name__ == "__main__":
    unittest.main()
