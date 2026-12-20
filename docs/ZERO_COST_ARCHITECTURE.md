# Zero-mandatory-cost studio architecture

## Scope

This is a reusable core for multiple independent projects, including Noktebin
and MeelliToon. Project-specific agents and brand rules remain separate
modules. The core provides shared policies, orchestration contracts, media
provenance, and offline execution boundaries.

## Non-negotiable cost rule

- No paid API, paid model, paid storage, or paid automation is required for a
  normal workflow.
- No billing activation or payment method is required as a hidden prerequisite.
- Freemium services are treated as non-guaranteed and blocked by default.
- Any future optional integration must declare its cost class, quotas,
  credential needs, network needs, and a no-service fallback before use.
- No external provider is called merely because a key happens to exist.
- Never store credentials in source control, briefs, logs, or artifacts.

The initial policy implementation is in `core/cost_policy.py`. It is metadata
and enforcement logic only; it does not call providers.

## Execution layers

1. **Project layer** — independent project profiles, briefs, brand bibles,
   editorial policies, and project-specific agents.
2. **Shared agent layer** — role contracts, handoff schemas, critic/reviewer
   roles, and coordinator/orchestrator.
3. **Provider-neutral runtime** — selects only eligible local or guaranteed
   no-payment tools. Provider adapters are replaceable.
4. **Media layer** — search, download, licensing/provenance manifest,
   normalization, FFmpeg assembly, and technical quality checks.
5. **Interface layer** — phone-friendly manual GitHub Actions first; a local
   Android/Termux controller can be added without making it mandatory.
6. **Artifact layer** — downloadable outputs with source manifests and
   reproducible run metadata.

## Honest capability boundaries

- A deterministic Python agent is not an LLM.
- A local open-weight model requires compatible hardware, memory, and disk.
- GitHub-hosted runners are quota-limited and are not permanent free compute.
- Public media search does not grant reuse rights. Each asset needs a checked
  license and attribution record.
- Free image/video generation is quota- and hardware-dependent; no unlimited
  hosted generation is promised.
- Offline mode can run deterministic logic and local models that are already
  installed; it cannot provide live web facts without connectivity.

## Delivery sequence

### Phase 0 — guardrails and inventory
Cost policy, capability inventory, provider classification, secrets audit,
and baseline tests.

### Phase 1 — shared production discovery
Reusable discovery brief, specialist role contracts, orchestrator, and a
human-readable approval gate. No final script is generated until discovery is
complete.

### Phase 2 — free media acquisition
Provider adapters for public-domain/appropriately licensed repositories,
download validation, deduplication, per-scene folders, and a provenance
manifest. No scraping that bypasses access controls or licenses.

### Phase 3 — offline production tools
Local TTS/image/video options, FFmpeg assembly, subtitles, and technical QC.
Large model weights are optional downloads, not repository dependencies.

### Phase 4 — phone control and end-to-end validation
Manual cloud run within published quotas, artifact packaging, and a documented
local/offline path.

## Acceptance criteria

- The standard-library test suite runs without provider credentials.
- No paid provider is invoked in default mode.
- Every external asset is accompanied by source and license metadata.
- Every generated artifact records the tools and modes used.
- Missing internet, missing credentials, and unavailable providers fail closed
  or use a clearly labelled local/deterministic fallback.
- The system never labels deterministic output as model-generated.
- No production/publishing action happens without the user's approval.


## Runtime provider gate (implemented)

The existing Noktebin pipeline now evaluates providers before any network call:
- A loopback OpenAI-compatible model endpoint (`localhost`, `127.0.0.1`, or
  `::1`) is classified as local and can run without an API key.
- A remote LLM endpoint is classified as unknown and blocked by the default
  zero-cost policy, even if an API key is present.
- The current Brave Search adapter is remote and credentialed, so it is
  blocked by default. A configured key does not override the cost policy.
- Credentials are blocked by the default runtime policy. The local model path
  is intended to run without them.
- Pipeline output records each provider decision and the reason for blocking.
  Deterministic agents continue with a clearly labelled fallback.

This is a deliberately conservative first gate. It does not yet discover or
install local model runtimes, download model weights, or guarantee that the
device has enough RAM/VRAM. The user must install and start a compatible local
server and model separately. The pipeline only connects to a server already
running on loopback.
