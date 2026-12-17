# Asset Storage, Cost, and Growth Plan

Status: planning baseline. No paid service or billing is authorized by this document.

## Goal
Start with a fully free workflow, publish strong content, measure audience and revenue, then expand storage and compute only when project results justify it. The architecture must allow growth without redesigning project folders.

## Two independent asset systems
- MeelliToon: 2D characters in 3D-looking environments, cinematic lighting/shadows, action VFX, reusable character and ninja adaptations.
- Noktebin: premium dynamic editorial motion graphics, animated typography, diagrams, maps, charts, transitions, and evidence/source assets.
- Never mix the two projects' assets, manifests, brand systems, or publishing data.

## What belongs in GitHub
Keep GitHub as the source of truth for:
- code, agent instructions, prompts, scripts, storyboards, JSON metadata, manifests, QA reports, source records, and small preview assets.
- asset IDs, file paths/URLs, versions, checksums, dimensions/durations, provenance, license/rights, and approval state.
- small, optimized reference images only when repository size and licensing make that appropriate.

Do not use the normal Git history as the long-term home for large video renders, source footage, high-resolution image libraries, or repeated binary versions. Deleting a large file from the latest commit does not necessarily remove it from repository history.

## Initial free phase
- Use existing free tiers and local/phone tools only.
- Do not enable billing, paid API calls, paid storage, paid rendering, or subscriptions without explicit owner approval.
- Keep binary assets sparse; use placeholders and manifests until approved assets are actually available.
- Prefer optimized previews and compressed derivatives in GitHub; keep master files outside the repository when needed.
- Verify current service quotas and terms before relying on any free-tier limit; a dashboard label or unconfigured price is not proof of zero cost.

## Growth phases (planning estimates, not GitHub quotas)
1. Starter library: approximately 1–3 GB of total reusable project assets across both projects, with only a small portion committed to GitHub.
2. Growing library: approximately 3–10 GB stored across GitHub metadata/previews plus a separate asset store.
3. Production archive: 10–50 GB or more for masters, renders, and video archives, held in dedicated storage with backups and access controls.

These are planning targets, not a promise that GitHub Free includes this capacity. Actual GitHub repository, LFS, bandwidth, and account limits must be checked before upload.

## Future storage architecture
When growth and revenue justify it, evaluate:
- object storage for images, audio, video, and renders;
- a database for asset metadata, project records, and workflow state;
- backup/versioning and checksums;
- a small API/service that lets agents resolve approved asset IDs to storage URLs;
- separate staging and canonical buckets/folders;
- cost alerts and usage reports before any paid resource is activated.

## Asset lifecycle
`PLANNED → ACQUIRED_OR_CREATED_DRAFT → QC_REVIEW → APPROVED → CANONICAL`
- No agent self-approves an asset.
- External media requires provenance and a license/rights review.
- Generated illustration must not be presented as documentary evidence in Noktebin.
- Maintain an asset manifest per project; never rely only on filenames or chat history.

## Acquisition without generative AI
Publicly accessible images can be researched and selected from the web without image-generation AI. However:
- Finding an image online does not grant reuse rights.
- Check public-domain status or the exact license and attribution requirements.
- Preserve source URL, creator, license, access date, and any required attribution.
- Do not download or commit an image until its rights and intended use are clear.
- The current GitHub file-write connector supports UTF-8 text files, not direct binary image uploads. A separate verified upload path or a user-side Git operation is needed to place image bytes in the repository.

## Success criteria before scaling
- Consistent publishing cadence and reusable production pipeline.
- Measured audience retention, engagement, follower growth, and revenue.
- Documented storage usage and backup/restore test.
- Explicit owner approval for any paid infrastructure.
