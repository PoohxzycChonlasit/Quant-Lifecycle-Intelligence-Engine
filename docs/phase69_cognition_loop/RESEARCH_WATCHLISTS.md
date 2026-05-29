# Research Watchlists

Phase: PH69B
Status: READ_ONLY_DESIGN
Research state: PLANNING

## Purpose

Research watchlists define advisory monitoring lanes for Hermes cognition. They do not execute trades, mutate runtime, run replay, approve executable truth, or promote claims.

## Watchlists

| Watchlist | Watch Targets | Priority | Cooldown | Notification Rules | Operator Review | Archive Rule |
|---|---|---|---|---|---|---|
| SESSION_EDGE | `CM-20260525-CA5703`, 09h10h evidence, outside-session controls, BTC/ETH split, path-backed samples | HIGH | daily digest, immediate only for state degradation | notify on new evidence, readiness change, invalidation pressure | operator decides review state and collection scope | archive only after contradiction exits active review |
| EXECUTABLE | `PATH_JOIN_0_77`, `RUNTIME_TRUTH_UNKNOWN`, `MOS_UNKNOWN`, `EXECUTABLE_PNL_BLOCKED` | CRITICAL | daily digest, blocker alert on status change | notify on blocker movement, gate readiness, unlock pressure | operator decides evidence approval readiness | archive only after executable blocker is resolved or superseded |
| CONTRADICTIONS | OPEN and REVIEWING contradictions, unresolved governance blockers, linked evidence changes | HIGH | daily digest, immediate alert for HIGH/CRITICAL changes | notify on new contradiction, state transition, stale review | operator controls all state transitions | archive only after RESOLVED, INVALIDATED, or ARCHIVED with audit trail |
| FRONTIERS | frontier hypotheses, synthesis candidates, unresolved claims, high-link graph nodes | MEDIUM | weekly digest, alert on promoted review pressure | notify on new frontier, contradiction link, governance pressure | operator decides whether frontier enters proposal review | archive stale frontier only with lineage preserved |
| EXTERNAL_RESEARCH | external notes, dedup pressure, cognition load, source confidence gaps | MEDIUM | weekly digest, stale-memory alert after threshold | notify on source growth, duplicate pressure, unresolved classification | operator decides ingestion scope and dedup action | archive only after index and link risk review |
| RUNTIME_MAPPING | Phase64 mappings, source gaps, read-only probe plans, intake readiness | HIGH | daily digest while blocked, weekly otherwise | notify on gap closure, blocked executable field, mapping confidence change | operator approves read-only scope only | archive mapping drafts only after replacement is accepted |

## Outputs

- `watchlist_count`: `6`
- `notification_count`: `7`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69C daily digests`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.
