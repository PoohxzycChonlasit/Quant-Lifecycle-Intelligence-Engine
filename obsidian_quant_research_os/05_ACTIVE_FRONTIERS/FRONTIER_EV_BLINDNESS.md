# Frontier: EV Blindness

## Purpose

Track the active research frontier around missing EV and probability visibility in replay evidence.

## Evidence / Source

- [[REPLAY_INTELLIGENCE_SUMMARY]]
- [[CONTRADICTION_INDEX]]
- [[QUANT_OS_COMPACT_STATE]]

## Current State

- Status marker: `ACTIVE_FRONTIER`
- Confidence: `LOW_MEDIUM`
- Evidence tier: `WEAK_SIGNAL`
- Governance status: `OPERATOR_REVIEW_REQUIRED`
- Replay corpus reports EV/probability fields absent in 892 of 961 candidates.
- `candidate_trace_id` is missing, so candidate identity cannot be linked through outcome.

## Unresolved Questions

- Which serialization layer drops EV/probability fields before JSONL output?
- Are apparent EV contradictions genuine or artifacts of missing fields?
- Which minimal replay artifact would make EV hypotheses testable without changing runtime behavior?

## Weak Signals

- `avg_ev_lifecycle_visibility_score = 0.0`
- `dominant_ev_trace_break_phase = NO_EV_VISIBLE`
- 0 direct identity candidates in the replay visibility sample.

## Contradiction Links

- [[CONTRADICTION_INDEX]]: EV/probability contradiction pressure is unresolved.
- [[FRONTIER_CONTRADICTION_PRESSURE]]: EV contradictions block promotion.

## Evidence Gaps

- Missing EV/probability fields in replay artifacts.
- Missing candidate identity lineage.
- Missing operator-reviewed replay result classification for EV-related claims.

## Next Research Targets

- Draft a proposal for EV field lineage review using [[RESEARCH_PROPOSAL_TEMPLATE]].
- Map evidence requirements with [[LINEAGE_SCHEMA]].
- Keep status below `FACT_CANDIDATE` until operator review and contradiction screening.

## Linked Replay Intelligence

- [[REPLAY_INTELLIGENCE_SUMMARY]]
- [[RECURRING_NO_ENTRY_PATTERNS]]
- [[EV_BLINDNESS_ARCHETYPES]]

## Governance-Safe Status Markers

- `NO_TRADING_AUTHORITY`
- `NO_REPLAY_EXECUTION`
- `NO_FACT_PROMOTION`
- `PROPOSAL_ONLY`

## Timestamp

Added: 2026-05-19 (Phase 26)
