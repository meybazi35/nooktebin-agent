# Noktebin Dynamic Studio — staged implementation

## Selected runtime
LangGraph is the optional orchestration runtime. The core studio remains importable without it; install with:

```bash
python -m pip install -r requirements-agent-runtime.txt
```

The graph has explicit project creation, multi-agent deliberation and finalization nodes. Project state, messages, resources and asset requests are persisted independently in SQLite so the native fallback and LangGraph adapter share the same records.

## The 13 editorial roles
The role catalogue is in `tools/studio/roles.py`. The project manager is a coordinator and is not counted as a fourteenth editorial member. Full-room mode activates all 13 roles; focused mode selects a subset by task tags.

## Model connection (optional)
Reuse the repository's OpenAI-compatible environment convention:
- `NOKTEBIN_LLM_API_KEY`
- `NOKTEBIN_LLM_MODEL`
- `NOKTEBIN_LLM_BASE_URL` (defaults to OpenAI-compatible API URL)
- `NOKTEBIN_STUDIO_DB` (SQLite path)
- `NOKTEBIN_STUDIO_MAX_MODEL_CALLS` (default 30)

No API key is created, stored or enabled by the code. Without credentials, a session is explicitly marked `blocked_provider_not_configured`; it does not fabricate a discussion or pretend that deterministic templates are autonomous agents.

## Collaboration contract
Each model-backed role receives the shared transcript, selected roster, shared resource catalogue and open asset requests. It may send a contribution/critique/request to another role or the whole team. Subsequent roles see the message. Two rounds are used by default; round two is for critique and revision. Calls are capped.

## Shared resources and missing assets
Resources are stored with title, kind, URI, description, source, license, review status and metadata. Agent tool calls are allow-listed: `search_shared_resources` and `request_missing_asset`. No shell, arbitrary network access or file deletion is exposed to agents. Duplicate asset requests are merged by project and request key, preserving the requesting role list.

User-supplied assets should be registered as `pending_review`; only a human reviewer should mark them approved. Do not treat generated or third-party assets as cleared for reuse without checking their rights.

## Human review and publication
Every project remains `requires_human_review=true` and `publication_approved=false`. This engine does not render video, publish posts, access YouTube/Instagram analytics, or autonomously create missing media. It can collect asset specifications and resume deliberation after assets are registered.

## Run
```bash
python tools/run_studio.py "بررسی یک ادعای فناوری" 15
python -m unittest discover -s tests -v
```

## Current boundary
The LangGraph adapter is an orchestration graph; durable project data is held in SQLite. A production deployment still needs a hosted runner/API, authenticated upload endpoint, explicit resource approval UI, and monitoring. GitHub Actions can run bounded jobs but is not a permanently running interactive agent service.
