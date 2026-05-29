# Runtime Components

Phase: PH70A
Status: COMPONENT_MODEL
Runtime state: PLANNING

## Components

| Component | Research Function | Inputs | Outputs | Cadence |
|---|---|---|---|---|
| SCHEDULER | orders research loops | PH69 cadence rules, operator constraints | schedule plan | daily, weekly, manual |
| WATCH_LOOP | checks watchlist changes | SESSION_EDGE, EXECUTABLE, CONTRADICTIONS, FRONTIERS, EXTERNAL_RESEARCH, RUNTIME_MAPPING | watchlist delta plan | daily or manual |
| DIGEST_LOOP | prepares digest packets | watchlist deltas, stale memory, review progress | daily/weekly digest plan | daily and weekly |
| MEMORY_MAINTENANCE | plans memory hygiene | memory docs, indexes, lineage, pressure notes | memory maintenance recommendation | weekly |
| STALE_SCAN | identifies stale cognition | review age, digest age, inactive watch targets | stale candidate list | weekly |
| REVIEW_QUEUE | prioritizes operator decisions | contradictions, blockers, alerts, stale candidates | operator review queue plan | daily or escalation |
| NOTIFICATION_LOOP | prepares operator prompts | priority model, alerts, digest readiness | notification packet plan | on change, daily, weekly |
| ARCHIVE_MAINTENANCE | plans archive eligibility | archive loop states, checkpoint/handoff inventory | archive eligibility plan | weekly or checkpoint |

## Operator Requirements

| Component | Operator Requirement |
|---|---|
| SCHEDULER | approve any future automation scope |
| WATCH_LOOP | review material watchlist movement |
| DIGEST_LOOP | review action list |
| MEMORY_MAINTENANCE | approve cleanup or compression scope |
| STALE_SCAN | decide retain, refresh, or future archive |
| REVIEW_QUEUE | decide state, scope, or deferral |
| NOTIFICATION_LOOP | review advisory prompts |
| ARCHIVE_MAINTENANCE | approve future archive phase |

## Blocked States

- runtime source access requested,
- replay or execution requested,
- bot or trading requested,
- executable approval requested,
- truth promotion requested,
- archive action requested,
- active review or high-link-risk item present.

## Outputs

- `component_count`: `8`
- `runtime_state`: `PLANNING`
- `top_runtime_gap`: `read-only runtime source contract`
- `expected_next_phase`: `PH70B scheduler planning`

## Safety

Docs only. No runtime reads. No replay. No execution. No bot. No executable approval. No truth promotion.
