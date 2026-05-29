# Archive Loop

Phase: PH69E
Status: READ_ONLY_DESIGN
Research state: PLANNING

## Purpose

The archive loop defines how Hermes may identify future archive candidates for operator review. This is planning only: it does not move, rename, delete, relink, archive, execute, mutate runtime, run replay, or promote truth.

## Archive States

```text
ACTIVE -> REVIEW -> STALE -> FROZEN -> ARCHIVED
```

## Archive Classes

| Archive Class | Archive Criteria | Freeze Rule | Retention | Review Requirement | Operator Action | Archive Path |
|---|---|---|---|---|---|---|
| CHECKPOINT | phase checkpoint superseded and no active review dependency | freeze after phase handoff exists | retain indefinitely as phase audit | operator confirms checkpoint is no longer active | approve future archive candidate | `archive/checkpoint/` |
| HANDOFF | handoff superseded by later phase and no open dependency | freeze immediately after next phase starts | retain indefinitely as transition record | operator confirms handoff remains referenced | approve future archive candidate | `archive/handoff/` |
| DIGEST | daily or weekly digest is superseded by newer digest and decisions captured | freeze after digest period closes | retain rolling digest history | operator confirms no unresolved action is hidden | retain, summarize, or mark archive candidate | `archive/generated/` |
| REVIEW | review note exits active decision path | freeze after operator decision or deferral is recorded | retain while linked contradiction/watchlist is active | operator confirms review is inactive | retain active, freeze, or mark archive candidate | `archive/review/` |
| FRONTIER | frontier is stale, superseded, invalidated, or linked into a proposal | freeze after lineage and contradiction links are preserved | retain frontier lineage | operator confirms no active proposal depends on it | retain, refresh, or mark archive candidate | `archive/frontiers/` |
| WATCHLIST | watch target is resolved, superseded, or inactive beyond review window | freeze after final watchlist status is captured | retain watch lineage and final state | operator confirms target is inactive | retain, refresh, or mark archive candidate | `archive/review/` |
| EXTERNAL_RESEARCH | external source is deduped, superseded, low-confidence, or no longer active | freeze after source, confidence, and dedup lineage are recorded | retain source provenance | operator confirms no active cognition link depends on it | retain, compress, or mark archive candidate | `archive/generated/` |

## Outputs

- `archive_class_count`: `7`
- `archive_states`: `5`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69F checkpoint`

## Safety

Docs only. No runtime reads. No replay. No execution. No archive action. No file moves. No executable approval. No truth promotion.
