# Project routing contract

The central workspace registers independent downstream projects. A request must resolve
to exactly one project before any agent, asset, script, or publishing data is loaded.

| Project | Audience | Content | Status |
|---|---|---|---|
| Noktebin | Persian-speaking technology/media audience | Evidence-first editorial shorts | Research + studio draft pipeline implemented; provider-gated |
| MeelliToon | Children ages 3–9 | English educational/storytelling animation | Project instructions and asset map exist; production pipeline not integrated |

## Isolation rules
- Noktebin uses only `assets/noktebin/` and `data/noktebin/`.
- MeelliToon uses only `assets/meellitoon/` and `data/meellitoon/`.
- Shared orchestration code belongs in `tools/`, shared tests in `tests/`.
- Unknown project names fail closed. No default fallback from one brand to another.
- A registered project is not automatically production-ready. The registry reports its pipeline status.
- The current production-room runner accepts Noktebin only. MeelliToon must not be sent through Noktebin's editorial script or visual pipeline.

## Next MeelliToon integration requirements
1. Load MeelliToon's character bible, production standards, and asset manifest.
2. Add a dedicated children's idea/script/storyboard workflow.
3. Require identity/continuity checks against approved character references.
4. Connect an appropriate render pipeline and audio workflow.
5. Keep all generated assets in draft status until the owner reviews them.
