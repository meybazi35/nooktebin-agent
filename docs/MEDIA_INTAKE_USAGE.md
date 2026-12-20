# Running the free media intake from a phone

1. Open the repository on GitHub.
2. Open **Actions**.
3. Select **Free Media Intake**.
4. Choose **Run workflow**.
5. Enter a search phrase and a limit from 1 to 10.
6. Start the run and wait for the artifact.
7. Open the completed run and download the `free-media-package` artifact.

The workflow uses the GitHub-hosted runner's internet connection; it does not
need the phone to fetch the media directly. It uses Wikimedia Commons without
an API key and does not call paid generation APIs.

GitHub Actions availability and quotas depend on repository visibility and
account limits. This is a manual, bounded batch job, not unlimited cloud
compute. Check each image's source page and attribution conditions before
publishing. The downloaded images are candidates, not verified evidence of a
particular product or claim.
