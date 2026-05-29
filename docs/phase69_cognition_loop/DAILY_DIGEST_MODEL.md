# Daily Digest Model

Phase: PH69C
Status: READ_ONLY_DESIGN
Research state: PLANNING

## Purpose

The daily digest aggregates active Hermes research cognition changes for operator review. It is advisory only and does not execute trades, mutate runtime, run replay, approve executable truth, or promote claims.

## Daily Sections

| Section | Inputs | Outputs | Priority | Cooldown | Operator Review | Archive Rules |
|---|---|---|---|---|---|---|
| watchlist changes | SESSION_EDGE, EXECUTABLE, CONTRADICTIONS, FRONTIERS, EXTERNAL_RESEARCH, RUNTIME_MAPPING watchlists | changed watch targets and priority movement | MEDIUM | 24 hours | operator reviews material state changes | do not archive active watchlist items |
| new contradictions | contradiction memory, review queue, linked evidence updates | new or changed contradiction summary | HIGH | immediate on HIGH/CRITICAL change, otherwise daily | operator decides state and review scope | archive only after governed contradiction exit |
| frontier growth | frontier notes, synthesis candidates, contradiction graph links | frontier pressure and hotspots | MEDIUM | 24 hours | operator decides whether frontier enters proposal review | preserve lineage before any future archive |
| blockers | executable blockers, governance blockers, approval gate blockers | blocker status and top blocker | CRITICAL | immediate on change, otherwise daily | operator decides keep blocked or scope evidence review | no archive while blocker remains active |
| stale memory | stale review notes, old unresolved memory, high-link-risk candidates | stale memory list and refresh/archive recommendation | LOW | 24 hours for digest, no immediate alert | operator decides retain, refresh, or future archive | no archive without link-risk review |
| review progress | SESSION_EDGE progress, contradiction review queue, evidence readiness, digest watchlist movement | progress deltas and next review gate | MEDIUM | 24 hours | operator reviews readiness changes | retain active review records |

## Daily Digest Output

- active watchlist changes
- top blocker
- new contradiction count
- frontier pressure summary
- stale memory count
- review progress summary
- operator action list

## Outputs

- `daily_sections`: `6`
- `weekly_sections`: `7`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69D operator notifications`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.
