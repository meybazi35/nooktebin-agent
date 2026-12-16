# Firecrawl (optional research enrichment)

Firecrawl is an optional page-extraction layer for Noktebin research. It enriches
up to three HTTPS URLs already returned by the configured search provider.

## Enable

1. Create a Firecrawl account and obtain an API key.
2. Add the key as the GitHub Actions repository secret `FIRECRAWL_API_KEY`.
3. Re-run the production workflow. No other setting is required.

Without this secret, Firecrawl is completely disabled and the existing pipeline
behaves as before. If Firecrawl is unavailable, rejects a request, or its free
quota is exhausted, the adapter keeps the original search results and allows
the six-agent pipeline and video renderer to continue.

## Cost and safety controls

- Firecrawl's own hosted free allowance is subject to its current plan and terms;
  this repository does not guarantee a permanent free quota.
- The adapter processes at most three existing HTTPS search-result URLs per run.
- It does not crawl entire domains or discover additional URLs.
- It uses the official hosted scrape endpoint and requires a user-provided key.
- Extracted page text is untrusted research material, not verified evidence.
  Human fact-checking remains mandatory.
- No Firecrawl key is stored in source code or committed to the repository.

## Production isolation

This integration runs only during the research stage, before script drafting.
It does not alter Farid TTS, audio generation, Remotion rendering, MP4 encoding,
artifact upload, or publication approval. With no key, it makes no network call.
