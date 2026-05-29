# PH69E Archive Loop

Status: COMPLETE
Mode: READ_ONLY_DOCS_ONLY
Research state: PLANNING
Expected next phase: PH69F checkpoint

## Context

PH69A defined the cognition loop. PH69B defined watchlists. PH69C defined daily and weekly digests. PH69D defined operator notifications. PH69E defines archive loop planning for future operator-approved cleanup without moving, deleting, renaming, relinking, or archiving files.

## Archive Classes

| Archive Class | Freeze Rule | Operator Action | Archive Path |
|---|---|---|---|
| CHECKPOINT | freeze after phase handoff exists | approve future archive candidate | `archive/checkpoint/` |
| HANDOFF | freeze after next phase starts | approve future archive candidate | `archive/handoff/` |
| DIGEST | freeze after digest period closes | retain, summarize, or mark archive candidate | `archive/generated/` |
| REVIEW | freeze after operator decision or deferral | retain active, freeze, or mark archive candidate | `archive/review/` |
| FRONTIER | freeze after lineage and contradiction links are preserved | retain, refresh, or mark archive candidate | `archive/frontiers/` |
| WATCHLIST | freeze after final watchlist status is captured | retain, refresh, or mark archive candidate | `archive/review/` |
| EXTERNAL_RESEARCH | freeze after source, confidence, and dedup lineage are recorded | retain, compress, or mark archive candidate | `archive/generated/` |

## Archive States

| State | Meaning |
|---|---|
| ACTIVE | still in current cognition flow |
| REVIEW | requires operator inspection |
| STALE | low activity but link risk may remain |
| FROZEN | final state preserved and no active dependency |
| ARCHIVED | future archive phase result, not performed by PH69E |

## Outputs

- `archive_class_count`: `7`
- `archive_states`: `5`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69F checkpoint`

## Safety

- Docs only.
- No runtime reads.
- No replay.
- No execution.
- No archive action.
- No file moves.
- No executable approval.
- No truth promotion.
- No push.
