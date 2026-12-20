# Local model runtime connection

The existing Noktebin pipeline can now connect to an OpenAI-compatible model
server already running on the same device. The connection is local-only and
does not require an API key.

## Environment

Set these variables in the process that launches the pipeline:

- `NOKTEBIN_LLM_BASE_URL=http://127.0.0.1:1234/v1`
- `NOKTEBIN_LLM_MODEL=<the exact model identifier reported by the server>`
- Leave `NOKTEBIN_LLM_API_KEY` unset.

The endpoint must resolve to `localhost`, `127.0.0.1`, or `::1`. Remote
endpoints are classified as unknown and blocked by the zero-cost policy,
even when a key is configured. Brave Search is also remote and remains
blocked by default.

## Current limitations

- The model server and model weights must already be installed and running.
- The repository does not download model weights or start a model server.
- Compatibility requires an OpenAI-style `/chat/completions` endpoint that
  returns a JSON object in the assistant message.
- The six existing Noktebin agents still begin with deterministic Python
  drafts; the local model improves those drafts in sequence. This is not yet
  the eight-role Discovery Room runtime.
- Hardware capacity, response speed, and model quality depend on the device.
- The local connection path is covered by configuration and mocked pipeline
  tests; an actual model-server end-to-end run has not yet been performed.

## Direct CLI

From the repository root:

```bash
python tools/run_pipeline.py brief.json output.json
```

The pipeline output includes `llm_policy` and `search_policy` decisions.
If the local server is unavailable, the pipeline falls back to deterministic
agents and records the fallback. It never approves publication automatically.


## Shared Discovery Room

The reusable eight-seat Discovery Room can use the same local server through
`core.local_model_client.LocalModelClient` and
`core.discovery_runner.run_discovery_round`. Each seat receives a distinct
specialist prompt in sequence. This is one local model performing eight
role-conditioned passes, not eight independent models.

The runner does not browse the web, does not create the final script, and
never sets `user_approved` to true. If any role fails, the Discovery Brief is
forced to `discovery_incomplete` and the script remains locked.


## Run the Discovery Room from a local terminal

Create an input JSON file:

```json
{
  "project_id": "my-project",
  "topic": "The subject to investigate",
  "known_answers": {},
  "user_constraints": ["Preserve the user's premise"]
}
```

Set the local endpoint and exact model identifier, then run:

```bash
export NOKTEBIN_LLM_BASE_URL=http://127.0.0.1:1234/v1
export NOKTEBIN_LLM_MODEL=your-local-model-id
python tools/run_discovery.py input.json discovery-output.json
```

The output contains all specialist proposals, role failures, the Discovery
Brief, and its approval state. A successful discovery round is still
unapproved; the user must review and explicitly approve it before the script
can be unlocked. On Android/Termux, the same CLI can be used if a compatible
local model server is already running and accessible through loopback.


## Explicit approval and media handoff

After reviewing the Discovery Room output, the user must explicitly run:

```bash
python tools/approve_discovery.py --approve discovery-output.json approved-discovery.json
```

The approval command refuses to proceed unless all eight specialist roles
completed, there are no failed roles, and the brief is marked
`discovery_complete`. It does not write or approve a final script; it records
the user's explicit approval of the discovery brief and unlocks the next
production stage.

The resulting wrapper can be handed directly to the media intake tool:

```bash
python tools/media_intake.py --approved-discovery approved-discovery.json --limit 5
```

Review the discovery proposals and approve them only when they are acceptable.
The media package still requires a separate human review of relevance,
license, attribution, and evidence suitability.


## Draft the script after approval

Once `approved-discovery.json` exists, run:

```bash
python tools/run_script_draft.py approved-discovery.json script-draft.json
```

This stage refuses unapproved or incomplete Discovery Briefs before calling
the model. It validates that the model returns a title, hook, and structured
scenes. It carries forward scene-media requirements and creates a fact-check
queue for all research findings not explicitly verified. The output is always
`script_draft`, never approved; a separate human review/approval step is still
required before production or publication.
