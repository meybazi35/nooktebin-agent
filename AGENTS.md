# Shared Agent Instructions — Multi-Project Workspace

All agents must read this file before acting. The repository hosts two separate downstream projects: MeelliToon and Noktebin. The project content map is `docs/PROJECT_CONTENT_MAP.md`; it is the authoritative directory and routing guide.

## Mandatory routing
- MeelliToon / children's animation → ONLY `assets/meellitoon/` and `data/meellitoon/`.
- Noktebin / research, news, explainers, editorial content → ONLY `assets/noktebin/` and `data/noktebin/`.
- Ninja collection → `assets/visual-library/ninja/Noktebin_Ninja_Visual_Asset_Library/` (Noktebin collection, separate from MeelliToon).
- Shared orchestration code → `tools/`, `skills/`, `tests/`, `.github/`.

## Mandatory workflow
1. Read `docs/PROJECT_CONTENT_MAP.md` before locating or writing project content.
2. Search the relevant asset manifest and approved library before generating new media.
3. Reuse APPROVED/CANONICAL assets before requesting new generation.
4. Save drafts separately; never overwrite canonical files without explicit owner approval.
5. Record every reusable asset in the matching project's manifest.
6. Preserve provenance, source/rights, version, and approval state.
7. If project ownership or destination is unclear, stop and ask.
8. Agents cannot self-approve assets or publish content. Human review is required.

## Safety and cost
- Never expose API keys, tokens, credentials, or private data.
- No paid API, paid compute, publishing, destructive change, or merge without explicit user approval.
- Never claim an image/video file exists until the exact file path has been verified.
- Report actual changed paths, test outcomes, and remaining unknowns.
