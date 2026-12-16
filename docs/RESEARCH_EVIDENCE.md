# Research evidence and claim tracking

The `yt-viral` agent accepts optional `sources` and `claims` in the input brief.

A source can be supplied as a URL string or as an object:

```json
{
  "source_id": "source-001",
  "url": "https://example.com/report",
  "title": "Report title",
  "publisher": "Publisher name",
  "published_at": "2026-12-01",
  "retrieved_at": "2026-12-16T10:00:00Z",
  "snippet": "Short excerpt recorded by the researcher",
  "checked_by_human": false
}
```

A claim refers to source IDs, not copied URLs:

```json
{
  "claim_id": "claim-001",
  "text": "Claim wording",
  "type": "fact",
  "source_ids": ["source-001"],
  "confidence": "medium"
}
```

Allowed claim types are `fact`, `analysis`, and `hypothesis`. Confidence is a cautious editorial label, not a probability. Facts without sources are flagged; facts linked only to unchecked sources require human source review. Even human-checked claims remain drafts requiring editorial approval.

The validator checks URL shape, metadata types, ISO dates, unique IDs, and claim-to-source references. It does **not** fetch URLs, verify publisher identity, assess source credibility, prove that a source supports a claim, or calculate source freshness. A URL-only entry is always unverified. `retrieved_at` must be supplied by the research process; the pipeline never invents it.

Live search remains disabled until a separate search provider is configured. The LLM key is not a search API key.
