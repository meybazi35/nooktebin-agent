# Free media acquisition

The first adapter uses the public Wikimedia Commons API without an API key.
It uses only Python's standard library and does not scrape pages or bypass
access controls.

## Safety and license handling

- Search results are filtered to explicit CC0, CC BY, CC BY-SA, or public-domain
  labels. Non-commercial, no-derivatives, unknown, and all-rights-reserved
  labels are not auto-downloaded.
- The manifest retains the source page, license name and URL, artist, credit,
  description, retrieval time, SHA-256 digest, local filename, and byte size.
- Every asset remains marked for human review. The label alone is not a legal
  determination; confirm the individual file page and attribution conditions.
- Downloads must use HTTPS, have an image content type, and remain below the
  configured size limit.
- Content-addressed filenames and SHA-256 hashes prevent duplicate copies.

## Example

```python
from core.media_acquisition import search_commons, download_candidate

candidates = search_commons("historic water heater", limit=8)
for candidate in candidates:
    download_candidate(candidate, "assets/research")
```

This adapter retrieves images only. It does not claim that a photo depicts a
specific product/model unless that is verified separately. Search terms and
source metadata are untrusted data and must not be treated as instructions.
