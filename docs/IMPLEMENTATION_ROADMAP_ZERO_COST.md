# Zero-cost implementation roadmap

This roadmap applies to the shared studio core, not to one channel.

| Stage | Deliverable | Exit check |
|---|---|---|
| 0 | Cost policy and provider inventory | No paid provider can be selected by default |
| 1 | Production Discovery Room | All specialist outputs merge into one approved brief |
| 2 | Shared media acquisition | Assets are licensed, deduplicated, and traceable |
| 3 | Offline production adapters | Local tools run without paid APIs |
| 4 | Phone/cloud orchestration | A complete run can be started and retrieved from Android |
| 5 | End-to-end test | One small project completes within free/local resources |

## Current verified starting point

The existing repository already contains editorial agents, visual production
modules, audio/technical-QC utilities, and manual GitHub Actions workflows.
Some integrations are optional but can use paid or quota-limited providers.
The existing offline editorial fallback is deterministic Python logic, not a
local language model.

## First implementation slice

The first slice adds a provider cost policy that can be unit-tested without
internet, credentials, or third-party packages. It intentionally blocks
freemium, paid, and unknown providers. The policy does not yet retrofit every
legacy integration; that migration must be done module by module with tests.
