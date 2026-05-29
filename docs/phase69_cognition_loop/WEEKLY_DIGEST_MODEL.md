# Weekly Digest Model

Phase: PH69C
Status: READ_ONLY_DESIGN
Research state: PLANNING

## Purpose

The weekly digest summarizes slower-moving research cognition trends for operator planning. It is research-only and cannot approve execution, mutate runtime, run replay, or promote truth.

## Weekly Sections

| Section | Inputs | Outputs | Priority | Cooldown | Operator Review | Archive Rules |
|---|---|---|---|---|---|---|
| research trends | memory growth, contradiction volume, frontier growth, external research volume | trend summary and pressure direction | MEDIUM | 7 days | operator reviews strategic research pressure | archive only after trend notes are superseded |
| session-edge status | SESSION_EDGE tracker, requirement review, collection plan, progress notes | review state, sample progress, next gate | HIGH | 7 days, daily if active degradation | operator decides continue review, collect more, or invalidate later | no archive while contradiction is REVIEWING |
| executable blockers | PH67/PH68 blockers, approval gates, unlock plan | blocker chain and root blocker | CRITICAL | 7 days, immediate on blocker movement | operator decides evidence scope or keep locked | no archive while executable truth is LOCKED |
| frontier hotspots | frontier graph, synthesis notes, contradiction links | top frontier clusters and governance pressure | MEDIUM | 7 days | operator decides proposal or watch-only | archive only after lineage preservation |
| external research | external research sources, dedup pressure, source confidence, cognition load | source growth and duplicate risk | MEDIUM | 7 days | operator reviews ingestion and dedup scope | archive only after index and link review |
| archive growth | checkpoint, handoff, review, dashboard, generated note accumulation | archive candidate groups and risk flags | LOW | 7 days | operator approves any future archive phase | no moves from digest alone |
| operator actions | open decisions, stale reviews, blocker decisions, scope approvals | prioritized action queue | HIGH | 7 days, daily for critical blockers | operator accepts, defers, rejects, or scopes | preserve decision trail before archive |

## Weekly Digest Output

- research trend summary
- SESSION_EDGE review state
- executable blocker chain
- frontier hotspot list
- external research pressure
- archive growth estimate
- operator action queue

## Outputs

- `daily_sections`: `6`
- `weekly_sections`: `7`
- `research_state`: `PLANNING`
- `expected_next_phase`: `PH69D operator notifications`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.
