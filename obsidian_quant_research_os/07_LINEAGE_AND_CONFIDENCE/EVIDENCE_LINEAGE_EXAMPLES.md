# Evidence Lineage Examples

## Purpose

Show example lineage records for weak signals, candidates, provisional findings, contradictions, and fact candidates.

## Weak Signal Example

- lineage_id: `LS-EV-001`
- claim_text: EV fields are absent from most replay candidates.
- source_anchor: [[REPLAY_INTELLIGENCE_SUMMARY]]
- confidence_class: `weak_signal`
- contradiction_links: [[FRONTIER_CONTRADICTION_PRESSURE]]
- operator_status: `unreviewed`

## Candidate Example

- lineage_id: `LS-OBS-001`
- claim_text: Observability gaps limit replay cognition quality.
- source_anchor: [[FRONTIER_OBSERVABILITY]]
- confidence_class: `candidate`
- operator_status: `review_needed`

## Provisional Example

- lineage_id: `LS-TIME-001`
- claim_text: cutoff/time unsafe may explain a scoped no-entry run.
- source_anchor: [[FRONTIER_LIFECYCLE_TIMING]]
- confidence_class: `provisional`
- contradiction_links: [[CONTRADICTION_INDEX]]
- operator_status: `requires_multi_session_review`

## Contradictory Example

- lineage_id: `LS-RISK-001`
- claim_text: risk layer visibility conflicts with risk_plan_zero observations.
- source_anchor: [[CONTRADICTION_INDEX]]
- confidence_class: `contradictory`
- operator_status: `blocked`

## Fact Candidate Example

- lineage_id: `LS-FC-001`
- claim_text: Placeholder for a future operator-approved fact candidate.
- source_anchor: [[FACT_CANDIDATE_REVIEW_WORKFLOW]]
- confidence_class: `fact_candidate`
- operator_status: `not_approved`

## Timestamp

Added: 2026-05-19 (Phase 26)
