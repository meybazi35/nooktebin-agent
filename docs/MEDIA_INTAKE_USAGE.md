# Running free media intake from an Android phone

The workflow uses a GitHub-hosted runner's internet connection. Your phone
only submits the request and downloads the finished artifact.

## Option A — one search

1. Open the repository on GitHub.
2. Open **Actions** → **Free Media Intake** → **Run workflow**.
3. Choose `single_query`.
4. Enter a concise search phrase and a result limit from 1 to 10.
5. Start the run. When it finishes, open the run's **Artifacts** section and
   download `free-media-package`.

## Option B — media per scene

1. Choose `scene_plan`.
2. Paste a JSON array into the **scene_plan** field. Example:

```json
[
  {
    "scene_id": "01-opening",
    "query": "industrial water heater exterior",
    "visual_purpose": "Opening establishing shot",
    "must_verify": "Do not identify a specific model without verification"
  },
  {
    "scene_id": "02-detail",
    "query": "copper heat exchanger close-up",
    "visual_purpose": "Illustrative technical detail",
    "must_verify": "Do not claim this is a Butan part unless verified"
  }
]
```

3. Set the maximum result count per scene (1 to 10), then start the run.
4. Download the `free-media-package` artifact after completion.

The package stores assets under separate `scenes/<scene_id>/assets` folders,
along with source/license metadata and an intake summary.

## Important limits

- This first adapter searches Wikimedia Commons and does not need an API key.
- Up to 20 scenes per run; each scene query is limited to 5 results by default.
- GitHub Actions availability and quotas depend on repository/account limits;
  this is not unlimited cloud compute.
- Images are candidates, not evidence. Verify each file page, license,
  attribution requirements, subject identity, and relevance before publication.
- No paid image/video generation API is called.
