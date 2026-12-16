# Run Noktebin from GitHub on a phone

This repository includes a manual GitHub Actions workflow so a research run can be started from the GitHub mobile app or browser without a local computer.

## One-time setup for live search

1. Open the repository Settings.
2. Open Secrets and variables, then Actions.
3. Create a repository secret named `NOKTEBIN_SEARCH_API_KEY` and enter your Brave Search API key there.
4. Never paste the key into a chat, workflow input, JSON brief, or source file.

If the secret is not configured, the workflow still runs the six deterministic agents, but live web search stays off.

## Optional model drafting

The workflow can also use an OpenAI-compatible model if you add:
- Secret: `NOKTEBIN_LLM_API_KEY`
- Variable: `NOKTEBIN_LLM_MODEL`
- Variable (optional): `NOKTEBIN_LLM_BASE_URL`

The LLM is optional and may make six model requests per run. Check the provider's pricing before enabling it. If these settings are absent, deterministic drafting is used.

## Start a research run

1. Open the repository: https://github.com/meybazi35/nooktebin-agent
2. Open the Actions tab.
3. Select **Noktebin Research Run**.
4. Tap **Run workflow**.
5. Enter the topic, scenario duration, and optional takeaway.
6. Start the workflow and wait for it to finish.
7. Open the completed run and download the `noktebin-research-output` artifact.

The workflow returns the complete six-agent JSON output. Search results are unverified leads, not confirmed facts. Review the source pages and claims before using them in a public video. Nothing is published automatically.

## Privacy and cost

Do not enter passwords, personal information, or confidential material as a topic. Search and model providers may process the submitted topic. Search and model usage may incur separate charges according to the provider plans.
