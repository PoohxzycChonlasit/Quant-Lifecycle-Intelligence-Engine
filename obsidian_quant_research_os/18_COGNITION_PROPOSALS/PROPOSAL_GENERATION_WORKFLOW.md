# Proposal Generation Workflow

## Purpose

Define how Hermes should assist proposal generation without crossing into autonomous research execution.

## Workflow

1. Load [[QUANT_OS_COMPACT_STATE]].
2. Select one active frontier from `05_ACTIVE_FRONTIERS/`.
3. Map canonical entities using `17_CANONICAL_ENTITIES/`.
4. Check contradiction links.
5. Check lineage completeness with [[LINEAGE_SCHEMA]].
6. Draft one proposal with status `DRAFT`.
7. Route proposal to operator review.

## Proposal Structure

- research question
- source lineage
- frontier pressure
- contradiction pressure
- evidence gap
- next safe cognition action
- explicit non-authority

## Prohibited Actions

- no replay execution
- no autonomous approval
- no FACT promotion
- no runtime mutation
- no uncontrolled agent spawning

## Related Links

- [[RESEARCH_PROPOSAL_TEMPLATE]]
- [[PROPOSAL_REVIEW_LIFECYCLE]]
- [[PROPOSAL_CONFIDENCE_MODEL]]

## Timestamp

Added: 2026-05-19 (Phase 27)
