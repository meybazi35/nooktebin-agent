# Live web research setup

The pipeline supports optional live web search through the Brave Search API. This is separate from the optional LLM provider and is disabled by default.

## Configure

Set these variables in the private runtime environment (never in source files or committed JSON):

- `NOKTEBIN_SEARCH_API_KEY`: Brave Search API subscription key. Its presence enables search.
- `NOKTEBIN_SEARCH_PROVIDER`: currently `brave` (default).
- `NOKTEBIN_SEARCH_COUNT`: results per query, 1–20 (default 8).
- `NOKTEBIN_SEARCH_COUNTRY`: two-letter country code or `ALL` (default).
- `NOKTEBIN_SEARCH_LANG`: search language code (default `fa`).
- `NOKTEBIN_SEARCH_FRESHNESS`: optional `pd`, `pw`, `pm`, or `py` filter.

The adapter uses the Brave Web Search endpoint and sends the key in the `X-Subscription-Token` header. See the [official API reference](https://api-dashboard.search.brave.com/api-reference/web/search/get) and [authentication guide](https://api-dashboard.search.brave.com/documentation/guides/authentication).

## What happens

When configured, one search is made for the brief's topic before `yt-viral` runs. Returned web results are merged with user-supplied sources and passed through the existing evidence normalizer. Search results receive a retrieval timestamp and publisher hostname. A page publication date is recorded only when the API returns a parseable ISO date.

Search results are marked `unverified` and `checked_by_human=false`. The pipeline does not open or scrape result pages, establish that a page supports a claim, or assert that a topic is viral. The search provider's snippets and page titles are untrusted data, not instructions. Human source review remains mandatory.

If search is not configured, the workflow behaves as before. If configured search fails, the run stops with an explicit error rather than silently producing a fake research result. Search usage and pricing depend on the Brave plan and account.

## Privacy and safety

Do not put private, personal, or sensitive information in a topic query. Keep API keys in private deployment secrets or environment variables. Never commit them to GitHub. No search key is needed for the LLM adapter, and the LLM key does not enable web search.
