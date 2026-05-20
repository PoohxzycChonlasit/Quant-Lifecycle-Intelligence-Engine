# Staleness Pressure Model

## Purpose

Define how continuity staleness should be detected and routed.

## Staleness Signals

- frontier has unresolved questions but no recent session review
- proposal remains DRAFT without operator review
- contradiction remains unresolved across sessions
- compact state references old assumptions
- linked replay evidence has not been reviewed

## Pressure Levels

- `LOW`: recent review exists
- `MEDIUM`: review age uncertain
- `HIGH`: active frontier lacks session carry-forward
- `BLOCKING`: stale assumption could contaminate promotion or proposal routing

## Review Cadence

- Daily: compact-state and highest pressure frontier
- Weekly: unresolved contradictions and stale proposals
- On demand: operator-triggered session review

## Related Links

- [[ENTITY_CONTINUITY_DRIFT]]
- [[FRONTIER_CONTINUITY_GAPS]]
- [[SESSION_END_REVIEW_MODEL]]

## Timestamp

Added: 2026-05-19 (Phase 27)
