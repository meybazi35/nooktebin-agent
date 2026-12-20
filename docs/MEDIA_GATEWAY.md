# Media Gateway: central and external supply paths

The production pipeline must not depend on one image provider or on its own
internet access. The Media Gateway defines two interchangeable acquisition
paths that converge on the same project/scene asset layout.

## Path A — central internet intake

The user explicitly chooses central intake. The current Wikimedia Commons
adapter searches and downloads candidate assets on the GitHub-hosted runner.
It preserves source and license metadata. It remains optional, quota-limited,
and subject to human relevance/license review.

## Path B — external generation and ZIP import

The user can choose external media supply instead. This path does not call an
image provider and does not require the production runtime to have internet
access.

### When it becomes available

The shared choice contract is implemented in `core/media_delivery.py`.
Offer the choice only after:
1. Discovery questions and constraints have been reviewed and accepted.
2. The script is complete and explicitly approved.
3. Character bibles are complete.
4. Per-scene visual requirements are available for the central path.

The dashboard asks one direct question and shows both routes. There is no
default selection. The central route is marked eligible when its scene
requirements exist; this does not claim the internet service is currently
reachable. If central intake later fails, `media_delivery_after_central_failure`
returns a second explicit offer to switch to external ZIP. It never switches
automatically. The choice contract returns the exact scene plan for central
intake or the external request specification for ZIP creation.

### Create the external request ZIP

The approved production JSON contract contains:

- `project_id`
- `script_approved: true`
- `script` with `title` and structured `scenes` (`scene_id`,
  `visual_description`)
- `character_bibles` as a non-empty object or list

Run:

```bash
python tools/create_external_media_request.py approved-production.json external-media-request.zip
```

The request ZIP contains:
- `request.json`: machine-readable project, scene and ZIP contract.
- `PROMPTS.md`: per-scene prompts with character continuity constraints.
- `media-manifest.template.json`: starting manifest for the external provider.
- The exact empty project/scene/asset folder structure as ZIP directory entries.

Keep the original request ZIP. It is required during import so a returned
package cannot silently change the project ID, scene IDs, or requested paths.

The user supplies this ZIP to any external image-capable AI/service of their
choice. The external service returns a new ZIP; it must retain `request.json`
unchanged and include `media-manifest.json` at the root.

### Returned ZIP layout

For project `noktebin-demo`, scene `01-opening`, and file `opening.png`:

```text
return.zip
├── request.json
├── media-manifest.json
└── projects/
    └── noktebin-demo/
        └── media/
            └── scenes/
                └── 01-opening/
                    └── assets/
                        └── opening.png
```

Each manifest asset must contain `scene_id`, `file`, `media_type`,
`sha256`, `prompt`, `provider`, `model`, `license`, and
`attribution`. If a requested scene could not be generated, list its
`scene_id` in `missing_scenes`; every requested scene must have an asset
or be explicitly marked missing.

### Import into the repository

Run from a checked-out repository:

```bash
python tools/import_external_media.py returned-media.zip --request-zip external-media-request.zip --project-id noktebin-demo
```

The CLI now routes through the dedicated `core/media_package_extractor.py`
service. This is the ZIP extraction/compiler component: it loads the trusted
request metadata from the original request ZIP, checks the returned archive
limit, and delegates to the canonical validator/importer. It does **not**
blindly call ZIP extract-all. Only validated, manifest-listed image bytes are
written to their exact project/scene folders. The service is transport-neutral,
so a future Telegram bot or web dashboard can call the same function after
receiving an upload; neither client needs its own extraction implementation.

The extractor returns a structured result with imported paths, manifest path,
and `imported_pending_review` status. The dashboard/bot can display that result
to the user and notify the production orchestrator.

The importer writes assets to the exact deterministic project paths:
`projects/<project_id>/media/scenes/<scene_id>/assets/<filename>`.
It writes provenance records to
`projects/<project_id>/media/media-manifest.json`.

The importer compares the returned `request.json` with the original trusted request ZIP, then validates project ID, exact scene set,
file paths, duplicate names, ZIP traversal/symlinks, archive/file size limits,
image signatures, extensions, media types, and SHA-256 checksums. It refuses
to overwrite existing assets. Validation completes before asset writes begin.

## Dashboard upload and GitHub delivery boundary

The current repository implementation provides request-ZIP generation and a
safe importer that writes into a checked-out repository. It does **not yet**
provide a live dashboard upload screen or automatically commit/push the
imported ZIP to GitHub.

The intended dashboard integration is:
1. The dashboard presents the two choices only after the production approval
   gate.
2. For external supply, it offers the generated request ZIP.
3. It accepts the returned ZIP as an upload.
4. A backend runs the same importer and displays validation results.
5. After user confirmation, a least-privilege GitHub App installation token
   or user-authorized GitHub connection commits the validated files to the
   project's media branch/folders.
6. The dashboard confirms the commit SHA and imported asset list.

Do not put a personal access token in the ZIP, prompts, browser code, or
repository. Do not accept arbitrary external URLs as a substitute for a ZIP
upload. Never auto-publish imported media.

## Safety and provenance

- External image files are untrusted input.
- Every imported asset starts with `review_status: pending` and
  `human_review_required: true`.
- A provider name or license string is metadata supplied by the uploader, not
  independent proof of rights. Review provider terms and source provenance.
- Images must be checked for visual accuracy, character continuity, unwanted
  text/logos, and relevance to their assigned scene.
- The importer is offline and uses only the Python standard library.
