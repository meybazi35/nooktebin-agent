# Zero-cost implementation roadmap

This roadmap applies to the shared studio core, not to one channel.

| Stage | Deliverable | Current status | Exit check |
|---|---|---|---|
| 0 | Cost policy and provider inventory | Core policy implemented; Noktebin LLM/search calls are gated before use | Audit remaining legacy integrations and prove no paid provider is selected by default |
| 1 | Production Discovery Room | Eight specialist prompts, local runner, serialized brief, and explicit approval CLI implemented | Run against a real local model; verify all eight roles and user approval flow |
| 2 | Shared media acquisition | Central Commons intake plus offline external request-ZIP generation and validated ZIP import implemented | Run both paths; inspect real assets, provenance, and dashboard-to-GitHub delivery |
| 3 | Offline production adapters | Loopback-only model client and approval-gated script draft implemented; existing media/QC tools inventoried | Validate a local model and complete an offline media/rendering pass |
| 4 | Phone/cloud orchestration | Termux-friendly CLIs and manual GitHub Actions workflow documented | Complete a full Android-started run and retrieve artifacts on phone |
| 5 | End-to-end test | Not started | Complete one small project within free/local resources and review all outputs |

## Verified repository baseline

The repository contains existing editorial agents, visual production
modules, audio/technical-QC utilities, and manual GitHub Actions workflows.
Some legacy integrations were optional but could use paid or quota-limited
providers. The default Noktebin pipeline now classifies configured LLM and
search endpoints before calling them: only loopback model endpoints are
eligible, while remote/unknown endpoints are blocked by the zero-cost policy.
This does not yet retrofit every legacy tool in the repository.

## Implemented dual-path Media Gateway

1. After script and character-bible approval, `core/media_delivery.py`
   presents an explicit choice between central internet intake and external ZIP.
2. The central path uses the optional Commons adapter and remains subject to
   internet availability, runner quotas, and human license/relevance review.
3. If central intake fails, the system can offer the external ZIP path again;
   no automatic fallback or provider switch occurs.
4. The external path creates a scene-specific prompt ZIP from the approved
   script and character bibles, including the exact project/scene folder tree.
5. An external image tool returns a ZIP preserving the original trusted
   `request.json` and adding a media manifest.
6. The dedicated `core/media_package_extractor.py` service loads the original
   trusted request, validates the returned ZIP through the canonical importer,
   and places only approved manifest-listed image payloads into exact
   project/scene folders. It never blindly extracts the archive.
7. Imported files land in
   `projects/<project_id>/media/scenes/<scene_id>/assets/`; all assets begin
   in pending human review.
8. The CLI now calls the transport-neutral Media Package Extractor. A live
   Telegram/dashboard upload endpoint and authenticated GitHub commit/push
   adapter are still future work, not implemented.

## Implemented Discovery-to-script path

1. `tools/run_discovery.py` runs eight specialist prompts sequentially on one
   local OpenAI-compatible model server.
2. The output remains unapproved. Any failed role forces
   `discovery_incomplete`.
3. `tools/approve_discovery.py --approve` records explicit approval only when
   all eight roles completed and the brief is complete.
4. `tools/run_script_draft.py` refuses unapproved input, creates a structured
   script draft, and retains a fact-check queue for unverified research.
5. The script remains a draft and is never automatically approved for
   production or publication.
6. The approved Discovery Room wrapper can also feed the scene-media intake
   through `--approved-discovery`.

## Important unverified boundaries

- The local model client and the specialist/script stages have mocked tests,
  but no actual local model server has been run end-to-end.
- The media intake has not yet produced a manually inspected real artifact.
- GitHub Actions runners have quotas and are not unlimited free compute.
- The local model server and model weights must be installed separately.
- Media license metadata and factual source claims still require human review.
- No final video has yet been rendered by this new end-to-end path.
