# Persistent Knowledge History

The `Persistent Knowledge History` workflow consolidates compact audit events across separate GitHub Actions runs.

## Source artifact contract

A production workflow that wants its runs included should upload an artifact named `knowledge-audit-events` containing a JSONL file with the same compact event schema written by `tools/knowledge_event_store.py`. Do not upload prompts, source dialogue, complete agent outputs, credentials, or raw evidence.

## Consolidate a source run

1. Open Actions → Persistent Knowledge History → Run workflow.
2. Enter the source workflow's run ID.
3. Keep the artifact name as `knowledge-audit-events`, unless the producer used another name.
4. Run the workflow.

The workflow downloads the artifact, merges it into the rolling history, removes exact duplicates, rebuilds JSON and Persian Markdown dashboards, and uploads a consolidated artifact.

## Persistence and retention

- A rolling GitHub Actions cache is restored and saved on each run.
- A twice-weekly scheduled run refreshes the cache and republishes the current history.
- Each consolidated history artifact is retained for 90 days.
- Cache storage is an acceleration layer, not a permanent database. GitHub may evict inactive caches. The 90-day artifacts are the recovery/export layer; download a consolidated artifact before its expiry if a long-term external archive is needed.
- The workflow does not modify repository source files or merge pull requests.

## Current integration status

The Noktebin economic motion-graphics workflow now exports the compact event JSONL inside its draft artifact and calls this collector as a dependent reusable-workflow job. This wiring is committed but still requires a successful end-to-end Actions run to prove the artifact handoff and cache restoration. Other producers must implement the same artifact contract. Do not interpret an empty archive as evidence of zero failures or successful agent behavior.

## Producer workflow integration example

After the producer creates `knowledge-audit-events.jsonl`, upload it:

```yaml
- name: Upload audit events for history collection
  uses: actions/upload-artifact@v4
  with:
    name: knowledge-audit-events
    path: path/to/knowledge-audit-events.jsonl
    if-no-files-found: error
    retention-days: 30
```

Then call the collector as a reusable workflow job after the producer job completes:

```yaml
jobs:
  produce:
    # ... create the JSONL file and upload the artifact above ...

  collect:
    needs: produce
    uses: ./.github/workflows/persistent-knowledge-history.yml
    with:
      source_run_id: ${{ github.run_id }}
      source_artifact_name: knowledge-audit-events
```

The collector is a reusable workflow, so it must be invoked at the job level, not under `steps`.

## Wired producer: Noktebin economic motion graphics

The economic motion workflow now runs the editorial pipeline, then the three visual specialists, and writes the compact event file to `artifacts/knowledge-audit-events.jsonl`. That file is included in the existing draft artifact `noktebin-inflation-motion-draft`. A dependent reusable-workflow job then downloads that artifact by the current run ID and consolidates its event into the rolling archive.

This connection is committed on the feature branch. It has not yet been executed end-to-end, so successful cross-job artifact transfer and cache restoration remain unverified until a real Actions run completes.

## Quality review events

The shared event store can also append compact `agent_quality_review` records. The history merger keeps these records alongside knowledge-audit events and publishes separate quality dashboard files (`*-quality.json` and `*-quality.md`). Only explicitly human-approved scores enter quality trends; pending model assessments remain excluded. See `docs/agent-quality-evaluation.md` for the rubric and interpretation rules.
