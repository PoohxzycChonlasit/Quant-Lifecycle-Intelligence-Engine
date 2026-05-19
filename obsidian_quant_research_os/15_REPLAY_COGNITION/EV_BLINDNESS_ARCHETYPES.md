# EV Blindness Archetypes

## Purpose

Distill recurring EV observability failure modes.

## Archetypes

### No EV Visible

- Symptom: EV/probability fields absent from replay candidates.
- Impact: EV hypotheses cannot be tested directly.
- Confidence: `weak_signal`

### Missing Candidate Identity

- Symptom: `candidate_trace_id` not emitted.
- Impact: candidate cannot be linked through lifecycle outcome.
- Confidence: `weak_signal`

### Apparent EV Contradiction

- Symptom: EV-related contradictions appear in replay summaries.
- Impact: may be a data artifact rather than signal conflict.
- Confidence: `contradictory`

## Governance Boundary

No EV archetype is a trading edge. These are observability and cognition limitations.

## Related Links

- [[FRONTIER_EV_BLINDNESS]]
- [[CONTRADICTION_RECURRENCE_MAP]]
- [[LINEAGE_SCHEMA]]

## Timestamp

Added: 2026-05-19 (Phase 26)
