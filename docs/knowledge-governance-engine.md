# Knowledge Governance Engine

## Purpose
Make shared knowledge a required part of agent execution rather than a suggestion in a prompt.

## Enforcement layers
1. **Contract registry:** each agent has required and critical knowledge domains.
2. **Preflight:** the orchestrator loads the pack before the agent runs; missing/empty domains stop execution.
3. **Instruction injection:** the agent receives project-specific knowledge plus global precedence rules.
4. **Receipt:** each agent returns domain names, versions, applied rule groups and exceptions.
5. **Structural gate:** pipeline blocks outputs with missing domains or missing versions.
6. **Semantic QC:** a separate reviewer checks whether the actual output follows the rules. A receipt alone is not proof of semantic compliance.
7. **Learning loop:** approved human corrections become versioned knowledge updates, tests and regression cases.

## Rule precedence
Safety and legal constraints > user-approved brief > project canon > specialist knowledge > creative preference.

If a lower-priority preference conflicts with a higher-priority constraint, preserve the higher-priority rule and report the conflict. Never silently rewrite user-approved story content.

## Initial contracts
| Agent | Required domains |
|---|---|
| visual-art-director | visual style, camera, action motion, character performance |
| visual-storyboard | camera, action motion, character performance |
| visual-prompt-builder | visual style, camera, action motion, character performance |
| audio-director | audio |

## Honest limits
- This engine can guarantee that the correct knowledge payload is loaded and that a structurally valid receipt is present.
- It cannot mathematically guarantee that an LLM follows every semantic rule.
- Semantic compliance requires independent QC, measurable constraints and human review for high-impact creative decisions.
- No fine-tuning or paid model call is performed by this module.
