# Connect the image-generation API

This guide prepares the repository to receive provider credentials safely. It does not ask you to paste API keys into chat, source files, commits, issues, or pull-request comments.

## Current provider: Cloudflare Workers AI

The image workflow uses:

- Provider: Cloudflare Workers AI
- Model: `@cf/black-forest-labs/flux-1-schnell`
- Endpoint: `POST https://api.cloudflare.com/client/v4/accounts/{ACCOUNT_ID}/ai/run/@cf/black-forest-labs/flux-1-schnell`
- Output: base64 image returned in `result.image`
- Repository output folder: `assets/generated/cloudflare/`

Official references:
- [Workers AI REST API setup](https://developers.cloudflare.com/workers-ai/get-started/rest-api/)
- [FLUX.1 Schnell model reference](https://developers.cloudflare.com/workers-ai/models/flux-1-schnell/)
- [GitHub Actions secrets](https://docs.github.com/en/actions/security-guides/using-secrets-in-github-actions)

## A. Create the Cloudflare credentials

1. Open the Cloudflare dashboard and select the account where Workers AI is enabled.
2. Open **Workers AI** and choose **Use REST API**.
3. Create a Workers AI API token using Cloudflare's provided template. If creating a custom token, Cloudflare's REST API setup currently specifies both **Workers AI - Read** and **Workers AI - Edit**.
4. Copy the Account ID shown on the Workers AI REST API page.
5. Keep the token private. Do not send it to ChatGPT, Gemini, or anyone else. If an account is managed by a parent/guardian or organization, have the account owner supervise this step and follow the service's age and account rules.

## B. Add credentials to GitHub Actions secrets

After the integration PR is merged into the repository's default branch:

1. Open the repository: https://github.com/meybazi35/nooktebin-agent
2. Go to **Settings → Secrets and variables → Actions**.
3. Under **Repository secrets**, choose **New repository secret**.
4. Add the first secret:
   - Name: `CLOUDFLARE_ACCOUNT_ID`
   - Secret: paste the Cloudflare Account ID.
5. Add the second secret:
   - Name: `CLOUDFLARE_API_TOKEN`
   - Secret: paste the Cloudflare API token.
6. Save each secret. GitHub will not show the secret value again.

Do not create a plaintext `.env` file in the repository. Do not commit credentials. Do not put credentials in workflow inputs.

## C. Run the first generation

The workflow must be present on the default branch before GitHub exposes its manual `workflow_dispatch` run option.

1. Open **Actions → Cloudflare AI Image Generation**.
2. Choose **Run workflow**.
3. Select the feature branch where generated assets should be committed.
4. Enter a short prompt and a filename containing only letters, numbers, hyphens, or underscores.
5. Run it and inspect the action log.
6. If successful, the image should be committed to `assets/generated/cloudflare/<filename>.jpg` on that branch.
7. Review the image and commit before opening/updating a PR. No automatic merge is configured.

## D. Troubleshooting

- **Missing secret:** confirm both exact secret names exist under the repository's Actions secrets.
- **401/403:** the token may be expired, malformed, or missing Workers AI permissions. Create a narrowly scoped replacement token and update the GitHub secret.
- **Account not found / invalid account:** check the Account ID from the same Cloudflare account that owns Workers AI.
- **Model error or limit:** inspect the Cloudflare response in the workflow log and check current model availability, account limits, and billing.
- **No workflow in Actions:** confirm the PR has been merged to the default branch; a workflow added only on a feature branch may not be offered for manual dispatch.

## E. Adding another provider later

Do not reuse Cloudflare credentials for another provider. For each new provider, add a separate adapter and unique GitHub secret names, document its official endpoint/model/usage terms, and add an explicit provider selection. Keep credentials in GitHub Actions secrets only.

## Status

- [x] Workflow and documentation prepared in feature branch.
- [ ] Cloudflare account credentials added by repository owner.
- [ ] Integration PR reviewed and merged by repository owner.
- [ ] First API call tested.
- [ ] Generated image inspected and accepted.

A prepared workflow is not proof of a live connection. The integration becomes operational only after the owner adds the secrets and a real run succeeds.
