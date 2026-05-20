# Proposal Confidence Model

## Purpose

Define confidence levels for assisted cognition proposals.

## Confidence Levels

- `weak_signal`: evidence exists but is unreviewed or incomplete.
- `candidate`: proposal has enough structure for operator review.
- `provisional`: operator-reviewed but missing contradiction or OOS clearance.
- `contradictory`: contradiction pressure is active.
- `fact_candidate`: requires explicit operator promotion workflow; proposal itself cannot promote.

## Pressure Inputs

- frontier pressure from [[FRONTIER_PRIORITY_MODEL]]
- contradiction pressure from [[PRESSURE_SIGNAL_CLASSIFICATION]]
- staleness pressure from [[STALENESS_PRESSURE_MODEL]]
- evidence gap pressure from [[ENTITY_REPLAY_STARVATION]]

## Promotion Boundary

Proposal confidence is not truth confidence. It routes attention only.

## Related Links

- [[CONFIDENCE_CLASSIFICATION_SYSTEM]]
- [[LINEAGE_SCHEMA]]
- [[PROPOSAL_REVIEW_LIFECYCLE]]

## Timestamp

Added: 2026-05-19 (Phase 27)
