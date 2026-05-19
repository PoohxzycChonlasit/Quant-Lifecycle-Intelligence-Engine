# Fact Candidate Review Workflow

## Purpose

Define the governed path for reviewing a fact candidate without automatic FACT promotion.

## Workflow

1. Confirm source lineage with [[LINEAGE_SCHEMA]].
2. Classify confidence with [[CONFIDENCE_CLASSIFICATION_SYSTEM]].
3. Check contradictions in [[CONTRADICTION_INDEX]].
4. Confirm replay evidence and operator review.
5. Require explicit operator approval before any FACTS.md update.

## Blocking Conditions

- unresolved contradiction
- missing replay lineage
- no operator review timestamp
- OOS validation missing where required
- source cannot be traced

## Authority Boundary

Hermes may draft review packets. Hermes may not promote facts.

## Related Links

- [[EVIDENCE_LINEAGE_EXAMPLES]]
- [[CONTRADICTION_REVIEW_GUIDE]]
- [[RESEARCH_PROPOSAL_TEMPLATE]]

## Timestamp

Added: 2026-05-19 (Phase 26)
