# Pressure Signal Classification

## Purpose

Classify attention-pressure signals used by the frontier pressure system.

## Signal Classes

| Signal | Meaning | Example |
|---|---|---|
| frontier pressure | active unresolved questions and research value | [[FRONTIER_EV_BLINDNESS]] |
| contradiction pressure | unresolved conflicts block promotion | [[ENTITY_CONTRADICTION_PRESSURE]] |
| staleness pressure | continuity drift risk | [[ENTITY_CONTINUITY_DRIFT]] |
| evidence gap pressure | missing replay or lineage evidence | [[ENTITY_REPLAY_STARVATION]] |
| operator attention pressure | requires human judgment now | [[OPERATOR_ATTENTION_ROUTING]] |

## Classification Levels

- `LOW`: informational
- `MEDIUM`: should be reviewed during normal cadence
- `HIGH`: should be routed into next session
- `BLOCKING`: blocks promotion or proposal advancement

## Governance Boundary

Pressure classification routes cognition only. It does not authorize execution.

## Related Links

- [[FRONTIER_PRIORITY_MODEL]]
- [[PROPOSAL_CONFIDENCE_MODEL]]
- [[CONTRADICTION_REVIEW_GUIDE]]

## Timestamp

Added: 2026-05-19 (Phase 27)
