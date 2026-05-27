# Obsidian Recovery Model

## Scope

Recovery model for future normalization failures. This document is advisory only.

## Recovery Phases

### Phase R0: Freeze

Stop migration immediately. Record git status, current command, affected paths, and operator context.

### Phase R1: Identify Failure Type

| failure type | examples |
|---|---|
| path failure | moved file missing, duplicate path, wrong destination |
| link failure | wiki link broken, absolute path stale, dashboard reference stale |
| dashboard failure | dashboard points to old or missing source |
| index failure | old index stale, destination index missing |
| archive failure | active note archived, archive registry mismatch |
| active review failure | active contradiction/session/executable link broken |

### Phase R2: Restore By Manifest

Use the approved old path -> new path map to restore the affected batch only. Do not perform broad resets unless explicitly approved.

### Phase R3: Link Recovery

Recover broken links in this order:

1. active contradiction links,
2. SESSION_EDGE review links,
3. executable blocker links,
4. dashboard links,
5. master index links,
6. archive/index links.

### Phase R4: Dashboard Recovery

Restore dashboard references from the pre-migration dashboard snapshot. Validate master dashboard, operator dashboard, contradiction dashboard, SESSION_EDGE dashboard, executable dashboard, and archive dashboard surfaces.

### Phase R5: Index Recovery

Restore source indexes first, then destination indexes. If old-path redirect/index notes were created, validate they point to the intended future location.

### Phase R6: Archive Rollback

Archive rollback must verify:

- active notes were not archived,
- archive manifest matches files,
- registered duplicates remain excluded from active metrics,
- no contradiction or executable blocker state changed.

### Phase R7: Validation

Run the safe validation order from `OBSIDIAN_ROLLBACK_PLAN.md`. Do not resume migration until operator approves.

## Recovery Batches

| batch | recovery target | priority |
|---|---|---|
| active review | contradiction and SESSION_EDGE | highest |
| executable state | blockers, unlock, approval, farming | highest |
| dashboard/master | operator navigation | high |
| archive/compression | metric exclusion and archive semantics | high |
| external research | high-link source material | high |
| memory/decision | graph and memory lineage | high |
| frontier/runtime mapping | lower-density planning docs | medium |
| phase-freeze | checkpoint/handoff files | medium |

## Rollback Readiness

`NOT_READY`

Recovery model exists, but future migration still needs exact manifests, snapshots, and operator approval.

## Safety

No recovery action is authorized by this model.
