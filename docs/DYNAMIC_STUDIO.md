# Noktebin Dynamic Studio — staged implementation

## Shared Resource Hub

The resource catalogue supports project-scoped resources and a global catalogue. Resources without a project ID are shared across projects; project resources are visible only to that project plus global entries.

Each resource can record:
- Type: fonts, images, video, audio, music, sound effects, icons, motion templates, documents, official docs, GitHub repositories, palettes and logos.
- Source URI, source name, retrieval date, provenance URL, summary/excerpt and reliability label.
- License, contributor, topic tags and search tags.
- Review status, reviewer identity and review timestamp.

New resources default to pending_review. Agent search returns approved resources only. Pending resources are visible in the human review inventory but are not returned as reusable assets. Only a human reviewer can approve, reject or archive a resource. Provenance and license details are recorded as supplied; the hub does not independently verify URLs, licenses or claims.

The agent tool registry exposes read-only search_shared_resources and deduplicated request_missing_asset. Agents cannot approve, delete, or change resource licensing. Resource URIs are metadata only: this hub does not fetch arbitrary URLs or execute uploaded content.

Example:
- Register a font with kind=font, license=OFL-1.1, tags=[persian,sans,motion], topics=[typography].
- Record provenance.url, retrieved_at, provenance.summary, provenance.excerpt and reliability=primary.
- Keep the new entry pending_review.
- A human reviewer approves it after checking the source and license.
- Agents can then find it using the current project scope and the global catalogue.

## The 13 editorial roles
The role catalogue is in tools/studio/roles.py. The project manager is a coordinator and is not counted as a fourteenth editorial member. Full-room mode activates all 13 roles; focused mode selects a subset by task tags.

## Model connection (optional)
Reuse the repository's OpenAI-compatible environment convention:
- NOKTEBIN_LLM_API_KEY
- NOKTEBIN_LLM_MODEL
- NOKTEBIN_LLM_BASE_URL
- NOKTEBIN_STUDIO_DB
- NOKTEBIN_STUDIO_MAX_MODEL_CALLS

No API key is created, stored or enabled by the code. Without credentials, a session is explicitly marked blocked_provider_not_configured.

## Collaboration contract
Each model-backed role receives the shared transcript, selected roster, approved shared resources and open asset requests. It may send contributions, critiques, requests and revisions to another role or the whole team. Subsequent roles see prior messages. Calls are capped.

## Missing assets
Duplicate asset requests are merged by project and request key, preserving the requesting role list. The human-facing upload and approval interface is still a separate deployment task; assets should be registered as pending review first.

## Human review and publication
Every project remains requires_human_review=true and publication_approved=false. This engine does not render video, publish posts, access YouTube/Instagram analytics, or autonomously create missing media.

## Run
python tools/run_studio.py "بررسی یک ادعای فناوری" 15
python -m unittest discover -s tests -v

## Current boundary
The LangGraph adapter is an orchestration graph; durable project data is held in SQLite. A production deployment still needs a hosted runner/API, authenticated upload endpoint, explicit resource approval UI, and monitoring. GitHub Actions can run bounded jobs but is not a permanently running interactive agent service.
