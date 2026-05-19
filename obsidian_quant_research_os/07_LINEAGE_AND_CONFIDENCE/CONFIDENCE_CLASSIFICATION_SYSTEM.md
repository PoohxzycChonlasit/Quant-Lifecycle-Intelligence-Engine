# Confidence Classification System

## Purpose

Define governed confidence classes for Quant Cognition OS notes and proposals.

## Classes

| Class | Meaning | Promotion Authority |
|---|---|---|
| `weak_signal` | Observed in summaries or artifacts but not operator-reviewed | None |
| `candidate` | Structured enough for research proposal or review | None |
| `provisional` | Operator-reviewed but still missing OOS or contradiction clearance | None |
| `contradictory` | Conflicting evidence exists or likely exists | Blocks promotion |
| `fact_candidate` | Meets replay and review criteria but awaits explicit promotion process | Operator only |

## Required Fields

- source lineage
- confidence class
- contradiction status
- operator review status
- review timestamp
- next safe action

## Promotion Boundaries

- Hermes may suggest `candidate` or `contradictory` status.
- Hermes may draft `fact_candidate` review packets.
- Hermes may not write FACTS.md automatically.
- Contradictions block promotion until operator review.

## Related Links

- [[LINEAGE_SCHEMA]]
- [[EVIDENCE_LINEAGE_EXAMPLES]]
- [[FACT_CANDIDATE_REVIEW_WORKFLOW]]
- [[CONTRADICTION_REVIEW_GUIDE]]

## Timestamp

Added: 2026-05-19 (Phase 26)
