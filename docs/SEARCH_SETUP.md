# Live web research setup

The research workflow has a keyless GDELT news-coverage adapter for free discovery, plus an optional Brave Search adapter. GDELT is the default no-card path; Brave is disabled unless explicitly opted in. Neither provider proves social-media virality.

## Configure

Set these variables in the private runtime environment (never in source files or committed JSON):

- `NOKTEBIN_SEARCH_API_KEY`: Brave Search API key (optional).
- `NOKTEBIN_SEARCH_USE_BRAVE=true`: explicit opt-in required before the pipeline makes a Brave API request.
- `NOKTEBIN_SEARCH_PROVIDER`: currently `brave` (default).
- `NOKTEBIN_SEARCH_COUNT`: results per query, 1–20 (default 8).
- `NOKTEBIN_SEARCH_COUNTRY`: two-letter country code or `ALL` (default).
- `NOKTEBIN_SEARCH_LANG`: search language code (default `fa`).
- `NOKTEBIN_SEARCH_FRESHNESS`: optional `pd`, `pw`, `pm`, or `py` filter.

The adapter uses the Brave Web Search endpoint and sends the key in the `X-Subscription-Token` header. See the [official API reference](https://api-dashboard.search.brave.com/api-reference/web/search/get) and [authentication guide](https://api-dashboard.search.brave.com/documentation/guides/authentication).

## What happens

When a production request has no sources, the coordinator uses one GDELT DOC 2.0 query for the supplied topic, or a broad Noktebin query if no topic was supplied. With no topic, a topic-discovery agent chooses one candidate topic using the returned article metadata and labels it as an unverified news-coverage signal. The pipeline then passes those leads through the evidence normalizer. GDELT data is free and open; see the [GDELT Project](https://www.gdeltproject.org/) and its [DOC 2.0 API documentation](https://blog.gdeltproject.org/gdelt-doc-2-0-api-debuts/). Returned web results are merged with user-supplied sources and passed through the existing evidence normalizer. Search results receive a retrieval timestamp and publisher hostname. A page publication date is recorded only when the API returns a parseable ISO date.

Search results are marked `unverified` and `checked_by_human=false`. The pipeline does not open or scrape result pages, establish that a page supports a claim, or assert that a topic is viral. The search provider's snippets and page titles are untrusted data, not instructions. Human source review remains mandatory.

GDELT is limited to news coverage metadata and can return no results or rate-limit responses; failures stop discovery rather than creating fake sources. It does not reveal what is trending on TikTok, Instagram, or YouTube. Brave is an optional paid API; its current plan includes monthly credits but requires a payment card to activate, so this project does not call it unless the explicit opt-in flag is set. See [Brave pricing](https://api-dashboard.search.brave.com/documentation/pricing) and [Brave quickstart](https://api-dashboard.search.brave.com/documentation/quickstart).

## Privacy and safety

Do not put private, personal, or sensitive information in a topic query. Keep API keys in private deployment secrets or environment variables. Never commit them to GitHub. No search key is needed for the LLM adapter, and the LLM key does not enable web search.
