# Frontier Memory Ledger

## Purpose

Track frontier aging, pressure changes, evidence gaps, and review history over time.

## Governance Status

- status: `FRONTIER_MEMORY_LEDGER`
- authority: `ADVISORY_ONLY`
- update_discipline: `APPEND_FIRST`
- auto_priority_mutation: `NO`

## Linked Frontiers

- [[FRONTIER_EV_BLINDNESS]]
- [[FRONTIER_LIFECYCLE_TIMING]]
- [[FRONTIER_OBSERVABILITY]]
- [[FRONTIER_CONTINUITY_GAPS]]
- [[FRONTIER_CONTRADICTION_PRESSURE]]

## Memory Fields

- frontier_id
- prior_pressure
- current_pressure
- evidence_gap_status
- contradiction_pressure_status
- stale_age
- last_operator_review
- next_review_hint

## Ledger Discipline

Each entry should preserve prior state and append a new observation. Hermes may summarize aging and pressure, but it must not silently rewrite frontier conclusions.

## 2026-05-19 Initial Entry

Frontier memory is initialized from governed frontier and pressure notes. Highest attention remains contradiction pressure and EV blindness lineage, both requiring operator review before promotion.

