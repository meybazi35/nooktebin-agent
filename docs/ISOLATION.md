# Isolation and change-safety policy

This repository is a separate GitHub repository: `meybazi35/nooktebin-agent`.

The following repositories are out of scope and must never be edited by this project:
- `meybazi35/nooktebin-studio`
- `meybazi35/nooktebin-voice`
- `meybazi35/openmotion`

Rules:
1. Do not add these repositories as submodules, remotes, or workflow targets.
2. Do not use cross-repository tokens or permissions.
3. Keep Actions permissions read-only unless a future, explicitly approved feature requires more.
4. Never run workflows in another repository.
5. Before any destructive operation, inspect the exact target and obtain explicit approval.
6. Changes in this repository must use its own commits and default branch.
