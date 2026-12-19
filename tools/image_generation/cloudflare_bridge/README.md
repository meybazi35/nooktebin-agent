# Cloudflare Workers AI image-generation bridge

This integration adds an on-demand GitHub Actions workflow that generates an image with Cloudflare Workers AI and commits it to the branch from which the workflow is run.

## Important scope

- This is a **GitHub Actions image-generation bridge**, not a direct Gemini-app connection.
- Gemini can author the prompt, but the current Gemini mobile app does not automatically invoke this workflow as a custom tool. Until a supported Gemini tool/action interface is configured, a person must paste the prompt into the workflow's manual run form.
- The workflow writes only to the selected branch. It does not merge a pull request.
- No Cloudflare credentials are stored in the repository. Add them as GitHub Actions repository secrets.

## Setup required by the repository owner

1. Create or use a Cloudflare account with Workers AI enabled.
2. Create an API token with the minimum Workers AI permission needed to run inference for the account, and note the account ID.
3. In GitHub repository Settings → Secrets and variables → Actions, add:
   - `CLOUDFLARE_ACCOUNT_ID`
   - `CLOUDFLARE_API_TOKEN`
4. Merge this integration PR before using `workflow_dispatch`; GitHub requires the workflow file to exist on the default branch for manual dispatch.
5. Open Actions → Cloudflare AI Image Generation → Run workflow. Select a feature branch, provide the prompt and a filename, and run it.
6. Review the generated image commit and open/update a PR. Do not merge automatically.

## Model and allowance

The initial model is `@cf/black-forest-labs/flux-1-schnell`. Cloudflare Workers AI currently documents a daily free allocation of 10,000 Neurons, with paid usage beyond that allocation on eligible plans. Actual image count depends on model consumption and account limits; this is not unlimited free generation.

## Output

Generated JPEG files are committed under:

`assets/generated/cloudflare/`

Do not put API tokens, passwords, private personal data, or sensitive prompts in workflow inputs.
