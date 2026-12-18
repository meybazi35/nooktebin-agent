# Four-character sample match

Generate the provider-neutral JSON package:

\`\`\`bash
python examples/cartoon-combat/generate_sample_match.py
\`\`\`

The example contains two teams of two original elemental sticker characters,
seven continuous shots, multiple camera framings, a declared winner, and a
harmless visual-reveal finale. The script runs the structural auditor before
export. It does not render video, call a provider, upload reference media, or
spend credits. Human review remains required.

The GitHub Actions workflow publishes the generated JSON as a downloadable
artifact after the regression tests pass.
