# Shared Agent Instructions — Multi-Project Workspace

All agents must read this file before acting. The repository hosts two separate downstream projects: MeelliToon and Noktebin. The project content map is `docs/PROJECT_CONTENT_MAP.md`; it is the authoritative directory and routing guide.

## 1. Scope and change safety
- Read this file and the project content map before every task.
- Preserve project isolation. Never mix MeelliToon and Noktebin assets, scripts, prompts, research, or publishing data.
- Make the smallest change that satisfies the task. Do not silently change approved creative or technical decisions.
- Never expose credentials, API keys, tokens, or private data.
- No paid API, paid compute, publishing, destructive operation, or merge without explicit user approval.

## 2. Project routing
- MeelliToon / children's animation → ONLY `assets/meellitoon/` and `data/meellitoon/`.
- Noktebin / research, news, explainers, editorial content → ONLY `assets/noktebin/` and `data/noktebin/`.
- Ninja collection → `assets/visual-library/ninja/Noktebin_Ninja_Visual_Asset_Library/`; it is a separate Noktebin collection, not MeelliToon.
- Shared orchestration code, skills, and tests → `tools/`, `skills/`, `tests/`, `.github/`.

## 3. Mandatory asset workflow
1. Identify the project and read `docs/PROJECT_CONTENT_MAP.md`.
2. Search the correct manifest and approved library before generating or downloading assets.
3. Reuse APPROVED/CANONICAL assets first.
4. Save new outputs as drafts; never overwrite canonical assets without explicit owner approval.
5. Record each reusable asset with stable ID, path, source/method, rights, version, and status.
6. Human review is mandatory; agents cannot self-approve or publish.

## 4. Evidence and quality
- Distinguish verified facts, estimates, analysis, and opinion in Noktebin content.
- Every factual chart must preserve its source dataset.
- External media must carry attribution and rights status.
- AI-generated illustrations must not be represented as documentary evidence.
- MeelliToon must preserve approved character identity and the established children's 2D style.
- Never claim an artifact exists until its exact file path has been verified.

## 5. Required final report
Report the project, exact paths read/created/changed, assets reused or generated, validation performed, remaining unknowns, and human-review status.